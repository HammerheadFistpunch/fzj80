"""Complete 15. Crossmember and automatic transmission isolator, world mm."""
def crossmember15():
 global base,group,ax
 base=V()
 for o in list(scene.objects):
  if o.name.startswith(('51203 |','51203 fastener','LH 51321B','RH 51321B','HF2AV mount','HF2AV anchor','HF2AV rubber','HF2AV bonded','HF2AV cradle','HF2AV isolator','HF2AV adapter')):
   bpy.data.objects.remove(o,do_unlink=True)
 root=col('15 | Transmission support')
 group=col('51203 | Boxed crossmember',root)
 ax='51203 |'
 y0=-624.69017
 def p(x,y,z):return V((x,y+y0,z))
 black=mat('Crossmember | satin enamel',(.082,.104,.123))
 upper=mat('Crossmember | upper stamping',(.12,.151,.174))
 zinc=mat('Support | plated hardware',(.46,.416,.323))
 weld=mat('Support | welds',(.156,.177,.183))
 rubber=mat('Insulator | rubber',(.037,.042,.048))
 def ease(x):
  t=max(0,min(1,x));return t*t*(3-2*t)
 def pad(x,c,w):
  return math.exp(-((x-c)/w)**4)
 def hole(x,y,d):return (p(x,y,110),Z,d,130)
 bolts=[(s*x,y) for s in (-1,1) for y in (-73,73) for x in (296,374 if y<0 else 363)]
 # Each shell has its own return and full material thickness. The perimeter flanges meet.
 xs=sorted(set(list(range(-390,391,5))+[-395,-393,393,395]))
 # Open throat at the rear edge. Both flanges turn down together.
 def relief(x):return ease((46-abs(x+128))/22)
 def section(x,top):
  u=abs(x);end=ease((u-154)/129)
  half=60+39*end-7*ease((u-383)/12)
  tab=17*pad(u,131,13)
  lo=73+9*ease((u-105)/194)
  # Rounded lower hat, shared horizontal weld lands outside the draw.
  if not top:
   right=[(0,lo),(28,lo),(33,lo+.8),(36,lo+3),(38,lo+7),(44,122),(45,125),(47,127),(50,128.25),(53,128.8)]
   left=[(-a,b) for a,b in right[1:][::-1]]
   outside=[(-half-tab,128.8)]+left+right+[(half,128.8)]
   right=[(0,lo+3.6),(28,lo+3.6),(31.6,lo+4.1),(33.5,lo+6),(34.5,lo+9),(40.5,123),(42,127),(45,130),(49,131.6),(53,132.38)]
   inside=[(-half-tab,132.38)]+[(-a,b) for a,b in right[1:][::-1]]+right+[(half,132.38)]
   def lower_z(t,z):
    if t<=0:return z
    return z-31.9*relief(x)*max(0,min(1,(z-84)/38))
   return [(t,lower_z(t,z)) for t,z in outside+inside[::-1]]
  def height(t):
   # Shallow crown and two tapered end draws. Rear edge has an asymmetric pocket.
   h=130.2+5.7*ease((abs(t)-29)/17)
   h+=5.1*ease((u-168)/110)*ease((385-u)/35)*pad(t,-19,8)
   h-=relief(x)*ease((t+12)/39)*(27.0+4.9*ease((t-29)/17))
   return h
  yy=[-half-tab]+list(range(-54,55,3))+[half]
  return [(t,height(t)) for t in yy]+[(t,height(t)-3.5) for t in yy[::-1]]
 for top in [False,True]:
  ob=wrap('Upper pressing' if top else 'Lower pressing',[[p(x,t,h) for t,h in section(x,top)] for x in xs],upper if top else black,True)
  holes=[hole(x,y,14) for x,y in bolts]+[hole(x,-65,8.5) for x in (-131,131)]
  if top:holes.extend([hole(-49,0,13),hole(49,0,13),hole(0,0,11)])
  else:
   holes.extend([hole(x,0,44) for x in [-300,-49,49,300]])
   holes.extend([hole(x,y,d) for x,y,d in [(-211,-8,9),(-176,9,13),(-96,-16,8),(-95,14,8),(153,8,14),(190,-8,9)]])
  cut(ob,holes)
  for face in ob.data.polygons:face.use_smooth=True
  ob.data.set_sharp_from_angle(angle=.59)
  ob['section']='Upper 3.5 mm / lower 3.6 mm, photo reconstruction'
  ob['part_role']='Removable box section'
 # Weld line spot impressions on the doubled flanges.
 for s in [-1,1]:
  for x in range(-350,351,35):
   y=s*(56+25*ease((abs(x)-154)/129))
   if s>0 and -180<x<-75:continue
   if abs(x)>265 or min(math.hypot(x-i,y-j) for i,j in bolts)<17:continue
   turn('Spot weld',p(x,y,135.9),Z,[(-4.5,3.3),(.13,3.1),(.16,2.1),(.01,1.8)],black,20)
  if s>0:
   for x in [-143,-113]:cyl('Spot weld',p(x,56,101.9),Z,3,4.6,black)
  q=p(131*s,-65,135.9)
  soften(ring('Skid nut',q+3.6*Z,Z,5.1,8,7.2,steel,6),.4)
  for x in (49,300):
   h=73+9*ease((x-105)/194)
   turn('Drawn access rim',p(x*s,0,h),Z,[(-1.7,22),(-1.7,23),(-1,24),(0,26),(.7,26),(.7,22)],black,48,True)
 # Rails stay in place. Spotface through the bottom wall only.
 for s,side in [(-1,'RH'),(1,'LH')]:
  group=col(side+' | Welded angle support',root)
  ax=side+' 51321B |'
  rail=bpy.data.objects[side+' pressed box rail']
  tree=BVHTree.FromPolygons([rail.matrix_world@v.co*1000 for v in rail.data.vertices],[f.vertices[:] for f in rail.data.polygons])
  def wall(t):return abs(tree.ray_cast(p(0,t,171),s*X)[0].x)
  ys=list(range(-96,97,8))
  def bend_profile(t):
   x=wall(t)-.1
   return [(275,135.93),(x-11,135.93),(x-6,137),(x-2,140),(x,146),(x,199),(x-5,199),(x-5,147),(x-6.5,143.5),(x-9,141.5),(x-12,140.93),(275,140.93)]
  angle=wrap('Bent L bracket',[[p(s*i,t,z) for i,z in bend_profile(t)] for t in ys],steel,True)
  cut(angle,[hole(s*296,t,13.5) for t in [-73,73]])
  for t in (-94,94):
   x=wall(t)
   plate('End gusset',p(0,t,0),s*X,Z,[(278,140.6),(x-4.6,140.6),(x-4.6,196),(x-9,196),(278,148)],4,steel,b=1)
   rod('Side weld',p(s*(x-1),t,146),p(s*(x-1),t,198),2.35,weld)
  for i,j in zip(ys,ys[1:]):
   rod('Top weld',p(s*(wall(i)-1),i,199),p(s*(wall(j)-1),j,199),2.1,weld)
  cut(rail,[(p(s*x,t,142),Z,13.4,14) for x,t in [(374,-73),(363,73)]])
  for t in (-73,73):
   x=374 if t<0 else 363
   q=p(s*x,t,135.92)
   plate('Rail pad',q+1.99*Z,X,Y,rect(20,36,4),3.98,black,[(q,Z,14,30)],.65)
   for a,lower in [(x,143.44),(296,140.95)]:
    q=p(s*a,t,lower)
    plate('Captive nut',q+6*Z,X,Y,rect(18,21,2.5),12,steel,[(q,Z,12.25,40)],.8)
    for dy in (-10.7,10.7):
     rod('Nut weld',q+Y*dy-6*X,q+Y*dy+6*X,1.25,weld)
  ax='51203 fastener'
  for x,t in bolts:
   if x*s<0:continue
   q=p(x,t,128.77)
   turn('M12 shank',q,Z,[(-2.6,5.8),(28,5.8),(29,5.2)],steel,32)
   ring('Clamp washer',q-1.25*Z,Z,6.2,13,2.5,zinc)
   soften(cyl('Hex head',q-6.5*Z,Z,10.97,8,zinc,6),.6)
   for h in [26,27.5]:ring('Thread',q+h*Z,Z,5.5,6,.55,light,32)
 # Automatic mount. Two downward studs and two paired upper ears.
 group=col('Automatic transmission | isolator',root)
 ax='51203 mount |'
 land=p(0,0,130.22)
 plate('Bonding plate',land+2*Z,X,Y,rect(149,61,4),4,black,[(land,Z,11,30)],.75)
 # Double bend on each half, constant gauge along the two bend radii.
 wing=radians(16);ramp=radians(53);gauge=5.
 path=[(0,19,0),(16,19,0)]
 def arc(a,b,R):
  x,z,_=path[-1]
  for k in range(1,9):
   t=a+(b-a)*k/8
   path.append((x+R*(sin(t)-sin(a)),z+R*(cos(a)-cos(t)),t))
 arc(0,ramp,10)
 x,z,_=path[-1];path.append((x+16*cos(ramp),z+16*sin(ramp),ramp))
 arc(ramp,wing,-9)
 start,height,_=path[-1]
 def wing_z(x):return height+(x-start)*tan(wing)
 path.append((87,wing_z(87),wing))
 for s in (-1,1):
  q=land+s*49*X
  cyl('Stud',q-11*Z,Z,5.8,26,steel)
  ring('Stud washer',q-4.8*Z,Z,6.2,11,2.5,zinc)
  soften(ring('Stud nut',q-11.08*Z,Z,7,10.8,10,zinc,6),.45)
  for h in [17,18.5,20,21.5]:ring('Stud thread',q-h*Z,Z,5.6,6,.7,steel,28)
  rows=[]
  for h,x,w,d in [(4,48,40,55),(6,48,40,54),(10,48,37,52),(25,52,29,50),(0,54,25,51)]:
   rows.append([land+X*(s*x+i)+Y*j+Z*(h if h else wing_z(x+s*i)) for i,j in rect(w,d,3)])
  soften(wrap('Bonded rubber block',rows,rubber),1.1)
 # Paired attachment bores are perpendicular to each inclined mounting face.
 contour=[(-x,z,-a) for x,z,a in path[1:][::-1]]+path
 def section_v(t):
  return [land+(x-d*sin(a))*X+t*Y+(z+d*cos(a))*Z for d,row in [(0,contour),(gauge,contour[::-1])] for x,z,a in row]
 cap=wrap('Double bent V bridge',[section_v(t) for t in (-29,29)],black)
 cut(cap,[(land+s*74*X+Y*t+Z*wing_z(74),cos(wing)*Z-s*sin(wing)*X,11.5,30) for s in (-1,1) for t in (-17,17)]+[(land+Z*20,Z,11.5,30)])
 soften(cap,.95)
 cap['wing_angle_deg']=16
 cap['inner_ramp_deg']=53
 cyl('Travel stop stud',land+17*Z,Z,5,39,zinc)
 ring('Stop cushion',land+10*Z,Z,5.5,16,12,rubber)
 ring('Travel stop washer',land+26.2*Z,Z,5.4,11.5,2.4,zinc)
 soften(ring('Stop nut',land+31*Z,Z,6,10,7.2,zinc,6),.45)
 bpy.context.view_layer.update()
crossmember15()
