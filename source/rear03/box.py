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
old=bpy.data.objects['J rear lateral-rod cheek 0']
group=old.users_collection[0];m=old.data.materials[0];ax='J'
for n in ['closed end gusset','lateral support weld flange']:
 bpy.data.objects.remove(bpy.data.objects['J '+n],do_unlink=True)
def tree(o):
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
rt=tree(bpy.data.objects['RH pressed box rail'])
ct=tree(next(o for o in scene.objects if o.name.startswith('51252A')))
def flare(u):
 a=max(0,min(1,(u-17)/19))
 return a*a*(3-2*a)*max(.09,1-max(0,u-45)*.01)
for j,s in enumerate([-1,1]):
 o=bpy.data.objects['J rear lateral-rod cheek '+str(j)]
 objects.append(o)
 bm=bmesh.new();bm.from_mesh(o.data);bm.transform(o.matrix_world);o.matrix_world.identity()
 for u in [17,20,23,26,29,32,35,36,45,136]:
  bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),plane_co=((-576+u)*.001,0,0),plane_no=X,dist=.0000001)
 for v in bm.verts:
  u=v.co.x*1000+576;z=v.co.z*1000-188
  v.co.y+=s*.011*flare(u)
  if u< -18 and z<0:v.co.x-=.001*max(0,(-z)*.27)
 bm.to_mesh(o.data);bm.free();o.data.update()
 if o.data.has_custom_normals:
  bpy.context.view_layer.objects.active=o; bpy.ops.mesh.customdata_custom_splitnormals_clear()
 outline=[]
 for u in [-50,0,35,46,49,55,72,90,110,135,160,190,260]:
  y=1371+s*(29+11*flare(u))
  p=V(((u-576)*.001,y*.001,.255))
  z=(rt if u<49 else ct).ray_cast(p,Z)[0]
  print(j,u,z,flush=True)
  outline.append((u-576,z.z*1000+1.6 if z else (313 if s<0 else 302)))
 outline +=[(-316,450),(-626,450)]
 tool=wrap('trim',[[V((x,y,z)) for x,z in outline] for y in [1290,1450]],m,False,False,True)
 md=o.modifiers.new('Fit to rail','BOOLEAN');md.operation='DIFFERENCE';md.solver='EXACT';md.object=tool
 apply(o,md);bpy.data.objects.remove(tool,do_unlink=True)
 for f in o.data.polygons:f.use_smooth=True
 o.data.set_sharp_from_angle(angle=.65)
 o['evidence']='Rev01 diagonal web, flared per PXL 234003185 and 234007032'
 # Each cheek curls around the outer side to the center seam.
 rings=[]
 for z,u in [(-22,-27),(-16,-30),(-5,-32.5),(5,-34),(14,-34),(45,-31),(85,-27),(113,-24),(126 if s<0 else 115,-22)]:
  section=[(u+3,0)]
  for i in range(10):
   a=i*pi/18
   section.append((u+5-7*cos(a),24.25+7*sin(a)))
  section.append((u+7,31.25));section.append((u+7,26.75))
  for i in reversed(range(10)):
   a=i*pi/18
   section.append((u+5-2.5*cos(a),24.25+2.5*sin(a)))
  section[0]=(u-2,0)
  section.append((u+2.5,0))
  rings.append([V((x-576,1371+s*y,188+z)) for x,y in section])
 fold=wrap('formed outer return',rings,m,True)
 # Turned lips along the diagonal, preserving the open rod path.
 lip=[]
 for u,z,w in [(26,-18,2),(36,-9,7),(70,25,10),(154,81,10),(161,86.5,10),(198,127,7),(213,143.5,2)]:
  y=29+11*flare(u)
  lip.append([V((u-576,1371+s*(y+d),188+z+k)) for d,k in [(-1,3),(2,4),(2,1),(1,-1),(-w,-1),(-w,2)]])
 soften(wrap('diagonal edge return',lip,m),.65)
for o in objects:
 bm=bmesh.new();bm.from_mesh(o.data);print(o.name,all(e.is_manifold for e in bm.edges),flush=True);bm.free()
 t=tree(o)
 for b in scene.objects:
  if b.type!='MESH' or b==o or b.hide_render:continue
  vs=[b.matrix_world@V(p) for p in b.bound_box]
  if min(p.x for p in vs)>-.3 or max(p.y for p in vs)<1.30 or min(p.y for p in vs)>1.44:continue
  if t.overlap(tree(b)):print('Contact',b.name,flush=True)
for b in list(group.objects):
 if b.name.startswith('J lateral pivot reinforcement'):objects.append(b)
bpy.ops.object.select_all(action='DESELECT')
for b in objects:b.select_set(True)
bpy.ops.wm.obj_export(filepath=str(O/'J_hanger.obj'),export_selected_objects=True,forward_axis='Y',up_axis='Z')
bpy.ops.object.select_all(action='DESELECT')
at=(-.49,1.371,.254)
view('Straight',(-.49,1.474,.254),at,.48,1400,1080)
view('Inside',(-.49,1.41,-.05),(-.49,1.37,.205),.39,1400,1080)
cam=view('Outside',(-.885,2.12,.045),at,.54,1400,1080)
viewport(at,.36,cam)
scene.render.filepath='//Outside.png'
bpy.ops.wm.save_as_mainfile(filepath=str(O/'J80_Rear_Suspension_03.blend'),compress=True)


