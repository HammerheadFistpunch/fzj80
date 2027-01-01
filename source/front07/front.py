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
def collar(n,p,a,R,L,m=steel,N=48):
 return turn(n,p,a,[(-L/2,R-1),(-L/2+1,R),(L/2-1,R),(L/2,R-1)],m,N)
def linkeye(n,p,L):
 ring(n+' pressing',p,Y,21,26,39,metal)
 ring(n+' elastomer',p,Y,12,21,43,rub)
 ring(n+' sleeve',p,Y,9.25,12,L,light)
 point(n,p,18.5,'Y','Sleeve midpoint between existing cheeks')
def thread(p,v,length,r):
 for i in range(int(length/2)):cyl('adjuster thread',p+v*(2*i),v,r+.55,1,bush,32)
def joint(n,p,sign,seat,diam=16):
 v=Z*sign
 ball=p+v*seat
 turn(n+' socket',ball,v,[(-11,16),(-7,20),(7,20),(12,18),(14,15),(15,12)],metal)
 collar(n+' dust cover',ball+v*15,v,14,3,steel)
 turn(n+' boot',p,v,[(10,11),(13,15),(16,14),(20,18),(23,18),(24,16),(27,16),(29,14)],rub)
 cyl(n+' stud',p+v*3,v,diam/2,62,bush)
 hexhead(n+' castle nut',p-v*10,-v,13,bush)
 rod(n+' split pin',p-v*25-X*11,p-v*25+X*11,1.15,light)
 point(n+' ball center',ball,'','XYZ','Spherical steering pivot, estimated offset')
 return ball
def clamp(p,d):
 collar('split sleeve',p,d,18,23,steel)
 plate('pinch lug',p-Z*17,d,Z,rect(21,16),14,steel)
 v=d.cross(Z).normalized();cyl('clamp screw',p-Z*21,v,4.5,25,bolt)
 hexhead('clamp head',p-Z*21+v*7,v,7)
# Front axle-side clevis and formed panhard, RH passenger.
for ob in original[:]:
 if ob.name.startswith('F Track rod'):
  original.remove(ob);bpy.data.objects.remove(ob,do_unlink=True)
pa=V((-503,-1823.2,162));pb=V((316,-1859,193))
start('09 Panhard bracket')
for j in [-1,1]:
 a=pa+Y*j*22.5
 plate('pivot cheek',a,X,Z,[(-39,-38),(32,-38),(29,-15),(21,9),(12,18),(2,21),(-16,21),(-34,19),(-39,13)],6,plateM,[(a,Y,18.5,26)],2.3)
for j in [-1,1]:
 a=pa+X*(-36 if j<0 else 29)
 profile=[(-24,-37),(87,-74),(96,-63),(70,-63),(58,-51),(26,-30),(22,10 if j<0 else -33),(-22,10 if j<0 else -33)]
 if j>0:profile=[(-24,-37),(87,-74),(98,-57),(95,-52),(60,-50),(31,-30),(-22,-32)]
 plate('folded return',a,Y,Z,profile,6,plateM)
u=(Y*112-Z*37).normalized()
plate('drilled apron',pa-X*3.5-Y*22-Z*37+u*60,X,u,rect(68,120,6),5.5,plateM,[(pa-X*21-Y*22-Z*37+u*t,X.cross(u),11,24) for t in (30,74)],1.5)
plate('eye floor',pa-X*3.5-Z*33,X,Y,rect(68,47,3),6,plateM)
start('01 Panhard')
ring('RH axle pressing',pa,Y,21,26,32,metal)
ring('RH axle elastomer',pa,Y,12,21,36,rub)
ring('RH axle sleeve',pa,Y,9.25,12,39,light)
point('RH axle',pa,18.5,'Y','Photo estimate, raised 25 mm and moved 10 mm toward axle')
linkeye('LH chassis',pb,47)
for p,h in [(pa,25.5),(pb,32.65)]:
 rod('pivot bolt',p-Y*(h+3),p+Y*(h+(11 if p==pa else 17)),8.8,bolt)
 hexhead('pivot head',p-Y*h,-Y,14)
 hexhead('pivot locknut',p+Y*h,Y,12 if p==pa else 14)
