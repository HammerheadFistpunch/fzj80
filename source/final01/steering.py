"""Complete 07 steering stage. Run from final.py after suspension installation.
All design points in mm. Rig transforms are relative to installed neutral.
"""
from mathutils import Quaternion
base=V()
db=P.parents[1]
design={(a,b):V(tuple(map(float,v[:3]))) for a,b,*v in list(csv.reader((db/'data/current_design_points_mm.csv').open(encoding='utf-8-sig')))[1:]}
poses=[r for r in csv.DictReader((db/'validation/kinematics.csv').open()) if r['axle']=='Front' and float(r['heave'])==float(r['roll'])==0]
assert len(poses)==141 and float(poses[70]['sector'])==0
root=col('J80 | Steering 07')
rig=col('Steering | solved poses',root)
drivers={}
for key in ('LH','RH','Tie','Relay','Pitman','Cylinder','Piston'):
 o=bpy.data.objects.new('Motion | '+key,None)
 rig.objects.link(o);o.empty_display_size=.01;o.rotation_mode='QUATERNION'
 drivers[key]=o
def bind(o,key):
 w=o.matrix_world.copy()
 o.parent=drivers[key];o.matrix_parent_inverse=Matrix.Identity(4);o.matrix_world=w
 o['steering_group']=key
def assign(i,key):
 for ob in objects[i:]:bind(ob,key)
def setgroup(name):
 global group,ax
 ax=name
 group=col(name+' | 07',root)
def remove(o):
 bpy.data.objects.remove(o,do_unlink=True)
def wheelrot(s):
 return Matrix.Rotation(radians(-s*.1),3,'Z')@Matrix.Rotation(radians(s),3,'Y')
forge=mat('Arms | phosphated forging',(.080,.100,.112))
iron=mat('Knuckles | cast steel',(.245,.226,.192))
tubeM=mat('Steering | satin charcoal',(.103,.14,.157))
centers={};axes={};eyes={}
for o in list(scene.objects):
 n=o.name
 if o.type!='MESH':continue
 if n.startswith(('02 Tie rod ','04 Pitman ','05 Drag link ')):remove(o)
 elif n.startswith('06 Steering damper ') and any(t in n for t in ('moving','anchor','damper cylinder','gland','polished piston','shaft shoulder')):remove(o)
 elif n=='03 Steering gear sector shaft':bind(o,'Pitman')

def forged_arm(name,stations,k):
 # Cubic centerline, eased shoulders, change from trunnion pad normal to local eye normal.
 rings=[]
 for i in range(len(stations)-1):
  a,b,c,d=[V(stations[min(max(j,0),len(stations)-1)][:3]) for j in (i-1,i,i+1,i+2)]
  f=c-a;g=2*a-5*b+4*c-d;h=3*(b-c)+d-a
  for j in range(8+int(i==len(stations)-2)):
   t=j/8;mid=b+.5*t*(f+t*(g+t*h));tangent=(f+2*t*g+3*t*t*h).normalized()
   r=min(1,(i+t)/(len(stations)-2))
   up=k.lerp(Z,r*r*(3-2*r)).normalized()
   u=tangent.cross(up).normalized();v=u.cross(tangent).normalized()
   width,thick=[stations[i][m]*(1-t)+stations[i+1][m]*t for m in (3,4)]
   def soft(x):return math.copysign(abs(x)**.43,x)
   rings.append([mid+u*width*soft(cos(j*pi/16))+v*thick*soft(sin(j*pi/16)) for j in range(32)])
 return wrap(name,rings,forge,True)
def land(name,p):
 turn(name+' seat',p,Z,[(-10,7.1),(-10,19),(-8,21),(7,21),(9,19),(9,8.2)],forge,64,True)
 ring(name+' machined land',p+9.5*Z,Z,8.25,18.8,1,light)
