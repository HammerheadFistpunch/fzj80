"""J80 axle study 07. Blender 4.5. Dimensions in mm, exported in metres."""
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
  objects.append(ob);ob['axle']=ax;ob['status']='Reference reconstruction / estimated surfaces'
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
def pressbody():
 global group
 group=col(ax+' 01 | Stamped housing',root)
 end=568 if front else 701
 # Separate height and depth envelopes, eased differential shoulders and pressed flats
 def relief(x):
  # Press the forward shoulder inward locally behind the RH radius arm bushing
  return 8*math.exp(-((x+386)/49)**4) if front else 0
 sections=[];path=[[],[]]
 for i in range(169):
  x=-end+2*end*i/168;dx=abs(x-off);e=abs(x)/end
  a=(dx/(136 if front else 155))**2
  h=53-8*e+((76 if front else 91)*math.exp(-a))
  depth=49-6*e+((39 if front else 47)*math.exp(-a))
  yc=-sg*9*math.exp(-a)
  exp=.61+.34*math.exp(-a)+.22*e**6
  def powf(x):return math.copysign(abs(x)**exp,x)
  sections.append([(x,yc+depth*powf(cos(t*pi/28))+relief(x)*max(0,-cos(t*pi/28))**2,h*powf(sin(t*pi/28))) for t in range(56)])
  for j,k in enumerate([1,-1]):path[j].append(V((x,yc+k*(depth-.4)+(relief(x) if k<0 else 0),0)))
 wrap('Pressed shell • tapered halves',sections,steel,True)
 for j,pts in enumerate(path):
  wrap('Longitudinal seam '+str(j),[[p+V((0,2.4*cos(t*pi/6),2.3*sin(t*pi/6))) for t in range(12)] for p in pts],edge,True)
 # Differential apron merges crown and tubes. Separate cover, ribs and bosses.
 R=121 if front else 140
 c=V((off,0,0));w=Y*sg
 # Housing pressing only. In face coordinates positive u is the plug side.
 gear=(8.75 if front else 9.5)*25.4/2
 crest=gear+13
 land=gear-9
 lip=R*.926
 def ease(t):
  t=min(1,max(0,t))
  return t*t*(3-2*t)
 def face(u,z,r):
  # Eased draw into the cylindrical ring band. The other side is coined flat.
  arc=sqrt(max(0,crest**2-z*z))
  step=ease((u-4)/(.138*R))
  outer=ease((-u-.39*R)/(.33*R))
  delta=arc-land
  depth=arc-.5*(delta+sqrt(delta**2+81))*step-outer*17
  depth=max(depth,76)+max(0,1-abs(depth-76)/24)**2*6
  shoulder=62+(crest-48)*sqrt(max(0,1-(r/lip)**2))
  k=14
  blend=min(depth,shoulder)-k*.25*max(0,1-abs(depth-shoulder)/k)**2
  return blend
 N=224
 dirs=[(cos(i*2*pi/N),sin(i*2*pi/N)) for i in range(N)]
 rings=[[c+X*(sg*r*u)+Z*(r*v)-w*d for u,v in dirs] for d,r in [(-54,R*.92),(-39,R*.99),(-12,R),(23,R),(39,R*.981),(53,R*.951),(60,lip+1),(62,lip)]]
 for i in range(1,121):
  r=lip*cos(i*pi/242)
  rings.append([c+X*(sg*r*u)+Z*(r*v)-w*face(r*u,r*v,r) for u,v in dirs])
 ob=wrap('Banjo bowl',rings,steel,True)
 ob['ring_diameter_mm']=gear*2
 ob['profile']='Estimated exterior pressing, nominal gear diameter'
 turn('Bowl shoulder weld',c,-w,[(56,lip-1),(58,lip+3),(60,lip+4),(63,lip+3),(65,lip+1),(66,lip-2)],edge,144)
 for s in [-1,1]:
  for b in [-1,1]:
   rings=[]
   for dx,width in ([(R-23,42),(R+4,37),(R+25,28),(R+39,21),(R+51,18),(R+65,14),(R+80,10),(R+95,7),(R+107,5),(R+119,3)] if front and s<0 and b<0 else [(R-23,42),(R+4,37),(R+39,21),(R+80,10),(R+119,3)]):
    a=(dx/(136 if front else 155))**2
    depth=49-6*abs(off+s*dx)/end+((39 if front else 47)*math.exp(-a))
    t=c+X*(s*dx)+Y*(b*depth-sg*9*math.exp(-a)+(relief(off+s*dx) if b<0 else 0))
    rings.append([t+Z*z+Y*(b*y) for z,y in [(-width,-25),(-width,-2),(-width*.73,2.4),(0,4),(width*.73,2.4),(width,-2),(width,-25)]])
   wrap('Pressed shoulder web',rings,steel,True)
 fill=c-w*land+V((sg*R*.413,0,3))
 turn('Oil fill boss',fill,-w,[(-6,19),(-1,19),(1,17),(2,15)],steel,64)
 hexhead('Oil fill plug',fill-w*2,-w,12,light)
 drain=c-Z*(R-1);cyl('Drain seat',drain,Z,13,7,cast);hexhead('Drain',drain-Z*3,-Z,10,light)
 vent=V((258,0,49));turn('Axle breather',vent,Z,[(-9,8),(4,8),(5,5),(13,5),(14,9),(18,9),(19,7)],light,24)
 group=col(ax+' 02 | Third member',root)
 # Carrier face, fastener circle, tapered casting and raised cast ribs
 turn('Carrier mounting register',c,w,[(27,R*.95),(36,R+1),(47,R+1),(49,R-1)],steel,80)
 cyl('Carrier gasket',c+w*49,w,R-.5,2,dark,80)
 turn('Differential flange',c,w,[(49,R-1),(51,R+1),(60,R+1),(62,R-2)],cast,80)
 for i,d in enumerate(orbit(w,R-12,10,pi/10)):
  hexhead('Carrier fastener %02d'%i,c+d+w*62,w,8.4)
 rise=(30 if front else 2)
 length=232 if front else 257
 def center(t):return c+w*t+Z*(rise*min(1,max(0,(t-58)/(length-74))))
 prof=[(56,R-17),(68,R-20),(83,R-28),(109,R*.61),(length-69,52),(length-47,44),(length-35,44),(length-29,39)]
 dirs=orbit(w,1,72)
 wrap('Cast pinion snout',[[center(t)+d*r for d in dirs] for t,r in prof],cast,True)
 for j,d in enumerate(orbit(w,1,8,pi/8)):
  u=w.cross(d)
  wrap('Pinion gusset %02d'%j,[[center(t)+d*(r+rr)+u*ww for rr,ww in [(-14,-5),(b,-4),(b+2,0),(b,4),(-14,5)]] for (t,r),b in zip(prof[1:-1],[7,13,14,9,4,0])],cast)
 q=center(length)
 cyl('Pinion seal',q-w*30,w,40,9,dark)
 cyl('Companion neck',q-w*19,w,28,27,light)
 flange=ring('Propeller flange',q-w*6,w,18,54,12,light)
 cut(flange,[(q+d,w,11,46) for d in orbit(w,41,4,pi/4+.009)])
 hexhead('Pinion nut',q-w*9,w,14)
 point('Companion flange face',q,'','Y','Estimated pinion length and height')
 point('Banjo center',c,'','X','Offset estimated from views')


