"""Blender 4.5 headless pipeline. Pass -- path/to/cruiserj80.dae for the private wheel option."""
import bpy,bmesh,json,re,sys,math
import xml.etree.ElementTree as ET
from pathlib import Path
from mathutils import Vector,Matrix
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'build/sandbox/current/vehicles/hhfp_j80_mule'
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
scene=bpy.context.scene
offset=Vector((0,.2682,.311))
bpy.context.preferences.filepaths.save_version=0
pal={'steel':(.166,.207,.234,.65,.5),'iron':(.25,.257,.24,.6,.58),
     'frame':(.126,.144,.15,.52,.61),'zinc':(.545,.478,.334,.71,.33),
     'rubber':(.036,.043,.05,.01,.78),'alloy':(.64,.673,.712,.81,.32),
     'spring':(.076,.19,.207,.42,.46),'damper':(.76,.46,.106,.5,.36),
     'tread':(.053,.059,.061,.01,.82),'boot':(.122,.072,.049,.08,.78)}
mats={}
for k,vals in pal.items():
    name='hhfp80_'+k
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*vals[:3],1)
    m.metallic,m.roughness=vals[3:]
    mats[k]=m
materials={m.name:dict(name=m.name,mapTo=m.name,**{'class':'Material'},version=1.5,
            Stages=[dict(baseColorFactor=list(m.diffuse_color),metallicFactor=m.metallic,roughnessFactor=m.roughness),{},{},{}])
            for m in mats.values()}
(OUT/'main.materials.json').write_text(json.dumps(materials,indent=1))
def classify(o):
    n=o.name
    c=o.users_collection[0].name
    side='LH' if o.matrix_world.translation.x+sum((o.matrix_world.to_3x3()@v.co).x for v in o.data.vertices)/len(o.data.vertices)>0 else 'RH'
    if c.startswith(('01 |','02 |','03 |','04 |','05 |','06 |','07 |','03 Steering')):return 'body'
    if c.startswith('08 '):return 'F'+c[3:5]
    if c.startswith('F 05'):
        return 'F' if any(a in n for a in ['swivel ball','swivel neck']) else 'F'+side
    if c.startswith(('F ','09 Panhard','Front |','J80 | Axle')):return 'F'
    if c.startswith(('R ','Rear |')):return 'R'
    if c.startswith('J80 | ') and 'radius arm' in c:return 'rad'+c[6:8]
    if 'radius arm frame' in c:return 'body'
    if c=='04 Pitman':return 'pitman'
    if c=='02 Tie rod':return 'tie'
    if c=='05 Drag link':return 'drag'
    if c=='06 Steering damper':
        if any(a in n for a in ('moving','stud seat','shaft','polished')):return 'drag'
        return 'steerdamp' if any(a in n for a in ('damper cylinder','gland')) else 'body'
    if c=='Rear panhard':return 'panR'
    if c=='01 Panhard':return 'panF'
    if c.startswith('07 Coil'):return 'F'+c[-2:]+'coil'
    if c.startswith('Rear ') and c.endswith('coil'):return 'R'+c.split()[1]+'coil'
    if c.startswith('Rear ') and c.endswith('link'):return c.split()[2]+c.split()[1]
    if c.endswith('shock'):
        if 'reinforcement' in n:return 'body'
        if any(a in n for a in ['working cylinder','piston','base valve']):return
        return c[0]+c.split()[1]+('top' if any(a in n for a in ['upper','rod shoulder','polished','dust shield']) else 'bottom')
    if c.endswith('stabilizer'):
        if any(a in n for a in ('mm bar','bar tip','bar end')):return c[0]+'bar'
        if any(a in n for a in ('link','cup','cushion','stem','upper','lower')):return c[0]+side+'drop'
        return c[0]
    raise ValueError((n,c))
def shade(n,g):
    n=n.lower()
    if any(a in n for a in ['bolt','nut','washer','stud','screw','pin ','zinc','roller']):return 'zinc'
    if any(a in n for a in ['rubber','isolator','grommet','boot','bonded','cushion','seal','elastomer']):return 'rubber'
    if 'coil' in g:return 'spring'
    if 'shock' in n and ('reservoir' in n or 'shield' in n):return 'damper'
    if 'shaft' in n or 'rotor' in n:return 'alloy'
    if g=='body':return 'frame'
    return 'iron' if g in ['F','R','FLH','FRH'] else 'steel'
chunks={}
def add(g,k,verts,faces):
    vs,fs,cs=chunks.setdefault(g,([],[],[]))
    start=len(vs)
    vs.extend(verts)
    fs.extend(tuple(start+i for i in f) for f in faces)
    cs.extend([k]*len(faces))
