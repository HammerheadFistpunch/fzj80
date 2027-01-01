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
metal=mat('Forged steel | satin graphite',(.125,.158,.171))
rub=mat('Bushing rubber',(.036,.043,.051))
bush=mat('Sleeve | phosphate',(.39,.36,.30))
blue=mat('OE spring enamel',(.074,.128,.141))
zinc=mat('Zinc',(.55,.443,.245))
bronze=mat('Damper ochre',(.65,.362,.066))
root=col('J80 | Rear suspension 01')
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
def collar(n,p,a,R,L,m=steel,N=48):
 return turn(n,p,a,[(-L/2,R-1),(-L/2+1,R),(L/2-1,R),(L/2,R-1)],m,N)
import json
links={}
def eye(label,p,axis,gap,wall,R,boltR):
 # Between the cheek faces. Hold the sleeve against the faces and recess the rubber.
 h=gap/2;f=h+wall
 w=min(gap-9,49 if R>30 else 39)
 ring(label+' housing',p,axis,R-5,R,w,metal)
 ring(label+' bonded bush',p,axis,boltR+3.5,R-5,w+3,rub)
 ring(label+' inner sleeve',p,axis,boltR+.1,boltR+3.5,gap,bush)
 for j in [-1,1]:
  ring(label+' thrust face',p+j*axis*(w/2+1.4),axis,boltR+4,R-3,2.6,rub)
 rod(label+' bolt shank',p-axis*(f+16),p+axis*(f+1),boltR,bolt)
 hexhead(label+' head',p+axis*f,axis,boltR*1.52)
 ring(label+' washer',p-axis*(f+1),axis,boltR+.2,boltR*1.76,2,bush)
 turn(label+' locknut',p-axis*f,-axis,[(2,boltR+.1),(2,boltR*1.58),(11,boltR*1.58),(13,boltR*1.32),(13,boltR+.1)],bolt,6,True)
 point(label,p,boltR*2,'X' if axis.x else 'Y','Sleeve span %.1f mm'%gap)
def link(a,b,ra,rb,r):
 d=(b-a).normalized();length=(b-a).length
 links[ax]={'frame':list(a),'axle':list(b),'centers_mm':round(length,3),'tube_OD_mm':2*r}
 tube=rod('tube',a+d*(ra-5),b-d*(rb-5),r,metal,48)
 tube['centers_mm']=length
 for p,v,R in [(a,d,ra),(b,-d,rb)]:
  turn('weld neck',p,v,[(R-8,r+1),(R-4,r+2.7),(R,r+2.4),(R+4,r+.5),(R+7,r)],metal)
  collar('weld bead',p+v*(R+2),v,r+2.7,3.6,steel)
for s,side in [(1,'LH'),(-1,'RH')]:
 for upper in [False,True]:
  start('Rear '+side+(' upper link' if upper else ' lower link'))
  x=s*(249.5 if upper else 498.5)
  a=V((x,828,232) if upper else (x,407,78))
  b=V((x,1168.8,238) if upper else (x,1171.8,-12))
  R=26 if upper else 32
  eye('Frame',a,X*s,47 if upper else 69,10 if upper else 6,R,9)
  eye('Axle',b,X*s,52.5 if upper else 70.5,5,R,9)
  link(a,b,R,R,15 if upper else 19)
start('Rear panhard')
a=V((-576,1371,188));b=V((434,1303.8,162))
eye('Frame',a,Y,49,9,25,8)
eye('Axle',b,Y,53.5,6,25,8)
link(a,b,25,25,15)
for s,side,H,wire in [(1,'LH',476.25,15.5),(-1,'RH',469.9,15.2)]:
 start('Rear '+side+' coil')
 iso=bpy.data.objects[side+' rear annular spring isolator']
 vs=[iso.matrix_world@v.co*1000 for v in iso.data.vertices]
 hi=V([.5*(min(v)+max(v)) for v in zip(*vs)]);hi.z=min(p.z for p in vs)
 lo=V((s*428,1156.8,159))
 turns=6.25;r=wire*.5;R=69.85+r
 def helix(height,top):
  path=[]
  for i in range(501):
   h=i/500*turns;ang=2*pi*h+pi/2
   rise=min(.75,h)*wire*1.065+max(0,min(h-.75,turns-1.5))*(height-wire-1.5*wire*1.065)/(turns-1.5)+max(0,h-turns+.75)*wire*1.065
   t=rise/(height-wire)
   path.append(lo.lerp(top,t)+V((s*R*cos(ang),R*sin(ang),r-wire*t)))
  return path
 path=helix(hi.z-lo.z,hi);free=helix(H,lo+Z*H)
 coil=sweep('stock spring',path,r,blue,20)
 coil.shape_key_add(name='Installed');key=coil.shape_key_add(name='Free length')
 for i,v in enumerate(free):
  for j in range(i*20,i*20+20):key.data[j].co+=(v-path[i])*.001
 for name,val in dict(wire_mm=wire,free_mm=H,ID_mm=139.7,turns=turns,installed_seat_mm=hi.z-lo.z,provisional_rate_N_m=25393.4).items():coil[name]=val
 point('lower seat',lo,'','Z','Axle coil land');point('upper seat',hi,'','Z','Underside of annular isolator')
bpy.context.view_layer.update()
def tree(o):
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
orig=[o for o in original if o.type=='MESH' and not o.hide_render and max((o.matrix_world@V(v)).y for v in o.bound_box)>.24]
ts={o:tree(o) for o in orig+objects}
hits=[];bad=[]
for i,o in enumerate(objects):
 bm=bmesh.new();bm.from_mesh(o.data)
 if any(not e.is_manifold for e in bm.edges):bad.append(o.name)
 bm.free()
 for b in orig+objects[:i]:
  if b.get('rear_part')==o['rear_part']:continue
  if ts[o].overlap(ts[b]):hits.append((o.name,b.name))
print('built',len(objects),'bad',bad,flush=True)
(O/'touch.json').write_text(json.dumps(hits,indent=1))
(O/'Links.json').write_text(json.dumps(links,indent=2))
with (O/'Geometry_mm.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['Group','Feature','X','Y','Z','Bolt mm','Axis','Basis']);w.writerows(data)
cam=view('Rear',(-1.6,3.87,-.94),(0,1.065,.17),2.24,1780,1030)
view('Links',(1.54,-.91,-1.08),(0,.962,.11),2.17,1780,1080)
view('Upper',(-.77,.42,.03),(-.24,.97,.225),.68,1260,850)
view('Spring',(.89,2.48,.29),(.43,1.175,.28),.67,1200,980)
view('Panhard',(0,3.87,.067),(0,1.28,.179),1.65,1850,765)
hide=[ob for ob in original if ob.type=='MESH' and not ob.hide_render and not ob.name.startswith('R ')]
for ob in hide:ob.hide_render=True
view('Layout',(1.21,-1.46,1.86),(0,.917,.179),2.02,1840,1090)
for ob in hide:ob.hide_render=False
bpy.ops.object.select_all(action='DESELECT')
for ob in objects:ob.select_set(True)
bpy.ops.wm.obj_export(filepath=str(O/'Rear_parts.obj'),export_selected_objects=True,forward_axis='Y',up_axis='Z')
bpy.ops.object.select_all(action='DESELECT')
viewport((0,1.05,.17),1.48,cam);scene.camera=cam;scene.render.resolution_x=1780;scene.render.resolution_y=1030;scene.render.filepath='//Rear.png'
bpy.ops.wm.save_as_mainfile(filepath=str(O/'J80_Rear_Suspension_01.blend'),compress=True)
