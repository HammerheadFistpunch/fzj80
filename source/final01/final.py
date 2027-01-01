"""J80 front suspension 01. Blender 4.5. Dimensions in mm, exported in metres."""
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
 if ' | forged leading arm' in n:
  # Keep the forged section, set the rise behind the steering sweep.
  def relief(p):
   a=ramp((p.y+1.570)/.135)
   b=ramp((-p.y-1.110)/.245)
   return p-Z*(.056*a*a*(3-2*a)*b*b*(3-2*b))
  worldmap(o,relief)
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
def collar(n,p,a,r,l,m=steel):return cyl(n,p,a,r,l,m)
root=col('J80 | Anti-roll bars')
def fast(n,p,a,r,h):
 rod(n+' bolt',p-a*h,p+a*(h+12),r,bolt)
 hexhead(n+' head',p-a*h,-a,r*1.6)
 hexhead(n+' nut',p+a*h,a,r*1.6)
def barclamp(p,r,width,normal,sp):
 # rubber saddle with flat mounting land and rounded U strap, open bore along X
 w=width/2;a=normal.normalized();d=X.cross(a).normalized()
 rings=[]
 for j in [-1,1]:
  pts=[]
  for k in range(65):
   theta=k*pi/32;u=cos(theta);v=sin(theta)
   pts.append(p+X*j*w+d*(r+8)*u+a*max(-(r+8), (r+8)*v))
  rings.append(pts)
 # use annular rubber bushing and formed strap with tabs
 ring('D bushing',p,X,r,r+7,width,rub)
 cross=[]
 for R,seq in [(r+10,range(33)),(r+7,reversed(range(33)))]:
  for k in seq:
   theta=k*pi/32;cross.append(a*(R*sin(theta))+d*(R*cos(theta)))
 wrap('formed clamp',[[p+X*j*w+v for v in cross] for j in [-1,1]],steel,True)
 for j in [-1,1]:
  land=p+d*j*sp/2-a*(r+8)
  plate('clamp tab',land,X,d,rect(width,15,3),4,steel,[(land,a,10.5,20)],.8)
  rod('clamp bolt shank',land+a*3,land-a*10,5,bolt);hexhead('clamp bolt',land+a*2,a,8)
def linkstem(p,q):
 d=(q-p).normalized()
 rod('link shank',p-d*28,q+d*28,6.5,bush,40)
 rod('link body',p+d*26,q-d*26,10,metal,40)
 for n,t,w in [('lower',p,d),('upper',q,-d)]:
  for j in [-1,1]:
   collar(n+' rubber cushion',t+w*j*12,w,15,14,rub)
   ring(n+' cup',t+w*j*20,w,6.7,17,2.5,light)
  hexhead(n+' nut',t-w*22,-w,10)
# Front bar behind axle. D mount carrier via the axle crown clevis.
ax='Front stabilizer';group=col(ax,root)
fpath=[]
fa=mm((396.875,-1585.2,164))
# transverse pivots behind crown, away from the steering tie rod.
fy=fa.y+44;fz=fa.z+8
for s in [-1,1]:
 p=V((s*fa.x,fa.y,fa.z));c=V((s*fa.x,fy,fz))
 ring('axle carrier sleeve',p,X,7.1,13.5,34,bush)
 fast('axle carrier',p,X,7,22)
 # offset D bushing bracket from carrier
 plate('carrier',p+X*15,Y,Z,rect(36,32,5),5,steel,[(p+X*15,X,14,20)],1)
 # bridge along y between bolt and bar saddle
 rod('carrier bridge',p,c-Z*18,11,steel)
 barclamp(c,14,34,Z,60)
 q=V((s*291,-1320,228.41));e=V((s*291,-1348,147))
 ring('upper link eye',q,X,7.1,16,23,metal);ring('upper rubber',q,X,7.1,12,27,rub)
 fast('frame link',q,X,7,17)
 ring('bar tip eye',e,Z,7.1,18,12,metal)
 # stem joint to upper eye with short stem and eye
 d=(q-e).normalized();rod('endlink body',e+d*18,q-d*13,9,metal)
 for j in [-1,1]:
  collar('link cushion',e+Z*j*12,Z,14,12,rub);ring('link cup',e+Z*j*19,Z,6.7,16,2,light)
 fast('end stem',e,Z,6.5,21)
 # path from outer tip to pivot, then centre arch clears nose
 pts=[e,V((s*327,-1388,150)),V((s*440,fy+76,fz)),V((s*450,fy,fz)),V((s*361,fy,fz)),V((s*334,fy,fz)),V((s*285,fy+55,fz+66)),V((s*142,fy+74,fz+77)),V((s*45,fy+74,fz+77))]
 if s<0:fpath+=pts
 else:fpath+=pts[::-1]
bend('28mm bar',fpath,14,metal)
# Rear bar rides under the matched axle saddles and returns forward.
ax='Rear stabilizer';group=col(ax,root)
R=around(V((0,1.1568,.094)),Matrix.Rotation(radians(-4),4,'X'))
def rear(p):return R@(V(p)*.001)*1000
rpath=[]
for s in [-1,1]:
 c=rear((s*434,1254,34.25))
 barclamp(c,12.5,37,-(R.to_3x3()@Z),68)
 e=V((s*636,946,65));q=V((s*565.616,1030,280.183))
 ring('bar end eye',e,(q-e).normalized(),7,17,11,metal);linkstem(e,q)
 pts=[e,V((s*640,980,144)),V((s*628,1065,177)),V((s*569,1180,190)),V((s*563,1285,139)),V((s*542,c.y+9,c.z)),V((s*477,c.y,c.z)),V((s*386,c.y,c.z)),V((s*260,c.y+105,c.z-32)),V((s*45,c.y+105,c.z-32))]
 if s<0:rpath+=pts
 else:rpath+=pts[::-1]
bend('25mm bar',rpath,12.5,metal)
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
 view('FrontUnder',(0,-.45,-1.14),(0,-1.53,.105),1.83,1650,950)
 view('RearUnder',(0,.21,-1.28),(0,1.16,.12),1.82,1650,950)
 cam=view('Front',(-1.66,-.48,-.56),(0,-1.53,.245),1.96,1720,950)
 viewport((0,-1.53,.245),1.32,cam)
scene.render.filepath='//Front.png'
bpy.ops.wm.save_as_mainfile(filepath=str(O/'J80_Chassis_Complete_02.blend'),compress=True)