for s,side in [(1,'LH'),(-1,'RH')]:
 label='08 '+side+' knuckle'
 lo,hi=[design[label,end+' bearing center'] for end in ('lower','upper')]
 q=centers[side]=(lo+hi)/2
 k=axes[side]=(hi-lo).normalized()
 eyes[side]=design['02 Tie rod',side+' ball center']
 w=design['front',side+' WMS']
 wheel=wheelrot(s);a=wheel@(X*s);up=wheel@Z;back=wheel@Y
 prefix='F '+side+' '
 for o in list(scene.objects):
  n=o.name
  if o.type!='MESH':continue
  if n.startswith(prefix):
   part=n[len(prefix):]
   if part.startswith(('swivel','knuckle casting','felt wiper','wiper screw')):remove(o)
   elif o.users_collection[0].name.startswith('F 05') or part.startswith(('caliper','piston boss','rotor','vent vane','splash shield','WMS','hub ','pilot','drive flange','stud ','cone washer','dust cap')):
    o.matrix_world=around(w*.001,wheel.to_4x4())@o.matrix_world
    bind(o,side)
  elif n.startswith(label+' '):
   if any(v in n for v in ('rear ','front ','swept steering arm','relay horn','bearing housing')):remove(o)
   else:
    # Checkpoint already uses the nominal 3 / 13 degree axis. Translate cap and complete bearing set together.
    o.matrix_world=Matrix.Translation((q-V((641*s,-1693.2,94)))*.001)@o.matrix_world
    if 'lower steering flange' in n:
     # Relieve only the forged outer shoulder beyond the stud pattern.
     def relieve(p):
      return p-X*s*max(0,s*p.x-.703)*.82
     worldmap(o,relieve)
    if 'outer race' not in n:bind(o,side)
 setgroup(prefix.strip())
 # Fixed hollow swivel, machined on the inclined axis. CV center remains coincident with both race axes.
 turn('swivel neck',q,s*X,[(-112,28),(-112,46),(-102,49),(-96,48),(-89,39),(-81,33),(-66,32),(-59,35),(-54,41),(-54,28)],steel,72,True)
 prof=[(-65,28),(-65,sqrt(74**2-65**2))]+[(t,sqrt(74**2-t*t)) for t in range(-64,45,2)]+[(44,51),(13,51),(0,52),(-34,51),(-51,31),(-53,28)]
 ball=turn('swivel ball',q,s*X,prof,light,96,True)
 cut(ball,[(q,k,43,180)])
 ball['swivel_center_mm']=list(q);ball['radius_mm']=74.
 # Infer the seal datum from the fixed races. Its plane contains the direction
 # of the trunnions. The spindle stays on the separate camber/toe datum.
 begin=len(objects)
 seal_axis=(s*X-k.dot(s*X)*k).normalized()
 seat=24.5
 # Loft the casting between the two faces. Keep the inside concentric with
 # the ball, including the transition from the canted rim to the spindle.
 arc=seal_axis.rotation_difference(a)
 def section(t,r):
  blend=max(0,min(1,(t+14)/55))
  rot=Quaternion().slerp(arc,blend)
  u,v=rot@k.cross(seal_axis),rot@k
  center=q+t*(rot@seal_axis)
  return [center+r*(cos(i*pi/48)*u+sin(i*pi/48)*v) for i in range(96)]
 profile=[(-seat,72),(-seat,84),(-22,85),(-17,85),(-14,83),
          (-9,84),(0,85),(10,84.5),(21,83),(32,79),(42,73),(47,71),(47,58)]
 profile+=[(t,sqrt(75.5**2-t*t)) for t in range(46,-24,-2)]
 shell=wrap('knuckle casting',[section(t,r) for t,r in profile],iron,True,True)
 shell['seal_basis']='Inferred plane parallel to trunnion axis, separate from spindle'
 cut(shell,[(q,k,45,208)])
 for j,end in [(1,'upper'),(-1,'lower')]:
  axis=j*k
  pad=q+axis*81
  holes=[(pad,axis,42.9,40)]+[(pad+r,axis,8.4,42) for r in orbit(axis,27,4,pi/4)]
  # Both table edges finish at the machined wiper land. Keep the stud pattern.
  outline=[(x+6.3,y) for x,y in rect(61.4,68,8)]
  plate(end+' trunnion table',pad,seal_axis,axis.cross(seal_axis),outline,12,iron,holes,1.25)
  register=ring(end+' journal register',q+axis*78,axis,21.55,31,6,cast)
  worldmap(register,lambda p:p+seal_axis*max(0,-.0244-(p-q*.001).dot(seal_axis)))
 # Machined eight-bolt spindle register and the two rear brake mounting lugs.
 flange=q+44*a
 holes=[(flange,a,113,36)]
 bolt_offsets=orbit(a,65,8,pi/8)
 holes.extend((flange+r,a,10,38) for r in bolt_offsets)
 outline=[(76*cos(pi*i/4)/cos(pi/8),76*sin(pi*i/4)/cos(pi/8)) for i in range(8)]
 plate('spindle flange',flange,back,up,outline,13,iron,holes,2)
 ring('spindle shoulder',flange+a*7,a,55,59,3,light)
 for v in bolt_offsets:
  rod('spindle stud',flange+v-a*5,flange+v+a*12,4.6,steel)
  hexhead('spindle bolt',flange+v+a*6.5,a,7.4)
 for j in (-1,1):
  p=q+a*41+back*92+up*(j*37)
  plate('caliper ear',p,back,up*j,[(-37,-18),(4,-13),(13,-8),(14,7),(9,15),(-38,28)],17,iron,[(p,a,12,32)],2)
  rod('caliper pin',p-a*12,p+a*20,5.9,steel)
  hexhead('caliper head',p-9*a,-a,9)
 # Relieved felt with a spherical wiping edge. Rigid retainer is clear of
 # the seal track. 0.04 mm represents the unloaded contact surface in the mesh.
 lip=[(t,sqrt(74.04**2-t*t)) for t in (-25,-25.5,-26,-26.5,-27)]
 felt=turn('felt wiper',q,seal_axis,[(-28.5,69),(-28.5,81),(-seat,81),(-seat,70)]+lip,rub,128,True)
 ret=ring('swivel retainer',q-29.75*seal_axis,seal_axis,70,83,2.5,steel,128)
 screws=orbit(seal_axis,76,8,pi/8)
 cut(ret,[(q-29.75*seal_axis+v,seal_axis,6.6,6) for v in screws])
 for v in screws:
  hexhead('wiper screw',q-31*seal_axis+v,-seal_axis,5)
 for j in [-1,1]:
  p=q-9*a+j*back*96
  plate('stop lug',p,back,up,rect(37,28,7),18,iron,[(p,a,11,32)],2)
  rod('adjuster stud',p-a*21,p+a*11,5.4,light)
  hexhead('stop locknut',p-a*9,-a,8.5)
  hexhead('stop head',p-a*21,-a,8)
 setgroup(label)
 pad=q-98.5*k
 for rear in ([True,False] if s<0 else [True]):
  seat=design[label,side+' tie rod seat' if rear else 'RH drag seat']
  sign=1 if rear else -1
  def station(x,y,z,b,h):return (s*x,q.y+y*sign,z,b,h)
  ss=[(*list(pad+sign*Y*25),23,9),station(675,45,-1,26,11),
      station(671,68,5,25,11),station(660,100,22 if rear else 29,22,10.5),
      station(641 if rear else 664,144,44 if rear else 64,18,10),
      station(abs(seat.x)+6,abs(seat.y-q.y)-38,seat.z-5,16,9),
      station(abs(seat.x)+1,abs(seat.y-q.y)-21,seat.z,15,9),
      station(abs(seat.x),abs(seat.y-q.y)-12,seat.z,14,8)]
  forged_arm('swept steering arm' if rear else 'relay horn',ss,k)
  land('rear' if rear else 'front',seat)
 assign(begin,side)