mid=V((-133,-1836,165));d=(pb-mid).normalized()
bend('formed lateral rod',[pa+X*20,(-449,-1823,166),(-402,-1806,177),(-343,-1799,159),(-306,-1806,157),(-238,-1844,167),(-199,-1846,168),mid,mid+d*197],15)
rod('adjustment barrel',mid+d*193,pb-d*20,15)
turn('socket',mid+d*220,d,[(-29,16),(-21,21),(92,21),(105,15)],metal)
thread(mid+d*138,d,54,15)
for i in [152,171]:collar('jam nut',mid+d*i,d,24,17,zinc,6)
# clearance window only in assembly copy
ret=next(o for o in original if o.name.startswith('B_LHD | Front lateral bracket formed inboard'))
die=turn('clearance',pb,d,[(-113,26),(-5,26)],dark,60,False,True)
md=ret.modifiers.new('Panhard exit','BOOLEAN');md.operation='DIFFERENCE';md.solver='EXACT';md.object=die
apply(ret,md);bpy.data.objects.remove(die,do_unlink=True)
for name in ('F RH steering arm','F LH steering arm','F RH relay arm'):
 old=bpy.data.objects[name];original.remove(old);bpy.data.objects.remove(old,do_unlink=True)
def forge(n,s,stations):
 # Rounded rectangular forged sections, easing between changes in rake
 pts=[V((s*x,-1693.2+y,z)) for x,y,z,w,h in stations]
 rings=[]
 for i in range(len(pts)-1):
  a,b,c,d=[pts[min(max(k,0),len(pts)-1)] for k in (i-1,i,i+1,i+2)]
  for k in range(6+(i==len(pts)-2)):
   t=k/6;f=c-a;g=2*a-5*b+4*c-d;l=-a+3*b-3*c+d
   center=b+.5*(f*t+g*t*t+l*t**3)
   axis=(f+2*g*t+3*l*t*t).normalized()
   # The mounting face is normal to the inclined bearing axis.
   # Ease the section back to a horizontal joint land at the tip.
   f=max(0,min(1,(abs(center.y+1693.2)-44)/108))
   normal=king.lerp(Z,f*f*(3-2*f)).normalized()
   u=axis.cross(normal).normalized()
   if u.x<0:u=-u
   v=normal if abs(center.y+1693.2)<45 else u.cross(axis).normalized()
   if v.z<0:v=-v
   w,h=[stations[i][j]*(1-t)+stations[i+1][j]*t for j in (3,4)]
   def soft(x):return math.copysign(abs(x)**.32,x)
   rings.append([center+u*w*soft(cos(j*pi/12))+v*h*soft(sin(j*pi/12)) for j in range(24)])
 return wrap(n,rings,forged,True)
forged=mat('Black oxide forging',(.059,.069,.079))
for s,side in [(-1,'RH'),(1,'LH')]:
 start('08 '+side+' knuckle')
 king=(Z-X*s*tan(radians(13))+Y*tan(radians(3))).normalized()
 k=V((s*641,-1693.2,94))
 pad=k-king*98.5
 # Replace simplified caps and trunnion plugs in this assembly only.
 for ob in original[:]:
  if ob.name.startswith(('F '+side+' trunnion','F '+side+' kingpin cap')):
   original.remove(ob);bpy.data.objects.remove(ob,do_unlink=True)
 for name in ('swivel ball','knuckle casting'):
  cut(bpy.data.objects['F '+side+' '+name],[(k+king*sign*77,king,43,48) for sign in [-1,1]])
 # The simplified inherited wiper discs need a relief at the upper journal.
 for nm in ['felt wiper','swivel retainer']:
  cut(bpy.data.objects['F '+side+' '+nm],[(k+king*81,king,66.3,61)])
 for ob in original:
  if ob.name.startswith('F '+side+' wiper screw'):
   center=sum((ob.matrix_world@v.co for v in ob.data.vertices),V())/len(ob.data.vertices)*1000
   dy=center.y-k.y
   if center.z>150 and abs(dy)<39:
    ob.location+=(Y*(math.copysign(43,dy)-dy)+Z*(k.z+math.sqrt(75**2-43**2)-center.z))*.001
 for sign,label in [(-1,'lower'),(1,'upper')]:
  n=label+' ';axis=king*sign
  pos=k+axis*65
  point(n+'bearing center',pos,20,'kingpin','13 deg projected SAI, 3 deg projected caster')
  ring(n+'bearing housing',k+axis*74,axis,21.5,33,26,cast)
  turn(n+'outer race',pos,axis,[(-10,18.1),(-10,21.5),(10,21.5),(10,20.1)],light,64,True)
  turn(n+'inner race',pos,axis,[(-10,10),(-10,12.1),(10,14.1),(10,10)],steel,64,True)
  for v in orbit(axis,1,14):
   rod(n+'roller',pos-axis*8.5+v*15.25,pos+axis*8.5+v*16.95,2.87,light,16)
  turn(n+'journal',pos,axis,[(-11,9),(-10,10),(10,10),(10.4,14.5),(22.8,14.5)],steel)
  offsets=orbit(axis,27,4,pi/4)
  ring(n+'shim',k+axis*87.4,axis,15,31,.8,bush)
  h=10 if sign>0 else 21.4
  c=k+axis*(87.8+h/2)
  plate('bearing cap' if sign>0 else 'lower steering flange',c,*basis(king)[:2],rect(68,74,11),h,steel if sign>0 else forged,[(c+d,axis,8.4,46) for d in offsets],1.2)
  for d in offsets:
   top=k+axis*(87.8+h)+d
   if sign>0:hexhead(n+'cap bolt',top,axis,6.5)
   else:
    rod(n+'stud',top-axis*22,top+axis*14,3.9,steel)
    turn(n+'cone washer',top,axis,[(0,4),(0,6),(3,8),(4,8),(4,4)],light,32,True)
    turn(n+'nut',top,axis,[(4,4),(4,7),(5,7.6),(10,7.6),(11,7),(11,4)],bolt,6,True)
 forge('swept steering arm',s,[(663,19,-3,13,7),(663,32,-3,26,9),(660,49,0,28,10),(651,70,12,28,11),(628,114,40,22,10),(611,148,64,16,9),(607,158,70,16,9),(606,165,71,16,8)])
 seat=V((s*602,-1514.2,71))
 ring('rear seat',seat,Z,8.5,22,19,forged)
 ring('rear machined land',seat+Z*9.5,Z,8.5,21,1,light)
 point(side+' tie rod seat',seat,17,'Z')
 if s<0:
  forge('relay horn',s,[(663,-25,-1,13,7),(663,-42,0,27,9),(657,-57,2,29,11),(643,-82,23,26,11),(632,-113,52,21,10),(625,-149,84,16,9),(620,-162,92,16,8),(619,-168,93,15,8)])
  relay=V((-616,-1876.2,93))
  ring('front seat',relay,Z,9,22,19,forged)
  ring('front machined land',relay+Z*9.5,Z,9,21,1,light)
  point('RH drag seat',relay,18,'Z')
