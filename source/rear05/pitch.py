"""J80 rear suspension 01. Blender 4.5. Dimensions in mm, exported in metres."""
import bpy,bmesh,math,csv,json,sys
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from math import cos,sin,pi,radians,sqrt,tan
P=Path(__file__).parent
O=P/'output';O.mkdir(exist_ok=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC';scene.unit_settings.length_unit='MILLIMETERS'
bpy.context.preferences.filepaths.save_version=0
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))
def col(n,parent=None):
 c=bpy.data.collections.new(n);(parent or scene.collection).children.link(c);return c
def mat(n,rgb):
 m=bpy.data.materials.new(n);m.diffuse_color=(*rgb,1);m.metallic=.52;m.roughness=.38;return m
steel=mat('Pressing | graphite',(.198,.238,.265))
edge=mat('Seams | graphite',(.26,.29,.302))
cast=mat('Iron | warm grey',(.265,.252,.228))
light=mat('Machined steel',(.526,.552,.566))
bolt=mat('Fasteners | zinc',(.56,.506,.391))
dark=mat('Black oxide',(.074,.088,.101))
plateM=mat('Mounts | blue grey',(.19,.255,.309))
seal=mat('Seals',(.035,.04,.045))
frame=[o for o in scene.objects if o.type=='MESH' and 'EPC_reference' in o and 'illustrative' not in o.name]
original=list(scene.objects)
objects=[];data=[];roots=[];bores=[]
def point(n,p,d='',axis='',basis='Estimated from reference views'):
 data.append([ax,n,*[round(x,4) for x in V(p)+base],d,axis,basis])
def mesh(n,vs,fs,m,smooth=False,temporary=False):
 me=bpy.data.meshes.new(n);me.from_pydata([(base+V(p))*.001 for p in vs],[],fs);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
 bm.to_mesh(me);bm.free()
 ob=bpy.data.objects.new(ax+' '+n,me);group.objects.link(ob);me.materials.append(m)
 if not temporary:
  objects.append(ob);ob['rear_part']=ax;ob['status']='Reference reconstruction / estimated surfaces'
 if smooth:
  for f in me.polygons:f.use_smooth=len(f.vertices)==4
  me.set_sharp_from_angle(angle=.66)
 return ob
def apply(ob,md):
 bpy.context.view_layer.objects.active=ob
 bpy.ops.object.modifier_apply(modifier=md.name)
def soften(ob,r=1):
 md=ob.modifiers.new('Rolled edges','BEVEL');md.width=r*.001;md.segments=3;md.limit_method='ANGLE';md.angle_limit=.49;md.harden_normals=True;apply(ob,md)
 return ob
def basis(a):
 w=V(a).normalized();u=(Z if abs(w.z)<.85 else X).cross(w).normalized();return u,w.cross(u),w
def wrap(n,rings,m,smooth=False,closed=False,temp=False):
 N=len(rings[0]);vs=sum(rings,[]);faces=[]
 for i in range(len(rings) if closed else len(rings)-1):
  k=i*N;l=(i+1)*N%len(vs)
  for j in range(N):
   t=(j+1)%N;faces.append((k+j,k+t,l+t,l+j))
 if not closed:faces+=[tuple(range(N)),tuple(range(len(vs)-N,len(vs)))]
 return mesh(n,vs,faces,m,smooth,temp)
def turn(n,p,a,profile,m=steel,N=64,loop=False,temp=False):
 u,v,w=basis(a);p=V(p);directions=[cos(i*2*pi/N)*u+sin(i*2*pi/N)*v for i in range(N)]
 return wrap(n,[[p+w*t+r*e for e in directions] for t,r in profile],m,N>=24,loop,temp)
def cyl(n,p,a,r,length,m=steel,N=48):
 return turn(n,p,a,[(-length/2,r),(length/2,r)],m,N)
def ring(n,p,a,ri,ro,L,m=light,N=64):
 h=L/2
 return turn(n,p,a,[(-h,ri),(-h,ro),(h,ro),(h,ri)],m,N,True)