# Pitman from the unchanged sector spline to the trial relay ball.
gear=design['04 Pitman','sector']
tip=design['05 Drag link','pitman ball center']
relay=design['05 Drag link','RH relay ball center']
setgroup('04 Pitman')
i0=len(objects)
ring('sector boss',gear-18*Z,Z,15.1,27,30,forge)
hexhead('sector nut',gear-33*Z,-Z,20)
forged_arm('cranked pitman',[(440,-1905,297,21,12),(438,-1926,296,23,12),
 (433,-1953,282,20,12),(428,-1987,255,17,11),(425,-2015,246,16,10),(425,-2037,245,15,9)],Z)
turn('outer boss',tip+40*Z,Z,[(-10,8.25),(-10,19),(-8,22),(8,22),(10,20),(10,7)],forge,64,True)
assign(i0,'Pitman')
def ball_end(name,p,sg,key,studkey):
 i=len(objects);n=sg*Z
 turn(name+' socket',p,n,[(-15,13),(-12,18),(-8,20),(9,20),(13,18),(15,14)],forge,64)
 cyl(name+' dust cover',p+n*15,n,14,2,steel)
 turn(name+' boot',p,n,[(-30,9),(-29,14),(-26,16),(-22,17),(-20,16),(-17,18),(-12,15)],rub)
 ring(name+' boot band',p-n*26,n,14.8,16.5,1.5,bush)
 assign(i,key)
 i=len(objects)
 turn(name+' stud',p,n,[(-69,5),(-67,6.7),(-50,7),(-30,8.2),(-14,8),(-8,9)],light)
 hexhead(name+' castle nut',p-50*n,-n,11)
 rod(name+' cotter',p-63*n-X*10,p-63*n+X*10,1.25,zinc)
 assign(i,studkey)
