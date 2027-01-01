iron=mat('Graphite cast iron',(.094,.108,.119))
alloy=mat('Locker | aluminum',(.44,.465,.475))
def build_case(tag,c,offset,L,sg):
 global group,ax
 ax=tag
 group=col(tag+' | Recast carrier',root)
 w=sg*Y
 front=tag=='F'
 startidx=len(objects)
 def pos(t,x,z):return c+w*t+X*x+Z*z
 def shell(name,rows):
  return wrap(name,[[pos(t,x+rx*cos(i*pi/48),z+rz*sin(i*pi/48)) for i in range(96)] for t,x,z,rx,rz in rows],iron,True)
 def rib(a,b,rows):
  # A tapered web between the heel and the bearing boss.
  d=V((a,0,b)).normalized();u=w.cross(d)
  wrap('web',[[pos(t,x,z)+u*width*k+d*h for k,h in [(-1,-depth),(-1,-2),(-.65,0),(.65,0),(1,-2),(1,-depth)]] for t,x,z,width,depth in rows],iron)
 if front:
  body=shell('Cast pinion snout',[(59,0,0,97,97),(73,0,0,95,94),(91,1,3,89,88),(104,3,10,78,76),(115,6,19,63,59),(124,10,29,39,36),(126,10,29,20,20)])
  shell('bearing barrel',[(65,17,28,70,63),(94,24,38,64,56),(115,30,46,56,52),(134,34,50,50,47),(152,34,50,44,41),(165,34,50,41,39),(196,34,50,41,39),(202,34,50,40,39)])
  for sign in [-1,1]:
   rib(sign,0,[(60,sign*92,26,7,45),(87,sign*86+4,29,7,50),(112,sign*76+14,34,6,50),(142,sign*57+26,41,5,41),(170,sign*41+34,49,4,22)])
   rib(0,-1,[(61,sign*37,-90,8,55),(86,sign*35+4,-78,7,56),(109,sign*32+10,-52,6,62),(132,sign*26+20,-16,5,56),(155,sign*19+31,11,4,32),(165,sign*16+34,19,3,18)])
  rib(0,1,[(61,16,99,8,32),(92,22,102,7,29),(128,32,101,6,24),(159,34,92,4,16)])
  shell('actuator plinth',[(60,-80,4,35,46),(83,-83,4,34,44),(101,-85,4,32,40)])
  for x,z in [(-111,28),(-107,-24),(-66,-27)]:
   cyl('mount lug',pos(81,x,z),w,11,40,iron)
 else:
  body=shell('Cast pinion snout',[(59,0,0,115,115),(74,0,0,112,112),(94,0,0,105,104),(113,-2,-4,94,92),(126,-4,-9,82,77),(137,-8,-13,64,55),(142,-12,-15,42,32)])
  shell('bearing barrel',[(73,-21,-31,77,70),(117,-31,-45,68,63),(142,-34,-50,61,58),(164,-34,-50,55,53),(176,-34,-50,50,49),(211,-34,-50,48,47),(224,-34,-50,47,46),(228,-34,-50,43,42)])
  for sign in [-1,1]:
   for z in [-51,0,49]:
    extent=115 if z==0 else 104
    if z>0:
     rows=[(60,sign*102,47,7,45),(82,sign*100,47,6,58),(110,sign*91-4,42,6,68),(132,sign*78-10,36,5,75),(151,sign*58-18,23,5,74),(171,sign*37-31,-14,4,53)]
    else:
     zz=-69 if z<0 else -31
     rows=[(60,sign*extent,z,7,48),(82,sign*(extent-2)-2,z,6,58),(112,sign*(extent-11)-8,z-4,6,64),(145,sign*85-19,(z+zz)/2,6,62),(181,sign*62-29,zz+6,5,52),(207,sign*44-34,zz,4,28)]
    rib(sign,0,rows)
  for sign in [-1,1]:
   rib(0,1,[(60,sign*30,111,7,45),(98,sign*30-4,94,6,63),(127,sign*29-11,64,6,68),(154,sign*24-25,29,5,64),(180,sign*20-34,-2,4,40)])
 # Fuse webs and bosses, then soften the fillets as one foundry casting.
 parts=objects[startidx:]
 bpy.ops.object.select_all(action='DESELECT')
 for ob in parts:ob.select_set(True)
 bpy.context.view_layer.objects.active=body
 bpy.ops.object.join()
 del objects[startidx:]
 body.data.remesh_voxel_size=.00145;body.data.remesh_voxel_adaptivity=0
 bpy.ops.object.voxel_remesh()
 sm=body.modifiers.new('Fillets','SMOOTH');sm.factor=.87;sm.iterations=10;apply(body,sm)
 md=body.modifiers.new('Surface','DECIMATE');md.ratio=.18;apply(body,md)
 if front:
  cut(body,[(c+w*69+d,w,23,33) for i,d in enumerate(orbit(w,109,10,pi/10)) if i in (0,2,3,9)])
 for f in body.data.polygons:f.use_smooth=True
 body.data.set_sharp_from_angle(angle=.78)
 body.data.update()
 body['axle']=tag
 original.append(body);drives.append(body)
 for ob in original:
  if ob.name.startswith(tag+' Differential flange'):ob.data.materials[0]=iron
  if ob.name.startswith(tag+' Propeller flange'):
   for f in ob.data.polygons:
    if abs(f.normal.y)>.99:f.use_smooth=False
   ob.data.set_sharp_from_angle(angle=.6)
 q=c+w*L+offset
 collar('seal lip',q-w*30,w,42,6,steel)
 turn('flange fillet',q,w,[(-26,28),(-19,30),(-15,35),(-12,39)],steel)
 group=col(('Front' if front else 'Rear')+' | E-locker actuator',group)
 if not front:
  # Separate mounting adapter on the passenger side, keeping rear casting intact.
  shell('locker adapter',[(76,-100,22,24,35),(88,-117,22,36,44),(108,-134,22,35,42),(123,-139,22,34,40)])
  for x,z in [(-111,28),(-107,-24),(-66,-27)]:
   cyl('mount lug',pos(104,x-51,z+18),w,11,39,iron)
 def actuator():
  def pos(t,x,z):
   return c+w*(t+(0 if front else 23))+X*(x-(0 if front else 51))+Z*(z+(0 if front else 18))
  motor=pos(125,-101,37)
  center=pos(100,-88,4)
  turn('reduction case',center,w,[(0,37),(3,40),(8,40),(10,37),(34,36),(38,33),(40,28)],alloy)
  collar('gasket',center+w*2,w,40.3,2,dark)
  turn('drive cap',center,w,[(39,26),(44,24),(46,19),(49,18),(50,12)],steel)
  for x,z in [(-111,28),(-107,-24),(-66,-27)]:
   cyl('case boss',pos(117,x,z),w,9,33,alloy)
   hexhead('locker screw',pos(133,x,z),w,6)
  for v in orbit(w,19,3,pi/6):hexhead('cover bolt',center+w*45+v,w,4.4)
  plate('motor base',motor,X,Y,rect(55,52,9),7,steel)
  turn('electric motor',motor,Z,[(3,24),(7,24),(8,23),(43,23),(46,21),(47,10),(51,9)],alloy)
  for i in [-1,1]:
   hexhead('motor bolt',motor+X*i*19+Y*17+Z*3,Z,4)
  cyl('limit switch',pos(118,-64,41),Z,10,27,steel)
  collar('switch hex',pos(118,-64,56),Z,12,8,light,6)
  collar('insulator',pos(118,-64,65),Z,8,12,dark)
  plate('sealed plug',pos(127,-118,12),Y,Z,rect(25,20),27,dark)
  for j in range(3):collar('wire gland',pos(123+j*3,-134,11),w,7,2.5,rub)
 actuator()
 for ob in objects[startidx:]:
  ob['axle']=tag
  original.append(ob);drives.append(ob)
 del objects[startidx:]
