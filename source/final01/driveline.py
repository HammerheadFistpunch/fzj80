"""HF2AV and 37110-derived shafts. All construction in mm."""
import numpy as np
from mathutils import Matrix
base=V()
drive_root=col('11 | Driveline')
ax='HF2AV'
group=col('HF2AV | transfer and mounting',drive_root)
alloy=mat('Case | aluminium',(.42,.44,.45))
paint11=mat('Tube | phosphate',(.093,.123,.135))
fork=mat('Forged yokes',(.15,.174,.181))
theta=radians(4)
long11=Y*cos(theta)-Z*sin(theta)
high11=X.cross(long11)
def build11():
 global group,ax
 # Local scan x aft, y passenger side, z up. Project measured output faces.
 orig=V((-182,0,220))
 def end(i,y):return orig+Y*y+long11*[-139,312.5][i]
 def lengths(y):return [(end(i,y)-design[k,'Companion flange face']).length for i,k in enumerate('FR')]
 lo,hi=-600,-280
 for _ in range(32):
  y=(lo+hi)/2
  f,r=lengths(y)
  if f-31*25.4<r-38*25.4:lo=y
  else:hi=y
 centre=orig+Y*y
 def scan(x,b,z):return centre+x*long11-(b-182)*X+(z+158)*high11
 # Case exterior is now installed from the filled STL in case13.py.
 # Offset isolator and gusseted cradle to existing 98 mm landing pattern.
 land=V((0,-624.69017,118.43))
 plate('mount foot',land+4*Z,X,Y,rect(166,80,10),8,plateM,[(land+s*49*X,Z,12.5,40) for s in (-1,1)])
 for s in [-1,1]:
  pt=land+s*49*X
  rod('anchor stud',pt-5*Z,pt+14*Z,5.8,bolt)
  hexhead('anchor',pt+8*Z,Z,10)
  for h,w in [(9,54),(22,51),(35,54)]:
   plate('rubber isolator',land+X*19*s+Z*(h+6),X,Y,rect(36,w,5),14,seal,b=2)
  plate('bonded shim',land+X*19*s+Z*28,X,Y,rect(36,56,5),2,light)
 top=land+Z*51
 span=y-top.y-12
 plate('cradle pan',top+Y*(span/2-17),X,Y,rect(138,span+34,7),8,steel)
 for s in (-1,1):
  plate('cradle web',top+X*60*s,Y,Z,[(-27,3),(span+3,3),(span+7,101),(span-28,98),(20,29),(-27,22)],7,plateM,b=2)
  hexhead('isolator nut',top+X*s*22+4*Z,Z,9)
 # Adapter at lower input-case perimeter, clear of transmission bore
 pad=scan(-6,0,-151)
 plate('adapter',pad,X,high11,rect(196,116,14),13,steel,b=3)
 for s in [-1,1]:
  for z in [-33,36]:
   p=pad+s*77*X+z*high11
   hexhead('adapter fastener',p-6.5*long11,-long11,10)
 report={}
 for idx,k in enumerate('FR'):
  direct=1 if idx==0 else -1
  p=design[k,'Companion flange face']
  q=end(idx,y)
  d=V((0,direct*cos(theta),sin(theta)))
  e=-direct*long11
  output=turn(k+' output',q,e,[(-30,31),(-24,33),(-16,34),(-11,40),(-10,53),(-1,53),(0,52)],steel)
  cut(output,[(q+33*(i*X+j*e.cross(X)),e,10.5,35) for i in (-1,1) for j in (-1,1)])
  ring(k+' output seal',q-22*e,e,31,45,8,dark)
  ring(k+' bearing retainer',q-26*e,e,32,49,7,steel)
  u=p+45*d;v=q+45*e
  # Both shafts run from the sliding yoke toward the fixed tube end.
  A,B=(u,v) if idx==0 else (v,u)
  w=(B-A).normalized();L=(B-A).length
  tr=(X-w*w.x).normalized()
  cross=w.cross(tr)
  ax=('Front' if idx==0 else 'Rear')+' prop'
  group=col(ax+' | live slip joint',drive_root)
  def empty(n,pt):
   o=bpy.data.objects.new(ax+' '+n,None);group.objects.link(o);o.location=pt*.001;o.empty_display_size=.018;o.empty_display_type='PLAIN_AXES';return o
  def parent(o,t):
   mw=o.matrix_world.copy();o.parent=t;o.matrix_parent_inverse=t.matrix_world.inverted();o.matrix_world=mw
  axle=bpy.data.objects[k+' Propeller flange']
  src=empty('axle pivot',u);dst=empty('case pivot',v)
  bpy.context.view_layer.update();parent(src,axle)
  def aim(n,pt,ref,target,a):
   ob=empty(n,pt);ob.rotation_mode='QUATERNION';ob.rotation_quaternion=a.to_track_quat('Z','Y')
   loc=ob.constraints.new('COPY_LOCATION');loc.target=ref
   con=ob.constraints.new('DAMPED_TRACK');con.target=target;con.track_axis='TRACK_Z'
   return ob
  left,right=(src,dst) if idx==0 else (dst,src)
  slip=aim('sliding fork',A,left,right,w);tube=aim('tube carrier',B,right,left,-w)
  bpy.context.view_layer.update()
  def tie(start,t):
   bpy.context.view_layer.update()
   for ob in objects[start:]:parent(ob,t)
  def grease(p,a):
   cyl('zerk base',p,a,4,6,bolt,6)
   turn('grease nipple',p,a,[(3,3),(5,2),(7,3),(9,2.6),(10,1.4)],light,20)
  def yoke(c,j,h,t,fl):
   # j along cups, h toward root
   start=len(objects);b=j.cross(h).normalized()
   for sign in (-1,1):
    a=j*sign
    ctr=c+30*a
    outline=[(-34,-19),(-22,-19),(-7,-19)]+[(19.2*cos(x),19.2*sin(x)) for x in [-pi/2+i*pi/20 for i in range(21)]]+[(-7,19),(-22,19),(-34,19)]
    if fl:outline=[(-34,-10),(-23,-13)]+outline[2:-2]+[(-23,13),(-34,10)]
    plate('flange ear' if fl else 'shaft ear',ctr,-h,b,outline,16,fork,[(ctr,a,29,52)],b=2.1)
    turn('bearing cup',c,a,[(17.5,9.65),(17.5,14),(20,14),(20.1,12.75),(22,12.75),(22.1,14),(37.6,14),(38,13.4),(38,9.65),(34,9.65)],steel,48,True)
    ring('cup seal',c+17.1*a,a,11.8,14,1.1,seal)
    ring('retaining clip',c+21*a,a,12.85,16.2,1.75,light)
    cyl('cup face',c+38*a,a,11,.6,dark)
   tie(start,t)
  for fl,pt,axis,c,ref in [(True,p,d,u,src),(False,q,e,v,dst)]:
   j=axis.cross(tr).normalized()
   side=1 if (fl==bool(idx==0)) else -1
   h=side*w;carrier=slip if side==1 else tube
   # Project each shaft trunnion into the flange plane, allowing flange rotation.
   # The spider follows the rigid shaft X axis and the flange's free Y axis.
   def orient(label,origin,x,y,z,anchor):
    rig=empty(label,origin)
    rig.matrix_world=Matrix.Translation(origin*.001)@Matrix([x,y,z]).transposed().to_4x4()
    bpy.context.view_layer.update();parent(rig,anchor)
    return rig
   def lock(rig,anchor,direction,track,locked):
    target=empty('bearing guide',c+direction*50)
    bpy.context.view_layer.update();parent(target,anchor)
    con=rig.constraints.new('LOCKED_TRACK');con.target=target
    con.track_axis='TRACK_'+track;con.lock_axis='LOCK_'+locked
    bpy.context.view_layer.update()
   flange=orient('flange rotation',c,j.cross(axis),j,axis,ref)
   lock(flange,carrier,tr,'X','Z')
   spider=orient('spider',c,tr,j,tr.cross(j),carrier)
   lock(spider,flange,j,'Y','X')
   start=len(objects)
   bp=28.991 if fl else 33
   offs=[X*(s*bp)+axis.cross(X)*(r*bp) for s in (-1,1) for r in (-1,1)]
   plate('axle flange' if fl else 'case flange',pt+axis*5.025,X,axis.cross(X),rect(2*(bp+10.65),2*(bp+10.65),6),10,fork,[(pt+a,axis,10.5,44) for a in offs]+[(pt,axis,40,44)],1.4)
   for a in offs:
    hexhead('flange nut',pt+a+10*axis,axis,8,bolt)
    rod('flange stud',pt+a+( -6 if fl else 0)*axis,pt+a+20*axis,4.7,steel)
   tie(start,ref)
   start=len(objects)
   turn('yoke root',pt,axis,[(8,20),(8,29),(12,30),(17,29),(19,27),(19,20)],fork,48,True)
   tie(start,flange)
   yoke(c,j,-axis,flange,True)
   yoke(c,tr,h,carrier,False)
   start=len(objects)
   for vec in (j,tr):
    turn('journal cross',c,vec,[(-32.5,8.55),(-19,8.55),(-14,12),(14,12),(19,8.55),(32.5,8.55)],steel)
   grease(c+(j+tr)*6+h*7,(j+tr+h*2).normalized())
   tie(start,spider)
  start=len(objects)
  # 5 in total travel: 128 mm engagement at ride, 64.5 at full extension.
  turn('slip barrel',A,w,[(30,27),(34,34),(39,38),(42,31),(56,29.5),(58,25),(226,25),(230,28),(237,28),(237,20.5),(40,20.5),(40,15),(30,15)],fork,64,True)
  ring('dust wiper',A+w*238,w,20.45,27,6,seal)
  ring('retainer',A+w*234,w,26,29,5,steel)
  grease(A+w*69+cross*25,cross)
  tie(start,slip)
  start=len(objects)
  turn('male slip spline',A,w,[(109,18),(111,20),(298,20),(309,20),(312,22.5),(315,22.5),(319,32.5)],light)
  for off in orbit(w,19.6,24):
   rod('spline land',A+off+w*111,A+off+w*303,.72,steel,8)
  turn('fixed yoke',B,-w,[(30,27),(36,35),(45,36.29),(50,36),(55,34.75),(71.5,34.75)],fork)
  turn('large tube',A,w,[(318,32.5),(321,34.75),(327,34.75),(328,32.5),(L-71.5,32.5),(L-71,34.75),(L-67,34.75)],paint11,80)
  for t in [325,L-71]:
   turn('circumferential weld',A+w*t,w,[(-3,33),(-1,35),(1,35),(3,33)],steel)
  for t in [358,L-106]:
   plate('balance tab',A+w*t+cross*33,tr,w,rect(18,27,3),3,steel)
  tie(start,tube)
  # Distance driver shows actual plunge under axle motion without stretching meshes.
  slip['extension_mm']=0.
  drv=slip.driver_add('["extension_mm"]').driver
  measure=drv.variables.new();measure.name='span';measure.type='LOC_DIFF'
  measure.targets[0].id=src;measure.targets[1].id=dst
  drv.expression=f'span*1000-{L:.7f}'
  slip['total_stroke_mm']=127.;slip['neutral_engagement_mm']=128.
  slip['neutral_joint_span_mm']=L
  report[k]=dict(axle_face=list(p),case_face=list(q),nominal_mm=[787.4,965.2][idx],face_span_mm=(q-p).length,joint_span_mm=L,straight_tube_mm=L-399.5)
  ax='HF2AV';group=bpy.data.collections['HF2AV | transfer and mounting']
 bpy.context.view_layer.update()
 print('DRIVE',report,flush=True)
 (P.parents[1]/'validation/driveline.json').write_text(json.dumps(report,indent=2))
build11()