def linkage(label,key,p,q,starts,rad,thread):
 setgroup(label)
 i=len(objects);d=(q-p).normalized()
 rod('cross tube' if key=='Tie' else 'relay tube',p+d*starts[0],q-d*starts[1],rad,tubeM,64)
 for j,(v,u,L) in enumerate(((p,d,starts[0]),(q,-d,starts[1]))):
  rod('straight forged end' if key=='Tie' else 'end forging',v,v+u*(L-10),thread+1.2,forge,48)
  rod('shank',v+u*(L-11),v+u*(L+2),thread-.5,light)
  for t in range(7):cyl('thread',v+u*(L-10+t*1.5),u,thread,.82,bush,40)
  h=v+u*(L+11)
  ring('split sleeve',h,u,rad-.2,rad+3,21,steel)
  # Rearward clamp ears, opening clocked sixty degrees from the longitudinal axis.
  direction=(Y*.5+Z*.866).normalized() if key=='Tie' else -Z
  lateral=u.cross(direction).normalized();direction=lateral.cross(u).normalized()
  for sign in [-1,1]:
   plate('pinch lug',h+direction*(rad+5)+lateral*(sign*4),u,direction,rect(18,16,3),5,steel,[],.9)
  c=h+direction*(rad+6)
  rod('clamp screw',c-lateral*11,c+lateral*12,4,bolt)
  hexhead('clamp head',c-lateral*7,-lateral,6)
 assign(i,key)