def cut(o,holes):
 for c,a,d,L in holes:
  tool=turn('_die',c,a,[(-L/2,d/2),(L/2,d/2)],dark,40,False,True)
  md=o.modifiers.new('Punch','BOOLEAN');md.operation='DIFFERENCE';md.solver='EXACT';md.object=tool
  apply(o,md);bpy.data.objects.remove(tool,do_unlink=True)
  bores.append((o,(base+V(c))*.001,V(a).normalized(),L*.001,d))
 return o
def plate(n,p,u,v,outline,t,m=plateM,holes=[],b=1.25):
 w=u.cross(v).normalized();p=V(p)
 o=wrap(n,[[p+u*i+v*j+w*h for i,j in outline] for h in [-t/2,t/2]],m)
 cut(o,holes)
 if b:soften(o,b)
 return o
def rect(w,h,k=4):
 x=w/2;y=h/2
 return [(-x+k,-y),(x-k,-y),(x,-y+k),(x,y-k),(x-k,y),(-x+k,y),(-x,y-k),(-x,-y+k)]
def rod(n,p,q,r,m=steel,N=24):
 p=V(p);q=V(q);return cyl(n,(q+p)/2,q-p,r,(q-p).length,m,N)
def hexhead(n,p,a,r=7,m=bolt):
 p=V(p);cyl(n+' washer',p+.8*a,a,r*1.2,2.4,m,24)
 return turn(n,p,a,[(1.3,r*.88),(2,r),(r*.78,r),(r*.9,r*.82)],m,6)
def orbit(a,r,N,phase=0):
 u,v,w=basis(a)
 return [r*(u*cos(i*2*pi/N+phase)+v*sin(i*2*pi/N+phase)) for i in range(N)]
scene.render.engine='BLENDER_WORKBENCH'
sh=scene.display.shading;sh.light='STUDIO';sh.color_type='MATERIAL';sh.studio_light='paint.sl';sh.show_cavity=True;sh.cavity_type='BOTH';sh.curvature_ridge_factor=1.45;sh.curvature_valley_factor=1.55;sh.show_shadows=False;sh.show_specular_highlight=True;sh.background_type='WORLD';scene.world.color=(.84,.868,.89)
scene.display.render_aa='16';scene.render.film_transparent=False;scene.render.image_settings.file_format='PNG'
bpy.ops.object.select_all(action='DESELECT')
def view(title,pos,at,scale,w=1800,h=800):
 ca=bpy.data.cameras.new(title);o=bpy.data.objects.new(title,ca);scene.collection.objects.link(o)
 ca.type='ORTHO';ca.ortho_scale=scale;ca.clip_start=.005;ca.clip_end=100
 o.location=pos;o.rotation_euler=(V(at)-o.location).to_track_quat('-Z','Y').to_euler();scene.camera=o
 scene.render.resolution_x=w;scene.render.resolution_y=h;scene.render.resolution_percentage=100
 scene.render.filepath=str(O/(title+'.png'));bpy.ops.render.render(write_still=True)
 return o
def viewport(at,dist,cam):
 for sc in bpy.data.screens:
  for ar in sc.areas:
   if ar.type=='VIEW_3D':
    sp=ar.spaces.active;sp.overlay.show_overlays=False;sp.clip_start=.001;sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True;sp.shading.cavity_type='BOTH';sp.region_3d.view_location=at;sp.region_3d.view_distance=dist;sp.region_3d.view_rotation=cam.rotation_euler.to_quaternion();sp.region_3d.view_perspective='ORTHO'
base=V()
from mathutils import Matrix
C=V((0,1.1568,.094))
R=Matrix.Rotation(radians(-4),4,'X')
T=Matrix.Translation(C)@R@Matrix.Translation(-C)
def mm(p):return (T@(V(p)*.001))*1000
root=bpy.data.objects['J80   /   Rear axle | center']
root.matrix_world=T@root.matrix_world
root['pinion_nose_up_deg']=4.0
for o in scene.objects:
 if o.name.startswith('R ') and not o.parent:o.matrix_world=T@o.matrix_world