def mounts(s):
 global group
 side='LH' if s==1 else 'RH'
 group=col(ax+' 03 | '+side+' mounts',root)
 # Drawn spring tray with annular seating land, locating boss and saddle returns
 sx=488 if front else 428
 p=V((sx*s,-6 if front else 0,66 if front else 65))
 R=83 if front else 91
 o=turn(side+' lower coil pan',p,Z,[(-18,R-12),(-16,R-5),(-12,R-1),(-8,R),(0,R),(2,R-3),(2,R-7),(0,R-10),(0,54),(2,51),(7,48),(27,44),(31,40),(33,32),(33,8),(27,8),(27,33),(24,37),(3,41),(-5,48),(-6,R-9),(-10,R-10),(-15,R-14)],plateM,72,True)
 point(side+' lower coil land',p,'','Z')
 for j in [-1,1]:
  q=p+X*j*49
  plate(side+' spring saddle',q,Y,Z,[(-55,-9),(55,-9),(51,-38),(37,-53),(19,-60),(-24,-60),(-43,-49),(-55,-32)],5,plateM,[],2)
 for j in (-1,1):
  plate(side+' pan skirt',p+Y*j*51,X,Z,[(-51,-8),(51,-8),(51,-36),(35,-42),(-35,-42),(-51,-36)],5,plateM,[],1.6)
 # fore/aft shock mounting
 if front:
  # Rearward extension of coil saddle, around the lower shock stem
  q=V((s*492,114,4))
  outline=[(-57,-92),(53,-92),(50,-59),(42,-24),(33,7)]+[(32*cos(t*pi/12),6+30*sin(t*pi/12)) for t in range(1,13)]+[(-42,-14)]
  plate(side+' shock stem landing',q,s*X,Y,outline,7,plateM,[(q,Z,20,32)],2)
  ring(side+' stem seat reinforcement',q-Z*4.7,Z,10,26,4,plateM)
  for j in (-1,1):
   # channel side transitions to the spring cradle
   wall=wrap(side+' stem cradle return',[[V((s*(u+j*w),y,h)) for w,h in [(0,lo),(5,lo),(5,hi),(0,hi)]] for u,y,lo,hi in [(488+j*49,24,-31,48),(488+j*49,47,-32,46),(490+j*45,65,-27,32),(492+j*39,89,-17,10),(492+j*32,117,-5,5)]],plateM)
   soften(wall,1.5)
  plate(side+' stem saddle tie',V((s*488,47,18)),X,Z,rect(103,43,6),6,plateM,[],2)
  point(side+' shock stud',q,20,'Z','Estimated stem seat behind coil saddle, Rev 03')
  # Full length formed bracket with two bores on each wall
  x=s*396.875
  z=-40
  zf=-24
  d=sqrt(736.6**2-(base.z+z-105)**2-(398.5-396.875)**2)
  first=-855-d-base.y
  second=first-sqrt(185.7375**2-(zf-z)**2)
  width=50.8
  for j in [-1,1]:
   xx=x+j*(width/2+3)
   # DS bracket views. The long shallow lower flange runs between the radiused ends.
   pp=[(second-33,24),(second-33,zf),(second-31,zf-13),(second-24,zf-24),(second-14,zf-31),(second-6,zf-34),(second+12,-58),(second+17,-55),(second+22,-55),(second+27,-58),(first-25,-64),(first-20,-67),(first+12,-67),(first+22,-59),(first+29,-49),(first+32,-38),(first+33,29),(47,29),(29,10),(-29,10),(-47,24)]
   holes=[(V((xx,a,zz)),X,18.5,25) for a,zz in [(first,z),(second,zf)]]
   holes.append((V((xx,first-9,z+36)),X,29,25))
   plate(side+' radius clevis cheek',V((xx,0,0)),Y,Z,pp,6,plateM,holes,1.9)
  for j,a in enumerate([first,second]):
   point(side+' leading arm '+['aft','forward'][j],(x,a,z if j==0 else zf),18.5,'X','Measured 50.8 clear, 793.75 across, 185.7375 pitch. Height estimated')
  plate(side+' leading arm front crown',V((x,-77,24)),X,Y,rect(62.8,79,5),6,plateM,[],2)
  plate(side+' leading arm rear crown',V((x,88,29)),X,Y,rect(62.8,98,4),6,plateM,[],2)
  # Single bent blank welded to the aft crown, using sway.jpg as the reference.
  q=V((x,107.961,70))
  def halfblank(j):
   rings=[]
   for i in range(13):
    ang=i*pi/24
    rings.append([V((x+j*(13+r*sin(ang)),q.y+y,40-r*cos(ang))) for r,y in [(8,-18),(8,18),(4,18),(4,-18)]])
   for i in range(25):
    ang=i*pi/49
    rings.append([q+V((j*r,y*18*cos(ang),18*sin(ang))) for r,y in [(21,-1),(21,1),(17,1),(17,-1)]])
   return rings
  ear=wrap(side+' welded sway clevis',halfblank(-1)[::-1]+halfblank(1),plateM)
  cut(ear,[(q,X,14,66)])
  soften(ear,.65)
  for j in [-1,1]:
   wrap(side+' clevis fillet weld',[[V((x+u,q.y+j*(18+v),32+h)) for v,h in [(-.4,-.3),(3.3,-.3),(1.25,1.4),(-.4,3.1)]] for u in [-13,13]],edge)
  point(side+' sway clevis',q,14,'X','sway.jpg. Estimated 4 mm folded steel, 34 mm inside, 38 mm rise from crown. Welded base')
  return
 else:
  # Rear lower damper box. Stations run from axle saddle to rounded toe.
  # Outboard offset mirrors, forward rake does not. Two access holes on both walls.
  def pt(h,u,v):
   return V((s*(591+0.34*h+u),-0.34*h+v,-h))
  profile=[(-46,-18),(46,-18),(43,48),(36,125),(30,151),(18,161),(-16,161),(-32,151),(-37,128),(-43,48)]
  for k,label in [(-1,'front'),(1,'rear')]:
   wall=wrap(side+' shock box '+label,[[pt(h,u,k*39+j*3) for u,h in profile] for j in [-1,1]],plateM)
   cut(wall,[(pt(h,0,k*39),Y,diam,36) for h,diam in [(61,32),(101,30)]])
   soften(wall,1.6)
  for k in [-1,1]:
   wrap(side+' shock box folded side',[[pt(h,k*(width-j),v) for j,v in [(0,-40),(5,-40),(5,40),(0,40)]] for h,width in [(-18,46),(48,43),(125,36),(151,31),(161,17)]],plateM)
  plate(side+' shock box toe',pt(158,0,0),X,Y,rect(39,80,5),5)
  # Single shear. Only the front wall carries the projecting shoulder.
  face=pt(136,0,-42)
  cyl(side+' shock pin base',face-Y*3,Y,19,13,cast)
  q=face-Y*32
  turn(side+' shock eye pin',q,-Y,[(-26,12),(-23,12),(-23,9),(23,9),(23,7),(42,7),(44,6)],light,40)
  point(side+' shock eye center on pin',q,'','Y','Photo based single shear on front wall. Estimated 18 mm shoulder, 32 mm eye offset')
  for top in [False,True]:
   # Cheek pitch equals the matching frame bracket pitch after allowing for wall gauge
   x=s*(249.5 if top else 498.5)
   gap=52.5 if top else 70.5
   ht=144 if top else -106
   dy=12 if top else 15
   diam=18.5
   label=side+(' upper arm' if top else ' lower arm')
   for j in [-1,1]:
    xx=x+j*(gap+5)/2
    poly=[(-54,7),(52,7),(47,70),(39,130),(32,159),(22,168),(5,170),(-9,163),(-24,130),(-41,95)] if top else [(-47,6),(48,6),(44,-98),(33,-124),(13,-132),(-6,-126),(-25,-102),(-45,-41)]
    holes=[(V((xx,dy,ht)),X,diam,25)]
    if top:holes.extend([(V((xx,4,79)),X,29,22),(V((xx,7,112)),X,13,22)])
    plate(label+' cheek',V((xx,0,0)),Y,Z,poly,5,plateM,holes,2)
   if top:
    plate(label+' rear return',V((x,44,53)),X,Z,rect(gap+9,88,6),5,plateM,[(V((x,44,66)),Y,19,22)])
   else:
    plate(label+' return',V((x,43,-31)),X,Z,rect(gap+9,53,4),5)
   point(label,(x,dy,ht),diam,'X','Gap %.1f mm based on Rev12 cheek pitch less gauge, position estimated'%gap)
 # Stabilizer brackets with punched tabs
 x=(306 if front else 560)*s
 yy=1
 q=V((x,yy*61,2))
 plate(side+' sway pad',q,X,Z,rect(36,68,6),6,plateM,[(q+Z*i,Y,10,24) for i in (-21,21)])
 for j in [-1,1]:
  plate(side+' sway pad foot',V((x+j*15,yy*43,0)),Y,Z,rect(35,51),4)
 point(side+' stabilizer saddle',q,'','Y')