linkage('02 Tie rod','Tie',eyes['RH'],eyes['LH'],(40.2375,40.2375),15,11.5)
for side in ['LH','RH']:ball_end(side,eyes[side],1,'Tie',side)
linkage('05 Drag link','Relay',relay,tip,(49,92),14,10.5)
ball_end('RH relay',relay,1,'Relay','RH')
ball_end('pitman',tip,-1,'Relay','Pitman')
fixed=design['06 Steering damper','fixed damper']
moving=design['06 Steering damper','moving damper']
i=len(objects)
ring('damper takeoff',moving+Y*48,Y,7,18,43,forge)
rod('damper pin',moving-Y*18,moving+Y*73,7,bolt)
hexhead('takeoff nut',moving+Y*70,Y,10)
hexhead('damper nut',moving-Y*16,-Y,10)
assign(i,'Relay')
setgroup('06 Steering damper')
u=(moving-fixed).normalized()
i=len(objects)
rod('anchor',fixed+u*12,fixed+u*50,11,steel)
turn('damper cylinder',fixed,u,[(30,16),(34,24),(39,25),(308,25),(315,23),(321,19)],bronze)
cyl('gland',fixed+u*320,u,20,11,dark)
assign(i,'Cylinder')
i=len(objects)
ring('moving eye',moving,Y,13,19,26,steel)
cyl('moving cushion',moving,Y,13,30,rub)
rod('polished piston',moving-u*399,moving-u*13,9,chrome)
cyl('shaft shoulder',moving-u*27,u,13,18,metal)
assign(i,'Piston')
# Bake only the seven independent rigid transforms. Mesh parts remain editable.
def pivot(p,n,ang):
 return around(p*.001,Matrix.Rotation(radians(float(ang)),4,n))
def match(p,q,x,y):
 r=(q-p).rotation_difference(y-x).to_matrix().to_4x4()
 return Matrix.Translation(x*.001)@r@Matrix.Translation(-p*.001)
def at(m,p):return (m@(p*.001))*1000
scene.frame_start=1;scene.frame_end=len(poses)
for marker in list(scene.timeline_markers):scene.timeline_markers.remove(marker)
for f,name in [(1,'Right 35 deg'),(71,'Straight'),(141,'Left 35 deg')]:scene.timeline_markers.new(name,frame=f)
for f,row in enumerate(poses,1):
 mats={s:pivot(centers[s],axes[s],row[s+'_kingpin']) for s in centers}
 mats['Pitman']=pivot(gear,Z,row['sector'])
 l,r=[eyes[s] for s in ('LH','RH')]
 mats['Tie']=match(l,r,at(mats['LH'],l),at(mats['RH'],r))
 mats['Relay']=match(relay,tip,at(mats['RH'],relay),at(mats['Pitman'],tip))
 m=at(mats['Relay'],moving)
 mats['Cylinder']=match(fixed,moving,fixed,m)
 mats['Piston']=match(moving,fixed,m,fixed)
 for name,t in mats.items():
  o=drivers[name]
  o.location=t.translation;o.rotation_quaternion=t.to_quaternion()
  for field in ('location','rotation_quaternion'):o.keyframe_insert(data_path=field,frame=f)
scene.frame_set(71)
scene['Steering 07']='Scrub 1-141. Neutral 71. Rigid steering closure at ride height. Pinion, front stabilizer and locker cover contacts retained.'
def steering_views():
 cam=view('Steering',(-1.43,-2.88,-.94),(0,-1.743,.12),2.05,1800,1060)
 viewport((0,-1.743,.12),1.32,cam)
 mask=[o for o in scene.objects if o.type=='MESH' and not o.hide_render and not o.name.startswith(('08 RH','F RH swivel','F RH knuckle','F RH felt','F RH spindle','F RH trunnion','F RH lower trunnion','F RH upper trunnion','F RH upper journal','F RH lower journal','F RH wiper','F RH caliper ear','F RH caliper pin','F RH caliper head','F RH stop','F RH adjuster','05 Drag','02 Tie'))]
 for o in mask:o.hide_render=True
 view('Knuckle07',(-1.62,-1.90,-.31),(-.651,-1.685,.082),.59,1600,1000)
 view('Swivel07',(-.52,-2.54,.094),(-.65,-1.6932,.094),.36,1350,1080)
 view('Arm07',(-.08,-1.51,-.25),(-.65,-1.686,.086),.62,1600,1000)
 for o in mask:o.hide_render=False
 scene.camera=cam