bpy.context.view_layer.update()
rows=list(csv.reader((P/'Geometry_mm.csv').open()))
links=json.loads((P/'Links.json').read_text())
def put(row,p):
 row[2:5]=[round(v,4) for v in p]
for row in rows[1:]:
 if row[1] in ('Axle','lower seat'):
  put(row,mm(list(map(float,row[2:5]))))
  if row[6]!='X':row[6]='(0,0.99756,-0.06976)' if row[6]=='Y' else '(0,0.06976,0.99756)'
for n,d in links.items():
 a=V(d['frame'])*.001;b=V(d['axle'])*.001;q=T@b
 old=(b-a).normalized();new=(q-a).normalized()
 rot=old.rotation_difference(new).to_matrix().to_4x4()
 d['axle']=list(q*1000);d['centers_mm']=round((q-a).length*1000,3)
 for o in scene.objects:
  if o.type!='MESH' or not o.name.startswith(n+' '):continue
  if ' Axle ' in o.name:o.matrix_world=T@o.matrix_world
  elif 'weld' in o.name:
   rear=o.name.endswith('.001')
   o.matrix_world=Matrix.Translation(q if rear else a)@rot@Matrix.Translation(-b if rear else -a)@o.matrix_world
  elif o.name.endswith(' tube'):
   vs=[v.co.copy() for v in o.data.vertices];ts=[(v-a).dot(old) for v in vs]
   for v,p,t in zip(o.data.vertices,vs,ts):
    v.co=a+rot@(p-a)+new*(((q-a).length-(b-a).length)*(t-min(ts))/(max(ts)-min(ts)))
   o['centers_mm']=d['centers_mm'];o.data.update()
for s,side in [(1,'LH'),(-1,'RH')]:
 c=bpy.data.objects['Rear '+side+' coil stock spring']
 lo=V((s*.428,1.1568,.159));hi=V((s*.427842,1.158091,.4636212))
 c['installed_seat_mm']=(hi-T@lo).length*1000
 keys=c.data.shape_keys.key_blocks
 for i,v in enumerate(keys[0].data):
  f=max(0,min(1,(i//20-65)/370));w=1-f*f*(3-2*f)
  v.co=v.co.lerp(T@v.co,w);c.data.vertices[i].co=v.co
  keys[1].data[i].co+=T@lo-lo
 c.data.update()
with (O/'Geometry_mm.csv').open('w',newline='') as f:csv.writer(f).writerows(rows)
(O/'Links.json').write_text(json.dumps(links,indent=2))
bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT')
for o in scene.objects:
 if o.type=='MESH' and o.name.startswith(('Rear ','R ')):o.select_set(True)
bpy.ops.wm.obj_export(filepath=str(O/'Rear_assembly.obj'),export_selected_objects=True,forward_axis='Y',up_axis='Z')
bpy.ops.object.select_all(action='DESELECT')
cam=view('Installed',(-1.62,-.85,-.93),(0,1.04,.125),2.14,1700,1030)
view('Nose',(-.95,.12,-.34),(-.152,1.025,.093),.74,1400,940)
hide=[o for o in scene.objects if o.type=='MESH' and not o.hide_render and not o.name.startswith('R ')]
for o in hide:o.hide_render=True
view('Profile',(-.354,1.045,.089),(-.16,1.045,.089),.575,1430,930)
for o in hide:o.hide_render=False
scene.camera=cam;scene.render.resolution_x=1700;scene.render.resolution_y=1030;scene.render.filepath='//Installed.png'
viewport((0,1.04,.125),1.42,cam)
bpy.ops.wm.save_as_mainfile(filepath=str(O/'J80_Rear_Suspension_05.blend'),compress=True)