for o in list(scene.objects):
    if o.type!='MESH' or o.hide_render:continue
    g=classify(o)
    if not g:continue
    add(g,shade(o.name,g),[o.matrix_world@v.co+offset for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
# A tire carcass with open tread grooves. Axial/radial dimensions in metres.
def revolve(g,k,center,profile,N=64,axis=0):
    vs=[];fs=[]
    for t,r in profile:
        for i in range(N):
            a=2*math.pi*i/N
            v=(t,r*math.cos(a),r*math.sin(a))
            vs.append(center+Vector(v if not axis else (v[1],v[2],v[0])))
    for i in range(len(profile)):
        for j in range(N):
            a,b=i*N,((i+1)%len(profile))*N
            h=(j+1)%N
            fs.append((a+j,a+h,b+h,b+j))
    add(g,k,vs,fs)
def box(g,k,c,dim,angle):
    T=Matrix.Rotation(angle,3,'X')
    add(g,k,[c+T@Vector([d*(.5 if i&(1<<j) else -.5) for j,d in enumerate(dim)]) for i in range(8)],
        [(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)])
wheel=None
if args:
    buf=Path(args[0]).read_bytes()
    ref=re.search(rb'<node id="cruiserj80_alloy".*?<instance_geometry url="#([^"]+)"',buf,re.S).group(1)
    a=buf.index(b'<geometry id="'+ref+b'"')
    wheel=ET.fromstring(buf[a:buf.index(b'</geometry>',a)+11]).find('mesh')
    del buf
for ax,y in [('F',-1.6932),('R',1.1568)]:
    for side,s in [('LH',1),('RH',-1)]:
        center=Vector((.80645*s,y,.094))+offset
        w='rim'+ax+side[0]
        t='tread'+ax+side[0]
        if wheel is not None:
            xyz=np.fromstring(wheel.find('source/float_array').text,sep=' ').reshape(-1,3)
            vs=[center+Vector((s*x,s*y,z)) for x,y,z in xyz]
            for tri in wheel.findall('triangles'):
                stride=1+max(int(j.get('offset')) for j in tri.findall('input'))
                f=np.fromstring(tri.find('p').text,sep=' ',dtype=int)[::stride].reshape(-1,3)
                add(w,'alloy' if 'aluminum' in tri.get('material') else 'steel',vs,f)
        else:
            revolve(w,'alloy',center,[(-.098,.193),(-.098,.214),(-.082,.214),(-.08,.204),(.08,.204),(.085,.214),(.098,.214),(.098,.194)])
            revolve(w,'alloy',center,[(s*.008,.054),(s*.008,.091),(s*.065,.091),(s*.065,.054)])
            for i in range(6):
                ang=math.pi*i/3
                box(w,'alloy',center+Vector((s*.051,.14*math.cos(ang),.14*math.sin(ang))),(.035,.132,.049),ang)
        revolve(t,'rubber',center,[(-.094,.201),(-.109,.223),(-.129,.284),(-.1325,.322),(-.121,.363),(-.109,.39),(-.1,.394),(.1,.394),(.109,.39),(.121,.363),(.1325,.322),(.129,.284),(.109,.223),(.094,.201),(.077,.21),(.103,.33),(.092,.374),(-.092,.374),(-.103,.33),(-.077,.21)])
        for i in range(62):
            for j in range(5):
                a=(i+.27*(j%2))*math.pi/31
                box(t,'tread',center+Vector(((j-2)*.043,.396*math.cos(a),.396*math.sin(a))),(.039,.012,.036),a)
        a=Vector((s*.488,-1.665,.411) if ax=='F' else (s*.561616,1.183,.280))+offset
        h=.209 if ax=='F' else .050
        revolve(ax+side+'rubber','boot',a,[(-h,.001),(-h,.023),(-h+.014,.032),(-h*.61,.035),(-h*.56,.029),(-h*.48,.034),(0,.036),(0,.001)],32,2)
# Decimate independently, preserving the distinct rigid and telescoping groups.
bpy.ops.object.select_all(action='DESELECT')
output=[];flex=[];stats={}
for g,(vs,fs,cs) in sorted(chunks.items()):
    name='hhfp80_'+g
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(vs,[],fs)
    keys=list(dict.fromkeys(cs))
    for k in keys:mesh.materials.append(mats[k])
    for poly,k in zip(mesh.polygons,cs):poly.material_index=keys.index(k)
    mesh.validate()
    ob=bpy.data.objects.new(name,mesh)
    scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active=ob
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    if len(mesh.polygons)>1600 and not g.startswith('tread'):
        md=ob.modifiers.new('Engineering LOD','DECIMATE')
        md.ratio=.15 if g in ('F','R','body') else (.38 if g.endswith('coil') else .235)
        md.use_collapse_triangulate=True
        bpy.ops.object.modifier_apply(modifier=md.name)
    mesh.calc_loop_triangles()
    stats[g]=[len(mesh.vertices),len(mesh.loop_triangles)]
    output.append(ob)
    flex.append([name,[g],[]])
for o in output:o.select_set(True)
bpy.ops.wm.collada_export(filepath=str(OUT/'hhfp80.dae'),selected=True,triangulate=True,apply_modifiers=True)
(ROOT/'build/visuals.json').write_text(json.dumps(flex))
(ROOT/'build/lod.json').write_text(json.dumps(stats,indent=1))
(ROOT/'build/wheel_source.txt').write_text('private' if wheel is not None else 'public')
print("EXPORTED",len(output),"parts",sum(v[1] for v in stats.values()),"triangles")
