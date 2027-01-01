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
bpy.data.objects.remove(bpy.data.objects['Exhaust hanger | rear bay pierced web'],do_unlink=True)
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
bush=mat('Shock washers',(.38,.39,.4))
root=col('J80 | Stock twin tube shocks 02')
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
for front in (True,False):
 for s,side in [(1,'LH'),(-1,'RH')]:
  ax=('Front ' if front else 'Rear ')+side+' shock'
  group=col(ax,root)
  mn,mx=(353.06,601.98) if front else (360.68,604.52)
  if front:
   b=V((s*492,-1579.2,98));t=V((s*448,-1501,693))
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
   lo=stem('lower',b,a,Z,3.5,6.7)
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
for side,sn in [('LH',1),('RH',-1)]:
 ax=side+' radius arm frame'
 group=col(ax)
 p=V((sn*398.5,-855,105))
 u=X*sn
 for j in [-1,1]:
  ring('washer',p+u*(40.6*j),u,9.25,17,2.2,bush)
 turn('M18 bolt',p,u,[(-42.5,9),(59,9),(60.5,7.5)],bolt,64)
 turn('hex head',p,-u,[(41.7,15.5),(52.7,15.5),(54.2,13.4)],bolt,6)
 turn('locknut',p,u,[(41.7,10.55),(41.7,15.55),(54.8,15.55),(56.7,13.7),(56.7,10.55)],bolt,6,True)
bpy.context.view_layer.update()
trees={o:tree(o) for o in original if o.type=='MESH' and not o.hide_render}
hits=[]
for o in objects:
 tr=tree(o)
 for b in trees:
  if tr.overlap(trees[b]):hits.append([o.name,b.name])
print('CONTACT',hits,flush=True)
(O/'Contact.json').write_text(json.dumps(hits,indent=1))
bpy.ops.object.select_all(action='DESELECT')
for o in objects:o.select_set(True)
bpy.ops.wm.obj_export(filepath=str(O/'Shocks_and_hardware.obj'),export_selected_objects=True,forward_axis='Y',up_axis='Z')
bpy.ops.object.select_all(action='DESELECT')
view('FramePivot',(.946,-.746,.061),(.3985,-.855,.13),.34,1350,940)
view('Inner',(.026,-.655,-.052),(.3985,-.855,.13),.37,1350,940)
view('RearBay',(.13,.31,.036),(.45,.813,.219),.86,1360,950)
view('Eye',(.89,.65,-.145),(.637,1.028,-.033),.228,1240,890)
view('Upper',(.28,.63,.605),(.427,.99,.416),.244,1260,920)
view('Rear',(1.61,.32,.24),(.536,1.01,.19),.89,1360,1100)
cam=view('Front',(1.56,-.88,.36),(.465,-1.55,.395),1.01,1320,1130)
viewport((.465,-1.55,.395),.88,cam)
scene.render.filepath='//Front.png'
bpy.ops.wm.save_as_mainfile(filepath=str(O/'J80_Shocks_02.blend'),compress=True)