start('02 Tie rod')
a,b=[joint(n,V((s*602,-1514.2,71)),1,40) for n,s in [('RH',-1),('LH',1)]]
drop=Z*36
rod('cross tube',a+X*106-drop,b-X*106-drop,15)
for p,v in [(a,X),(b,-X)]:
 bend('forged end',[p,p+v*25,p+v*72-drop,p+v*117-drop],12.7);thread(p+v*90-drop,v,16,13);clamp(p+v*133-drop,v)
start('03 Steering gear')
# Original packaging model fitted to the rail, native references supplied separately
gear=V((440,-1890,315))
plate('mounting foot',V((397,-1840,390)),Y,Z,[(-78,-51),(36,-37),(53,0),(53,45),(-72,39)],14,cast)
for y,z in [(-1899.37,402.94),(-1891.27,354.29),(-1795.39,381.72),(-1778.35,418.27)]:
 p=V((390.15,y,z))
 if y>-1780:
  for name in ['LH coil box full depth saddle','LH coil box side wall -1']:
   cut(bpy.data.objects[name],[(p+X*18,X,25,36)])
 cyl('mount sleeve',p+X*11,X,12,22,steel);hexhead('gear bolt',p+X*22,X,10)
 point('rail bolt',p,'','X','Frame Rev12 rail aperture')
turn('sector housing',gear,Z,[(0,19),(7,29),(14,33),(33,34),(36,41),(108,41),(111,45),(121,45),(125,38)],cast)
for v in orbit(Z,35,4,pi/4):hexhead('cover bolt',gear+v+Z*124,Z,6)
hexhead('sector adjuster',gear+Z*125,Z,11)
u=V((0,.96,.28)).normalized();q=gear+Z*70
turn('worm housing',q,u,[(-43,31),(-37,35),(11,35),(18,38),(90,38),(96,41),(105,41),(108,28),(125,25),(131,20)],cast)
collar('input seal',q+u*132,u,20,8,rub)
rod('input shaft',q+u*131,q+u*156,13,light)
for j in [54,78]:collar('hydraulic port',q+u*j+Z*40,Z,12,21,bush,6)
rod('sector shaft',gear-Z*41,gear+Z*8,15,steel)
start('04 Pitman')
tip=V((410.43,-2024.26,262.8))
ring('sector boss',gear-Z*18,Z,15.1,26,30,metal)
hexhead('sector nut',gear-Z*33,-Z,20)
bend('cranked pitman',[gear-Z*17-Y*20,(429,-1937,297),(422,-1978,266),tip+Y*19],14,metal)
ring('outer boss',tip,Z,8.8,22,19,metal)
point('sector',gear,'','Z','Provisional sector position')
start('05 Drag link')
a=joint('RH relay',relay,1,40,17)
b=joint('pitman',tip,-1,40,17)
d=(b-a).normalized()
rod('relay tube',a+d*58,b-d*88,15.5)
for p,v,l in [(a,d,58),(b,-d,88)]:
 rod('end forging',p,p+v*(l+10),13);thread(p+v*(l-16),v,16,13);clamp(p+v*(l+21),v)
