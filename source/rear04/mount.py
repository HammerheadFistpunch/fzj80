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
def tree(o):
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
group=bpy.data.objects['J rear lateral-rod cheek 0'].users_collection[0]
ax='J';m=bpy.data.objects['J rear lateral-rod cheek 0'].data.materials[0]
# Close full width between the rolled diagonal lips with a radiused throat.
def width(u):return 29+11*max(.09,1-max(0,u-45)*.01)
def height(u):
 pts=[(26,-18),(36,-9),(70,25),(154,81),(161,86.5),(198,127),(213,143.5),(227,159)]
 return 188+next(a+(b-a)*(u-x)/(y-x) for (x,a),(y,b) in zip(pts,pts[1:]) if x<=u<=y)
rings=[]
for u in [32,36,45,70,80,105,136,154,161,198,213,221]:
 h=height(u);w=width(u)-1.4
 rings.append([V((u-576,1371+d,h+k)) for d,k in [(-w,-.5),(w,-.5),(w,4),(-w,4)]])
web=wrap('inboard closure',rings,m)
def punch(o,tool):
 md=o.modifiers.new('Form','BOOLEAN');md.operation='DIFFERENCE';md.solver='EXACT';md.object=tool
 apply(o,md);bpy.data.objects.remove(tool,do_unlink=True)
slot=[(5,-26)]+[(62+27*cos(i*pi/32),26*sin(i*pi/32)) for i in range(-16,17)]+[(5,26)]
punch(web,wrap('throat',[[V((x-576,y+1367,z)) for x,y in slot] for z in [120,275]],m,False,False,True))
soften(web,.8)
# Retain the two stock pivot planes. Remove only the old axle-side placeholder.
group=bpy.data.objects['R Track rod cheek'].users_collection[0]
for o in list(group.objects):
 if o.name.startswith('R Track rod '):bpy.data.objects.remove(o,do_unlink=True)
for o in list(scene.objects):
 if o.name.startswith(('R LH sway pad','R RH sway pad')):bpy.data.objects.remove(o,do_unlink=True)
for s in [1,-1]:
 ax='R LH' if s==1 else 'R RH'
 x=s*434;wide=s==1
 w=50 if wide else 38
 end=1336.55 if wide else 1306
 holes=[((x,y,60),Z,10.5,24) for y in (1220,1288)]
 if wide:holes.extend([((x-29,1222,60),Z,20,20),((x,1314,60),Z,14,20)])
 else:holes.append(((x+20,1251,60),Z,14,20))
 foot=plate('sway saddle land',(x,0,59),X,Y,[(-w+6,1206),(-23,1206),(-19,1195),(19,1195),(23,1206),(w-6,1206),(w-6,end-4),(w-10,end),(-w+10,end),(-w+6,end-4)],4.5,plateM,holes,.7)
 for y in (1220,1288):
  turn('captive clamp nut',V((x,y,61)),Z,[(0,5),(0,9),(7,9),(8,8),(8,5)],bolt,6,True)
 for j in [-1,1]:
  # Rolled transitions between flat clamp land and vertical side walls
  bendprof=[]
  for rad,seq in [(8.25,range(13)),(3.75,reversed(range(13)))]:
   for i in seq:
    a=i*pi/24;bendprof.append((x+j*(w-6+rad*sin(a)),65-rad*cos(a)))
  wrap('saddle radius',[[V((xx,y,zz)) for xx,zz in bendprof] for y in (1206 if j==s else 1199,end-4)],plateM,True)
  if wide:
   yz=[(1198,64),(1333,64),(1333,120),(1323,128),(1278,128),(1268,144),(1257,144),(1249,119),(1239,113),(1198,110),(1201,95),(1200,76)]
   if j==1: yz[3:6]=[(1323,134),(1283,134),(1273,144)]
  else:yz=[(1198,64),(1302,64),(1302,73),(1296,79),(1220,113),(1199,116),(1201,95),(1200,76)]
  if j==s:yz=[(max(1206,a),b) for a,b in yz]
  plate('saddle wall',(x+j*w,0,0),Y,Z,yz,4.5,plateM,[],1.4)
 if wide:
  for j in [-1,1]:
   y=1303.8+j*29.75
   poly=[(-28,61),(28,61),(28,101),(50,101),(50,126),(40,138),(17,178),(12,183),(-12,183),(-17,178),(-40,138),(-50,126),(-50,101),(-28,101)]
   if j<0:poly=[(-50,103),(50,103)]+poly[4:12]
   plate('stock panhard ear',(x,y,0),X,Z,poly,6,plateM,[((x,y,162),Y,16.5,24)],1.6)
  for j in [-1,1]:
   plate('heel flange',(x+j*39,1333,75),X,Z,rect(23,26,3),5,plateM,[],1.2)
  plate('eye cradle',(x,1303.8,124),X,Y,rect(101,57,4),5,plateM,[],1)
bpy.context.view_layer.update()
ts={o:tree(o) for o in scene.objects if o.type=='MESH' and not o.hide_render}
for o in objects:
 bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges),o.name;bm.free()
 hits=[b.name for b in ts if b!=o and ts[o].overlap(ts[b])]
 print(o.name,hits,flush=True)
bpy.ops.object.select_all(action='DESELECT')
for o in objects+[b for b in scene.objects if b.name.startswith('J ') and b.type=='MESH']:o.select_set(True)
bpy.ops.wm.obj_export(filepath=str(O/'Brackets.obj'),export_selected_objects=True,forward_axis='Y',up_axis='Z')
bpy.ops.object.select_all(action='DESELECT')
view('Frame',(-.415,1.54,-.37),(-.48,1.37,.24),.35,1350,920)
view('Pair',(0,1.86,-1.15),(0,1.226,.064),1.39,1760,730)
view('Right',(-.76,1.78,-.38),(-.434,1.245,.075),.325,1250,930)
view('Bottom',(.49,1.4,-.61),(.434,1.258,.086),.326,1260,1000)
cam=view('Left',(.74,1.91,.078),(.43,1.27,.122),.355,1400,1040)
viewport((.43,1.27,.122),.33,cam)
scene.render.filepath='//Left.png'
bpy.ops.wm.save_as_mainfile(filepath=str(O/'J80_Rear_Suspension_04.blend'),compress=True)
