"""J80 digital chassis Complete 05. Blender 4.5. Dimensions in mm, exported in metres."""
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
  objects.append(ob);ob['front_part']=ax;ob['status']='Reference reconstruction / estimated surfaces'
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
metal=mat('Forged steel | satin graphite',(.125,.158,.171))
rub=mat('Bushing rubber',(.036,.043,.051))
bush=mat('Sleeve | phosphate',(.39,.36,.30))
blue=mat('OE spring enamel',(.074,.128,.141))
zinc=mat('Zinc',(.55,.443,.245))
bronze=mat('Damper ochre',(.65,.362,.066))
root=col('J80 | Front running gear 07')
def start(n):
 global ax,group
 ax=n;group=col(n,root)
def sweep(name,path,r,m=metal,N=24,ref=Z):
 path=list(map(V,path));rings=[]
 for i,p in enumerate(path):
  t=(path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized()
  u=t.cross(ref).normalized();v=t.cross(u)
  rings.append([p+r*(cos(j*2*pi/N)*u+sin(j*2*pi/N)*v) for j in range(N)])
 return wrap(name,rings,m,True)
def bend(n,path,r,m=metal):
 pts=list(map(V,path));out=[pts[0]]
 for i in range(1,len(pts)-1):
  p=pts[i];a=p.lerp(pts[i-1],.33);b=p.lerp(pts[i+1],.33)
  out.extend([a*(1-t)**2+p*(2*t*(1-t))+b*t*t for t in [k/12 for k in range(13)]])
 return sweep(n,out+[pts[-1]],r,m)
from mathutils import Matrix
C=V((0,-1.6932,.094))
def around(c,r):return Matrix.Translation(c)@r@Matrix.Translation(-c)
T=around(C,Matrix.Rotation(radians(4),4,'X'))
def mm(p):return T@(V(p)*.001)*1000
def worldmap(o,fn):
 # apply deformation in world space including shape keys
 M=o.matrix_world.copy();I=M.inverted()
 if o.data.shape_keys:
  for k in o.data.shape_keys.key_blocks:
   for v in k.data:v.co=I@fn(M@v.co)
  for i,v in enumerate(o.data.vertices):v.co=o.data.shape_keys.key_blocks[0].data[i].co
 else:
  for v in o.data.vertices:v.co=I@fn(M@v.co)
 o.data.update()
def lerpmap(o,f):worldmap(o,lambda p:p.lerp(T@p,f(p)))
root=bpy.data.objects['J80   /   Front axle | center']
# preserve wheel centers; pitch wheel-end castings by -1 degree around hub axis for caster.
for o in list(scene.objects):
 if o.type!='MESH':continue
 if o.users_collection[0].name.startswith(('F ','Front | E-locker','09 Panhard bracket')):
  r=T
  if o.users_collection[0].name.startswith('F 05'):
   r=around(C,Matrix.Rotation(radians(-1),4,'X'))
  o.matrix_world=r@o.matrix_world
 elif o.name.startswith(('LH forward ','RH forward ','LH aft ','RH aft ')):
  o.matrix_world=T@o.matrix_world
 elif ' | forged leading arm' in o.name:
  lerpmap(o,lambda p:max(0,min(1,(-p.y-.855)/.68)))
 elif o.name.startswith('01 Panhard '):
  lerpmap(o,lambda p:max(0,min(1,(.316-p.x)/.819)))
 elif o.name.startswith('07 Coil '):
  worldmap(o,lambda p:p.lerp(T@p,1-max(0,min(1,(p.z-.21)/.28))))
 elif o.name.startswith('08 '):
  side='LH' if ' LH ' in o.name else 'RH';s=1 if side=='LH' else -1
  k=V((s*.641,-1.6932,.094))
  a=V((-s*tan(radians(13)),tan(radians(3)),1)).normalized()
  b=V((-s*tan(radians(13)),tan(radians(4)),1)).normalized()
  K=around(k,a.rotation_difference(b).to_matrix().to_4x4())
  if 'swept steering arm' in o.name:
   worldmap(o,lambda p:(K@p).lerp(p-Z*.036,max(0,min(1,(p.y+1.65)/.12))))
  elif ' rear ' in o.name:o.location.z-=.036
  elif 'relay horn' in o.name:worldmap(o,lambda p:(K@p).lerp(p,max(0,min(1,(-p.y-1.735)/.12))))
  elif ' front ' not in o.name:o.matrix_world=K@o.matrix_world
# Restore the measured 29-inch span without moving wheel centers or frame.
# Both estimated axle bores shift together. Keep the crown and welded feet put.
bpy.context.view_layer.update()
shift = -.003009156
for o in list(scene.objects):
 if o.type!='MESH':continue
 if o.name.startswith(('LH forward ','RH forward ','LH aft ','RH aft ')):
  o.matrix_world=Matrix.Translation(Y*shift)@o.matrix_world
 elif ' | forged leading arm' in o.name:
  worldmap(o,lambda p:p+Y*shift*max(0,min(1,(-p.y-1)/.50)))
 elif o.name.startswith(('F LH radius clevis cheek','F RH radius clevis cheek')):
  worldmap(o,lambda p:p+Y*shift*max(0,min(1,(.108-p.z)/.022)))
# remove bent ends and replace with collinear forged ends.
for o in list(scene.objects):
 if o.name.startswith('02 Tie rod '):
  if any(k in o.name for k in ['forged end','adjuster thread']):bpy.data.objects.remove(o,do_unlink=True)
  elif o.name.startswith(('02 Tie rod RH','02 Tie rod LH')):o.location.z-=.036
ax='02 Tie rod';group=bpy.data.objects['02 Tie rod cross tube'].users_collection[0]
base=V()
for s in [-1,1]:
 p=V((s*602,-1514.2,75));v=X*-s
 rod('straight forged end',p,p+v*117,12.7,metal,48)
 for t in range(90,106,2):cyl('end thread',p+v*t,v,13.55,1,bush,32)
# Increase estimated steering lever lengths only at the ends. Keep the
# kingpins, hub centers, gear, pitman and steering damper fixed.
rear_shift=50.0
front_shift=-63.0
def ramp(x):return max(0,min(1,x))
bpy.context.view_layer.update()
for o in scene.objects:
 if o.type!='MESH':continue
 n=o.name
 # Leave the checkpoint arm contour intact after pickup alignment.
 if n.startswith(('02 Tie rod clamp','02 Tie rod pinch','02 Tie rod split sleeve')):
  o.matrix_world=around(V((0,-1.5142,.075)),Matrix.Rotation(pi,4,'X'))@o.matrix_world
 if n.startswith('02 Tie rod ') or (n.startswith('08 ') and ' knuckle rear ' in n):
  o.matrix_world=Matrix.Translation(Y*(rear_shift*.001))@o.matrix_world
 elif 'knuckle swept steering arm' in n:
  worldmap(o,lambda p:p+Y*(rear_shift*.001*ramp((p.y+1.65)/.108)))
 elif 'knuckle relay horn' in n:
  worldmap(o,lambda p:p+Y*(front_shift*.001*ramp((-p.y-1.742)/.104)))
 elif 'knuckle front ' in n or n.startswith('05 Drag link RH relay'):
  o.matrix_world=Matrix.Translation(Y*(front_shift*.001))@o.matrix_world
 elif n.startswith('05 Drag link ') and not ('pitman' in n or 'damper' in n):
  worldmap(o,lambda p:p+Y*(front_shift*.001*ramp((.41043-p.x)/1.02643)))
# shock geometry from shock02 refit by rerunning front portion; all existing front shock objects removed.
for o in list(scene.objects):
 if o.name.startswith(('Front LH shock','Front RH shock')):bpy.data.objects.remove(o,do_unlink=True)
for c in list(bpy.data.collections):
 if c.name in ['Front LH shock','Front RH shock']:bpy.data.collections.remove(c)
bush=mat('Shock washers',(.38,.39,.4))
root=bpy.data.collections['J80 | Stock twin tube shocks 02']
paint=mat('Satin black damper',(.065,.085,.098))
chrome=mat('Chrome rod',(.68,.74,.81));chrome.metallic=.95
report={}
def centered(n,p,u,v,w,r,m):
 return cyl(n,p+u*(v+w)/2,u,r,w-v,m)
def stem(n,p,a,normal,inner,outer):
 # Grommets conform to the mount plane. Both ends seat on perpendicular cups.
 shoulder=p+a*(inner+25.4)
 rod(n+' threaded stud',p-a*(outer+33),shoulder,6,bolt,40)
 for j,h in [(1,inner),(-1,outer)]:
  l=25.4 if j==1 else 18
  k=a*j
  ob=turn(n+' grommet',p,k,[(h,6.2),(h,16),(h+2,17.8),(h+l-5,17.5),(h+l-3,16),(h+l-3,6.2)],rub,48,True)
  for v in ob.data.vertices:
   d=v.co*1000-p;t=d.dot(k)
   f=max(0,min(1,1-(t-h)/(l-3)))
   v.co+=k*((h-d.dot(normal*j))/normal.dot(a))*f*.001
  turn(n+' dished cup',p,k,[(h+l-3,6.1),(h+l-3,15),(h+l-6,19),(h+l-4,20),(h+l,16),(h+l,6.1)],bush,48,True)
 turn(n+' hex nut',p,-a,[(outer+18,6),(outer+18,11),(outer+27,11),(outer+29,9),(outer+29,6)],bolt,6,True)
 return shoulder
for front in (True,):
 for s,side in [(1,'LH'),(-1,'RH')]:
  ax=('Front ' if front else 'Rear ')+side+' shock'
  group=col(ax,root)
  mn,mx=(353.06,601.98) if front else (360.68,604.52)
  if front:
   b=mm((s*492,-1579.2,98));t=V((s*448,-1501,693))
   normal=V((0,sin(radians(6.3)),cos(radians(6.3))))
   depth=3.5
  else:
   pin=bpy.data.objects['R '+side+' shock eye pin']
   b=sum((pin.matrix_world@v.co for v in pin.data.vertices[80:160]),V())*12.5
   pinaxis=V((0,cos(radians(4)),-sin(radians(4))))
   normal=V((-s*sin(radians(11)),0,cos(radians(11))))
   ux=Y.cross(normal)
   bosses=[bpy.data.objects[side+' perch hollow boss '+i] for i in ['-0.046','0.046']]
   mid=sum((sum((o.matrix_world@v.co for v in o.data.vertices),V())*(1000/len(o.data.vertices)) for o in bosses),V())/2
   old=bpy.data.objects[side+' rear perch pierced doubler']
   for part in bosses+[old]:
    original.remove(part)
    bpy.data.objects.remove(part,do_unlink=True)
   depth=2.5;t=mid-normal*3.75
   pad=plate('flush stem reinforcement',t,ux,Y,[(-64,-26),(-45,-32),(47,-32),(63,-24),(63,24),(45,31),(-51,31),(-64,23)],5,plateM,[(t,normal,20,28)],1)
  a=(t-b).normalized()
  if front:
   lo=stem('lower',b,a,T.to_3x3()@Z,3.5,6.7)
  else:
   lo=b
   ring('eye sleeve',b-pinaxis*.4,pinaxis,9.1,12,45.2,bush)
   ring('eye rubber',b,pinaxis,12,20,42,rub)
   ring('eye shell',b,pinaxis,20,24,37,paint)
   ring('pin washer',b-pinaxis*24.6,pinaxis,7.25,18,3.2,bush)
   turn('pin nut',b,-pinaxis,[(26.2,8.2),(26.2,12.5),(37,12.5),(39,11),(39,8.2)],bolt,6,True)
  hi=t-a*(depth+25.4);L=(hi-lo).length
  assert mn<L<mx
  report[ax]=dict(lower_mm=list(b),upper_mm=list(t),compressed_mm=mn,extended_mm=mx,installed_mm=L,mount_span_mm=(t-b).length,compression_left_mm=L-mn,extension_left_mm=mx-L)
  print(ax,report[ax],flush=True)
  start=0 if front else 21
  end=mn-21
  turn('reservoir 38.1 OD',lo,a,[(start,10),(start+3,16),(start+8,19.05),(end-5,19.05),(end-2,18.4),(end-2,17),(start+9,17),(start+6,10)],paint,64,True)
  centered('base cap',lo,a,start,start+7,11,paint)
  ring('working cylinder',lo+a*((start+9+end-6)/2),a,12.5,14.25,end-6-start-9,steel)
  centered('base valve',lo,a,start+6,start+15,14,dark)
  turn('rod guide',lo,a,[(end-7,7),(end-7,17),(end-2,19),(end,18),(end,7)],metal,48,True)
  moving=len(objects)
  stem('upper',t,-a,-normal,depth,depth)
  piston=start+30+L-mn
  centered('piston',lo,a,piston-6,piston+6,12.45,metal)
  centered('polished shaft',lo,a,piston+5,L,7,chrome)
  shield=mx-end+16
  turn('dust shield',hi,a,[(-shield,20.9),(-shield,23),(-shield+3,23),(-shield+5,22),(-10,22),(-5,20),(-1,14),(0,8),(-4,8),(-7,17),(-11,20.5),(-shield+4,20.5)],paint,64,True)
  centered('rod shoulder',hi,a,-6,0,10,metal)
  ctrl=bpy.data.objects.new(ax+' | stroke',None);group.objects.link(ctrl);ctrl.empty_display_size=.015;ctrl.location=lo*.001
  ctrl['length_mm']=L;ctrl.id_properties_ui('length_mm').update(min=mn,max=mx,default=L)
  ctrl['mount_span_mm']=(t-b).length
  for o in objects[moving:]:
   for j in range(3):
    dr=o.driver_add('location',j).driver;v=dr.variables.new();v.name='length';v.targets[0].id=ctrl;v.targets[0].data_path='["length_mm"]'
    dr.expression=f'(length-{L})*{a[j]*.001}'
(O/'Lengths.json').write_text(json.dumps(report,indent=2))
bpy.context.view_layer.update()
def tree(o):
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
root=col('J80 | Anti-roll bars')
def fast(n,p,a,r,h):
 rod(n+' bolt',p-a*h,p+a*(h+12),r,bolt)
 hexhead(n+' head',p-a*h,-a,r*1.6)
 hexhead(n+' nut',p+a*h,a,r*1.6)
# Complete 05. All pickup locations below are in design-pose world mm.
with (P.parents[1]/'data/current_design_points_mm.csv').open(encoding='utf-8-sig') as fp:
 design={(a,k):V(tuple(map(float,r[:3]))) for a,k,*r in list(csv.reader(fp))[1:]}

# Re-clock the existing clevis about the axle tube. Keep its pin bore concentric
# and the frame eye fixed. Only the straight link tube changes length.
for s,side in [(-1,'RH'),(1,'LH')]:
 label='Rear '+side+' lower link'
 fixed=design[label,'Frame']
 old=V((s*498.5,1164.3695,-12.7881))
 new=design[label,'Axle']
 hub=V((old.x,1156.8,94))
 assert abs((old-hub).length-(new-hub).length)<.01
 clock=(old-hub).rotation_difference(new-hub)
 align=(old-fixed).rotation_difference(new-fixed)
 along=(old-fixed).normalized()
 for o in list(scene.objects):
  if o.type!='MESH':continue
  if o.name.startswith('R '+side+' lower arm '):
   worldmap(o,lambda v:(hub+clock@(v*1000-hub))*.001)
  elif o.name.startswith(label+' Axle ') or o.name.startswith(label+' weld ') and o.name.endswith('.001'):
   worldmap(o,lambda v:(new+align@(v*1000-old))*.001)
  elif o.name.startswith(label+' weld '):
   worldmap(o,lambda v:(fixed+align@(v*1000-fixed))*.001)
  elif o.name==label+' tube':
   def shorten(v):
    u=v*1000-fixed
    a=u.dot(along)
    # Preserve the original overlap at each weld neck.
    t=max(0,min(1,(a-27)/((old-fixed).length-54)))
    return (fixed+align@u+(new-fixed).normalized()*(((new-fixed).length-(old-fixed).length)*t))*.001
   worldmap(o,shorten)
bpy.context.view_layer.update()
enamel=mat('Stabilizer | blue enamel',(.046,.225,.321))
def barclamp(p,r,width,up,spacing):
 # The D-flat seats against the underside of the mounting plate.
 y=up.cross(X);h=22.5;rad=r+7;w=width/2
 section=[(rad*cos(k*pi/32),-rad*sin(k*pi/32)) for k in range(33)]
 plate('D bushing',p,y,up,section+[(-rad,h),(rad,h)],width,rub,[(p,X,2*r,width+10)],.45)
 profile=[(rad+3,h)]+[((rad+3)*cos(k*pi/32),-(rad+3)*sin(k*pi/32)) for k in range(33)]+[(-rad-3,h),(-rad,h)]+section[::-1]+[(rad,h)]
 plate('formed clamp',p,y,up,profile,width-2,steel,b=.65)
 for j in [-1,1]:
  u=y*j;land=p+up*(h-2)+u*(spacing/2)
  tab=[(rad+.4-spacing/2,-w+1),(7,-w+1),(10,-w+4),(10,w-4),(7,w-1),(rad+.4-spacing/2,w-1)]
  plate('clamp tab',land,u,X,tab,4,steel,[(land,up,10.6,18)],.55)
  rod('clamp bolt shank',land-up*2,land+up*10,5,bolt)
  hexhead('clamp bolt',land-up*2,-up,8)
def joint(n,p,width):
 ring(n+' sleeve',p,X,7.1,9,width,bush)
 ring(n+' rubber',p,X,9,13,width-1,rub)
 ring(n+' eye',p,X,13,16,width-4,metal)
def cushions(p,a,h,slope=0):
 for j in (-1,1):
  k=a*j
  cushion=turn('link rubber',p,k,[(h,6.6),(h,13),(h+2,15),(h+10,15),(h+12,13),(h+12,6.6)],rub,40,True)
  if slope:
   # Conform only the seat to the inclined shelf. The steel cup stays square.
   for v in cushion.data.vertices:
    d=v.co*1000-p
    v.co.z+=.001*slope*d.y*max(0,min(1,(h+12-d.dot(k))/12))
   cushion.data.update()
  turn('link cup',p,k,[(h+12,6.6),(h+12,13),(h+10,15),(h+11,16.5),(h+14,14),(h+14,6.6)],light,40,True)
 hexhead('link nut',p+a*(h+14),a,10)
def blade(p,a,t):
 # Flatten the bar before the cross-drilled eye.
 u=a.cross(t).normalized()
 outline=[(16*cos(i*pi/24),-16*sin(i*pi/24)) for i in range(25)]+[(-14,24),(-10,35),(10,35),(14,24)]
 plate('forged tip',p,u,t,outline,12,enamel,[(p,a,14.6,28)],1.5)
 return p+t*29
def ball_hanger(q,c,s):
 # The stud bears on just the inboard plate. The socket, neck and foot
 # articulate together. Coordinates along the stud increase outboard.
 a=X*s
 turn('ball stud',q,a,[(-42,5.5),(-41,6.65),(-22.2,6.8),(-22.2,8.7),(-20,8.7),
      (-18,6.3),(-9,6.3)]+[(11*sin(radians(t)),11*cos(radians(t))) for t in range(-55,90,4)],light,48)
 hexhead('ball stud nut',q-a*30.14,-a,10.6)
 seat=[(11.16*sin(radians(t)),11.16*cos(radians(t))) for t in range(-36,85,3)]
 turn('spherical socket',q,a,seat+[(14,1.2),(14,10),(12,14),(9,16),(-5,16),(-8,14),(-8,10)],steel,56,True)
 cyl('socket cap',q+a*14,a,10.2,2,edge)
 turn('joint boot',q,a,[(-20,6.4),(-20,9),(-18,9),(-15,13),(-12,14),(-10,13),(-9,14),
      (-8,14),(-8,10),(-12,10),(-16,6.4)],rub,48,True)
 ring('boot clip',q-a*18.6,a,9,9.6,1.5,light)
 sole=c+Z*25.5
 plate('hanger foot',sole,X,Y,rect(39,92,5),6,steel,[(sole+j*Y*34,Z,10.6,25) for j in [-1,1]])
 length=q.z-sole.z-3
 turn('ball hanger link',q,-Z,[(12.2,6.8),(16,10),(22,9),(length-9,9),(length-3,12),(length+.6,14)],steel)
 barclamp(c,14,34,Z,68)

def axle_blade(p,s):
 # A forged, transverse eye fits between the 34 mm clevis ears.
 ring('eye sleeve',p,X,6.96,8.7,34,bush)
 ring('eye bush',p,X,8.7,12,20,rub)
 for j in (-1,1):
  ring('eye thrust face',p+X*j*11,X,8.7,14.8,2,rub)
  ring('eye spacer',p+X*j*14.5,X,8.7,12,5,light)
 fast('clevis pin',p,X*s,6.8,21)
 outline=[(17.5*cos(i*pi/32),-17.5*sin(i*pi/32)) for i in range(33)]
 t=V((0,1,-.19)).normalized()
 normal=X.cross(t)
 plate('forged tip',p,normal,t,outline+[(-16,21),(-14,32),(14,32),(16,21)],20,enamel,[(p,X,24,50)],1.1)
 # Blend from a rounded rectangular forging to the round section.
 sections=[]
 for l,w,h,power in [(23,9.8,15.2,.35),(31,10,14.3,.45),(41,12.5,14,.75),(55,14,14,1),(60,14,14,1)]:
  def curve(x):return math.copysign(abs(x)**power,x)
  sections.append([p+t*l+X*w*curve(cos(i*pi/16))+normal*h*curve(sin(i*pi/16)) for i in range(32)])
 wrap('forged neck',sections,enamel,True)
 return p+t*59.5

def front_bar():
 # Return from each direct axle eye to the chassis bearing.
 halves=[]
 for s,side in [(-1,'RH'),(1,'LH')]:
  key='front sway '+side
  q,c,e=[design[key,k] for k in ('frame ball center','D-bushing center','bar end eye')]
  ball_hanger(q,c,s)
  start=axle_blade(e,s)
  stop=V((s*353,c.y-32,c.z))
  pts=[]
  for j in range(21):
   t=j/20
   u=min(1,t*1.48)
   v=start.lerp(stop,u*u*(3-2*u))
   v.y=start.y+(stop.y-start.y)*t
   v.z-=.19*(stop.y-start.y)*t*(1-t)**2
   pts.append(v)
  for j in range(1,25):
   t=j*pi/48
   pts.append(V((s*(321+32*cos(t)),stop.y+32*sin(t),c.z)))
  pts.extend([c,c-X*s*22])
  halves.append(pts)
 # Split the 124 mm change equally. Lower the hangers by 62 and
 # change the old 12 mm rise to a 50 mm dip under the
 # projected pinion line while keeping both bearing runs straight.
 path=halves[0]
 for x0,x1,depth0,depth1 in [(-279,-194,0,50),(-116,0,50,0)]:
  for j in range(33):
   u=j/32
   p=V((x0+(x1-x0)*u,c.y,c.z-depth0-(depth1-depth0)*u*u*(3-2*u)))
   if (p-path[-1]).length>.01:path.append(p)
 path+=halves[1][::-1]
 # Parallel transport keeps the tube section normal to its centerline.
 rings=[];u=X
 for j,p in enumerate(path):
  t=(path[min(j+1,len(path)-1)]-path[max(0,j-1)]).normalized()
  u=(u-t*u.dot(t)).normalized()
  v=t.cross(u)
  rings.append([p+14*(u*cos(i*pi/16)+v*sin(i*pi/16)) for i in range(32)])
 wrap('28mm bar',rings,enamel,True)

ax='Front stabilizer';group=col(ax,root)
front_bar()
# Replace the two old pads and the bolt-on shelf on each side. The LH rail
# has the measured pair of openings. Use its aft station for both brackets.
old_shelves=[o for o in scene.objects if o.name.startswith(('LH rear stabilizer |','RH rear stabilizer |'))]
assert len(old_shelves)==6
for ob in old_shelves:bpy.data.objects.remove(ob,do_unlink=True)

ax='Rear stabilizer';group=col(ax,root)
def rear_shelf(q,side):
 # Fit the two feet to the actual lower rail face, including the kick-up slope.
 rail=tree(bpy.data.objects[side+' pressed box rail'])
 def height(y):
  p=rail.ray_cast(V((q.x,y,0))*.001,Z)[0]
  assert p is not None
  return p.z*1000
 zf,za=height(q.y-53),height(q.y+53)
 along=V((0,106,za-zf)).normalized()
 normal=X.cross(along)
 # A level pierced floor carries both rubber cushions. Splayed sides rise
 # to two sloping feet with an open center for access to the stud nut.
 plate(side+' stud shelf',q,X,Y,rect(50,83,4),4.5,steel,[(q,Z,14,24)],1.1)
 for j in (-1,1):
  top=V((q.x,q.y+j*53,zf if j<0 else za))
  plate(side+' rail pad',top-normal*3,X,along,rect(54,32,4),6,plateM,b=.9)
  foot=top-normal*8.25
  plate(side+' bracket foot',foot,X,along,rect(50,31,3),4.5,steel,[(foot,normal,10.6,24)],.9)
  rod(side+' pad stud',top-normal*21,top-normal*3,5,bolt)
  hexhead(side+' foot nut',top-normal*10.5,-normal,8.7)
 def underside(dy):
  return (zf+za)*.5-q.z+dy*along.z/along.y-9.6/normal.z
 outline=[(-39,.9),(39,.9),(43,5),(43,underside(43)-7),(48,underside(48)-2),
          (65,underside(65)),(-65,underside(-65)),(-45,underside(-45)-1)]
 for j in (-1,1):
  plate(side+' folded bracket web',q+X*j*23,Y,Z,outline,4,steel,b=.85)

rpath=[]
for s,side in [(-1,'RH'),(1,'LH')]:
 key='rear sway '+side
 c,q,e=[design[key,k] for k in ('D-bushing center','frame stud','bar end eye')]
 rear_shelf(q,side)
 barclamp(c,12.5,37,Matrix.Rotation(radians(-4),3,'X')@Z,68)
 joint('lower link',e,28)
 eye=e-X*s*20
 fast('lower pin',e-X*s*6,X*s,7,20)
 cushions(q,Z,2.25)
 assert (q-e).cross(Z).length<.01
 rod('upper stud',q+Z*31,q-Z*26,6.5,bolt)
 rod('end link',e+Z*14,q-Z*16.25,9,metal,40)
 tip=blade(eye,X,V((0,1,-.35)).normalized())
 # Long forward lever with a shallow bend between the clevis and shock box.
 pts=[tip,V((s*558,970,-3)),V((s*566,1064,-52)),V((s*568,1119,-62)),
      V((s*560,1154,-37)),V((s*547,1217,c.z)),V((s*507,c.y,c.z)),
      V((s*477,c.y,c.z)),V((s*386,c.y,c.z)),V((s*260,c.y+105,c.z-32)),V((s*45,c.y+105,c.z-32))]
 rpath+=pts if s<0 else pts[::-1]
bend('25mm bar',rpath,12.5,enamel)
bpy.context.view_layer.update()
# Check overlaps involving the new bars and straight tie rod against the rest.
ts={o:tree(o) for o in scene.objects if o.type=='MESH' and not o.hide_render}
hits={}
for o in [o for o in ts if o.name.startswith(('Front stabilizer','Rear stabilizer','02 Tie rod cross tube','02 Tie rod straight forged end'))]:
 hs=[b.name for b in ts if b!=o and ts[o].overlap(ts[b]) and not b.name.startswith(o.name.split(' ')[0]+' stabilizer')]
 if hs:hits[o.name]=hs
print('HITS',json.dumps(hits),flush=True);(O/'Contact.json').write_text(json.dumps(hits,indent=2))
def ctr(n):
 o=bpy.data.objects[n];return sum((o.matrix_world@v.co for v in o.data.vertices),V())/len(o.data.vertices)
for s,side in [(-1,'RH'),(1,'LH')]:
 d=ctr('08 '+side+' knuckle upper outer race')-ctr('08 '+side+' knuckle lower outer race')
 print(side,'caster',math.degrees(math.atan2(d.y,d.z)),'sai',math.degrees(math.atan2(-s*d.x,d.z)))
d=ctr('F Pinion nut')-ctr('F Pinion seal');print('front pinion nose up',math.degrees(math.atan2(d.z,d.y)))
if '--quick' not in sys.argv:
 view('FrontMount',(.16,-1.096,.13),(.318,-1.37,.158),.363,1550,1120)
 view('FrontClevis',(.14,-1.431,.255),(.396,-1.575,.161),.242,1550,1120)
 view('FrontPinion',(-.164,-.964,.173),(-.164,-1.37,.153),.55,1550,1070)
 view('FrontBar',(0,-.987,.15),(0,-1.365,.15),1.08,1770,930)
 view('RadiusArm',(.844,-1.083,.017),(.396,-1.332,.107),1.18,1650,1080)
 view('RearAlignment',(1.35,.8034177,.18),(.55,.8034177,.18),.508,1550,1120)
 view('RearMount',(1.24,.503,-.052),(.551,.82,.169),.475,1550,1120)
 view('RearPassage',(.91,.55,-.202),(.516,1.024,.071),.752,1630,1120)
 view('RearLever',(.178,.892,-.251),(.534,1.015,.081),.724,1630,1120)
 view('FrontUnder',(0,-.45,-1.14),(0,-1.53,.105),1.83,1650,950)
 view('RearUnder',(0,.21,-1.28),(0,1.16,.12),1.82,1650,950)
 view('Front',(-1.66,-.48,-.56),(0,-1.53,.245),1.96,1720,950)
 cam=bpy.data.objects['FrontBar']
 scene.camera=cam
 scene.render.resolution_x=1770;scene.render.resolution_y=930
 viewport((0,-1.365,.15),.775,cam)
scene.render.filepath='//FrontBar.png'
bpy.ops.wm.save_as_mainfile(filepath=str(O/'J80_Chassis_Complete_05.blend'),compress=True)