def lateral():
 global group
 group=col(ax+' 04 | Panhard mount',root)
 s=-1 if front else 1
 q=V((s*(503 if front else 434),s*(140 if front else 147),43 if front else 68))
 gap=51.5 if front else 53.5
 dia=18.5 if front else 16.5
 # Paired ears joined by return webs to housing
 for j in [-1,1]:
  a=q+Y*j*(gap/2+3)
  plate('Track rod cheek',a,X,Z,[(-44,-41),(45,-41),(40,1),(22,24),(5,32),(-13,28),(-37,12)],6,plateM,[(a,Y,dia,28)],2)
 for j in [-1,1]:
  stop=q.z+6 if j==s else q.z-27
  plate('Track rod boxed side',V((q.x+j*34,0,0)),s*Y,Z,[(28,-17),(abs(q.y)+32,q.z-40),(abs(q.y)+32,stop),(abs(q.y)-27,stop),(26,min(34,stop+10))],6)
 plate('Track rod shelf',V((q.x,q.y*.62,q.z-40)),X,Y,rect(76,abs(q.y)*1.24,7),5)
 point('Panhard eye',q,dia,'Y','Estimated. Clear span %.1f mm'%gap)


def hub(s):
 global group
 side='LH' if s==1 else 'RH'
 group=col(ax+' 05 | '+side+' wheel end',root)
 a=s*X
 def lathe(n,pro,m=steel):return turn(side+' '+n,V(),a,pro,m,72)
 def disc(n,x,r,L,m=light):return cyl(side+' '+n,a*x,a,r,L,m,64)
 if front:
  lathe('swivel neck',[(543,47),(551,50),(563,51),(569,48),(587,43),(594,46)],steel)
  lathe('swivel ball',[(576,39),(583,50),(592,59),(601,65),(615,71),(629,73),(649,72),(680,56)],light)
  lathe('felt wiper',[(597,64),(602,71),(610,76),(615,76)],seal)
  lathe('knuckle casting',[(608,78),(614,81),(620,81),(623,77),(642,78),(667,74),(688,65),(694,62),(701,64),(707,61)],cast)
  lathe('swivel retainer',[(606,78),(606,83),(610,83),(611,79)],light)
  for v in orbit(a,75,8,pi/8):hexhead(side+' wiper screw',a*606+v,-a,5)
  king=(Z-a*tan(radians(13))+Y*tan(radians(3))).normalized()
  k=a*641
  point(side+' swivel axis',k,'',str(tuple(round(x,6) for x in king)),'3 deg caster and 13 deg inclination nominal, origin inferred')
  for j in [-1,1]:
   t=k+j*king*74
   cyl(side+' trunnion',t,king,33,26,cast)
   plate(side+' kingpin cap',k+j*king*89,*basis(king)[:2],rect(59,66,12),9,steel)
   for v in orbit(king,27,4,pi/4):hexhead(side+' trunnion bolt',k+j*king*93.15+v,j*king,6)
  q=V((s*602,159,-83))
  plate(side+' steering arm',V((s*641,0,-83)),a,Y,[(-58,158),(-55,126),(-20,57),(-12,-19),(21,-35),(40,-14),(30,35),(0,112),(-14,162),(-30,181),(-51,177)],20,cast,[(q,Z,17,55)],4)
  point(side+' tie rod',q,17,'Z')
  if s<0:
   q=V((s*616,-152,-76))
   plate('RH relay arm',V((s*641,0,-76)),a,Y,[(-41,-162),(-31,-174),(-11,-171),(12,-126),(36,-33),(27,4),(-8,4),(-28,-106)],19,cast,[(q,Z,18,55)],4)
   point('RH relay',q,18,'Z')
 else:
  lathe('spindle base',[(659,43),(678,47),(690,47),(696,62),(709,62)],steel)
  for v in orbit(a,55,8):hexhead(side+' backing bolt',a*695+v,-a,6)
 # Hat, vented rotor, stub and six lug drive face
 lathe('hub barrel',[(698,52),(719,52),(727,62),(750,62),(766,59),(785,59),(795,71)],steel)
 radius=155 if front else 158
 xx=744 if front else 747
 disc('splash shield',709,radius+2,2.6,dark)
 disc('rotor bell',xx,99,27,cast)
 for j in [-1,1]:
  ring(side+' rotor cheek',a*(xx+j*9.5),a,97,radius,8,light,92)
 for i in range(36):
  ang=i*pi/18
  r=Y*cos(ang)+Z*sin(ang);v=a.cross(r)
  plate(side+' vent vane',a*xx+r*124,r,v,rect(52,5,1),12,cast,[],0)
 lathe('hub pedestal',[(xx+10,91),(xx+15,91),(xx+20,85),(782,78),(794,78)],steel)
 wms=806.45
 hub=lathe('WMS',[(790,80),(791,88),(wms-2,88),(wms,86)],light)
 hub['WMS_mm']=s*wms
 lathe('pilot',[(805,53),(816,53),(818,51),(826,46),(830,46)],light)
 for i,d in enumerate(orbit(a,69.85,6,pi/6)):
  turn(side+' stud %i'%i,d,a,[(804,6),(835,6),(838,4.5)],bolt,20)
 lathe('drive flange' if front else 'full float flange',[(821,44),(826,50),(836,50),(840,46),(842,35)],cast)
 for d in orbit(a,39,6):hexhead(side+' cone washer nut',a*841+d,a,6.5)
 if front:lathe('dust cap',[(837,29),(847,29),(855,26),(860,17),(861,8)],dark)
 else:disc('shaft end',843,26,5,steel)
 point(side+' WMS',a*wms,'','X','Owner 63.5 in across, straight ahead reference')
 # Opposed piston caliper bridge with relief between pads
 dirn=V((0,1 if front else -1,.29)).normalized()
 v=a.cross(dirn)
 for j in [-1,1]:
  c=a*(xx+j*26)+dirn*135
  plate(side+' caliper half',c,dirn,v,rect(58,126,14),24,cast,[],4)
  for i in [-1,1]:
   cyl(side+' piston boss',c+v*28*i+j*a*11,a,22,16,cast)
   hexhead(side+' caliper bridge bolt',c+v*i*50+j*a*12,j*a,6)
 for j in [-1,1]:
  plate(side+' caliper bridge',a*xx+dirn*(radius+6)+v*j*28,dirn,v,rect(12,35),64,cast,[],2)
for front in [True,False]:
 ax='F' if front else 'R'
 root=col('J80   /   '+('Front axle' if front else 'Rear axle'));roots.append(root)
 base=V((0,-1693.2 if front else 1156.8,94))
 off=-198 if front else -108
 sg=1 if front else -1
 pressbody()
 for s in [-1,1]:
  mounts(s);hub(s)
 lateral()
bpy.context.view_layer.update()
with (O/'Pickups_mm.csv').open('w',newline='') as f:
 writer=csv.writer(f);writer.writerow(['Axle','Feature','X left','Y rear','Z up','Nominal bore mm','Axis','Basis']);writer.writerows(data)
print('BUILT',len(objects),len(frame),flush=True)
exec((P/'check.py').read_text())
exec((P/'save.py').read_text())