boss=b-d*59
collar('damper takeoff',boss,Y,19,44,metal)
start('06 Steering damper')
p=boss-Y*40
q=V((-196,-2043,239))
d=(p-q).normalized()
plate('radiator support foot',V((-196,-2079,300)),X,Z,rect(104,62,8),9,steel)
for j in [-1,1]:
 plate('bracket cheek',q+X*j*20,Y,Z,[(-36,76),(-19,76),(11,26),(10,-11),(-19,-16),(-36,30)],6,steel)
 hexhead('support bolt',V((-196+38*j,-2074,300)),Y,9)
plate('stud seat',q-Y*18,X,Z,rect(52,51),8,steel)
for n,o in [('fixed',q),('moving',p)]:
 ring(n+' eye',o,Y,13,19,26,steel);cyl(n+' cushion',o,Y,13,30,rub)
 cyl(n+' through pin',o,Y,7,56,bolt);hexhead(n+' nut',o-Y*17,-Y,10)
 point(n+' damper',o,'','Y','Bracket and stem inferred from installed front view')
rod('anchor',q,q+d*50,11)
turn('damper cylinder',q,d,[(30,16),(34,24),(39,25),(308,25),(315,23),(321,19)],bronze)
collar('gland',q+d*320,d,20,11,dark)
rod('polished piston',q+d*318,p,10,light)
collar('shaft shoulder',p-d*27,d,13,18)
for s,side,H,turns,wire in [(1,'LH',495.3,8.25,14.478),(-1,'RH',482.6,7.5,14.2494)]:
 start('07 Coil '+side)
 lo=V((s*488,-1699.2,160));hi=V((s*488,-1665,532.51))
 path=[];r=wire*.5
 for i in range(501):
  t=i/500;angle=2*pi*t*turns+pi/2
  h=t*turns;frac=(min(h,.75)*wire*1.08+max(0,min(h-.75,turns-1.5))*((hi.z-lo.z-wire)-1.5*wire*1.08)/(turns-1.5)+max(0,h-turns+.75)*wire*1.08)/(hi.z-lo.z-wire)
  R=57.15+r
  path.append(lo.lerp(hi,frac)+V((s*R*cos(angle),R*sin(angle),r-wire*frac-.1104*R*sin(angle)*frac)))
 o=sweep('stock coil',path,r,blue,20)
 # Shape key represents the unladen part vertically above its lower seat.
 o.shape_key_add(name='Installed')
 key=o.shape_key_add(name='Free length')
 for i in range(501):
  h=i/500*turns;theta=2*pi*h+pi/2
  z=r+min(h,.75)*wire*1.08+max(0,min(h-.75,turns-1.5))*(H-wire-1.5*wire*1.08)/(turns-1.5)+max(0,h-turns+.75)*wire*1.08
  delta=(lo+V((s*R*cos(theta),R*sin(theta),z))-path[i])*.001
  for j in range(i*20,i*20+20):key.data[j].co+=delta
 key.value=0
 for k,v in dict(free_mm=H,turns=turns,wire_mm=wire,ID_mm=114.3,rate_N_m=28370.55,installed_seat_mm=(hi-lo).length).items():o[k]=v
 point('bottom '+side,lo,'','Z','Rev05 coil seat');point('upper '+side,hi,'','Z','Rev12 tilted upper seat')
# Offsets relative to the carrier register, X positive toward the driver.
drives=[]
exec((P/'cases.py').read_text())
for tag,c,side,rise,L,old,sg in [('F',V((-198,-1693.2,94)),34,50,232,30,1),('R',V((-108,1156.8,94)),-34,-50,257,2,-1)]:
 ax=tag+' third member'
 offset=X*side+Z*rise
 for ob in original[:]:
  if ob.name.startswith((tag+' Cast pinion snout',tag+' Pinion gusset')):
   original.remove(ob);bpy.data.objects.remove(ob,do_unlink=True)
  elif ob.name.startswith(tuple(tag+' '+q for q in ['Pinion seal','Companion neck','Propeller flange','Pinion nut'])):
   drives.append(ob);ob.location+=(offset-Z*old)*.001
 build_case(tag,c,offset,L,sg)
 point('Carrier center',c,'','X','Unchanged axle centerline')
 point('Companion flange face',c+Y*(sg*L)+offset,'','Y','Photo-based estimate relative to carrier')
print("drives",len(drives),flush=True)
bpy.context.view_layer.update()
exec((P/'finish.py').read_text())
