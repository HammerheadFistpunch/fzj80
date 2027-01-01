"""J80 radius arms 02. Blender 4.5. Dimensions in mm, exported in metres."""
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
  objects.append(ob);ob['arm']=ax;ob['status']='Reference reconstruction / estimated surfaces'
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
rows=[]
def forging():
 # Paired upper/lower silhouette stations, mm. Follow the curved nose around to the lower rail.
 path=[(-1754,67,-1794,65),(-1754,48,-1792,39),(-1749,35,-1781,16),(-1736,26,-1762,1),(-1715,24,-1739,-6),(-1688,24,-1705,-11),(-1661,25,-1661,-17),(-1642,29,-1632,-21),(-1625,40,-1612,-24),(-1614,52,-1598,-26),(-1590,60,-1590,-27),(-1561,53,-1562,-30),(-1548,44,-1546,-31),(-1527,40,-1520,-30),(-1502,41,-1493,-25),(-1456,54,-1456,-13),(-1380,82,-1380,19),(-1300,105,-1300,49),(-1210,121,-1210,73),(-1130,126,-1130,85),(-1020,123,-1020,90),(-925,120,-925,92),(-896,120,-896,92),(-868,124,-868,88),(-854,125,-854,85)]
 path=[V(p) for p in path]
 sections=[]
 for i in range(len(path)-1):
  a,b,c,d=path[max(0,i-1)],path[i],path[i+1],path[min(i+2,len(path)-1)]
  for j in range(6):
   t=j/6
   y1,z1,y2,z2=b+(c-a)*(.5*t)+(2*a-5*b+4*c-d)*(.5*t*t)+(3*b-a-3*c+d)*(.5*t**3)
   y=(y1+y2)/2; f=max(0,min(1,(y+1591.239)/736.239))
   w=18.5-3.5*f
   h=.5*math.hypot(y1-y2,z1-z2)
   # Soft return into wide central web
   web=7.8-1.8*f
   pts=[(0,h),(w-3,h),(w-1,h-.7),(w,h-2.6),(w-.2,h-5),(w-1.6,h-7),(web+4,h-8),(web+1.7,h-9.5),(web+.4,h-11.5),(web,h-13),(web,0)]
   pts+=[(x,-r) for x,r in pts[-2::-1]]
   pts+=[(-x,r) for x,r in pts[-2:0:-1]]
   sections.append([V((sg*(396.875+1.625*f)+x,y+(y1-y2)*r/(2*h),(z1+z2)/2+(z1-z2)*r/(2*h))) for x,r in pts])
 return wrap('arm blank',sections,metal,True)
def fuse(a,b):
 md=a.modifiers.new('Forge','BOOLEAN');md.operation='UNION';md.solver='EXACT';md.object=b
 apply(a,md);objects.remove(b);bpy.data.objects.remove(b,do_unlink=True)
def eye(p,r,L):
 return cyl('eye',p,X,r,L,metal,96)
for sg,ax in [(1,'LH'),(-1,'RH')]:
 group=col('J80 | '+ax+' radius arm');roots.append(group)
 aft=-855-sqrt(736.6**2-51**2-1.625**2)
 pts=[V((sg*396.875,aft-sqrt(185.7375**2-16**2),70)),V((sg*396.875,aft,54)),V((sg*398.5,-855,105))]
 body=forging()
 for p in pts[:2]:fuse(body,eye(p,30,42))
 fuse(body,eye(pts[2],32.5,52))
 die=cyl('web drill',V((sg*397.3,-1398,39)),X,7.5,90,metal,64)
 md=body.modifiers.new('Web hole','BOOLEAN');md.operation='DIFFERENCE';md.solver='EXACT';md.object=die
 apply(body,md);objects.remove(die);bpy.data.objects.remove(die,do_unlink=True)
 body.name=ax+' | forged leading arm'
 for j,p in enumerate(pts):
  r=23 if j<2 else 26
  die=cyl('die',p,X,r,100,metal,96)
  md=body.modifiers.new('Bushing bore','BOOLEAN');md.operation='DIFFERENCE';md.solver='EXACT';md.object=die
  apply(body,md);objects.remove(die);bpy.data.objects.remove(die,do_unlink=True)
  name=['forward','aft','frame'][j]
  L=[50.8,50.8,61.9125][j];h=L/2
  rows.append([ax+" "+name,*[round(x,4) for x in p],L])
  ring(name+' shell',p,X,r-1.6,r,h*2-6,bush,96)
  turn(name+' rubber',p,X,[(-h+2,13),(-h+1.7,15),(-h+2,17),(-h+3.2,r-2),(-h+4,r-1.6),(h-4,r-1.6),(h-3.2,r-2),(h-2,17),(h-1.7,15),(h-2,13)],rub,96,True)
  ring(name+' crush tube',p,X,9.25,13,L,light,96)
  if j==2:
   for k in [-1,1]:ring(name+' packing washer',p+X*k*(h+1.271875),X,9.25,13.5,2.54375,bush)
 soften(body,1.25)
 print('forged',ax,len(body.data.vertices),flush=True)
bpy.context.view_layer.update()
with (O/'Pivots_mm.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['Eye','X left','Y rear','Z up','Width']);w.writerows(rows)
exec((P/'finish.py').read_text())
