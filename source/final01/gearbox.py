"""Toyota four-pad steering gear, exterior reconstruction. World mm."""
ax='03 Steering gear'
base=V()
group=bpy.data.objects[ax+' sector shaft'].users_collection[0]
for ob in list(group.objects):
 if ob.name.startswith(ax+' ') and ob.name!=ax+' sector shaft':
  bpy.data.objects.remove(ob,do_unlink=True)
def make_gear():
 iron=mat('Steering | phosphate cast iron',(.125,.139,.15))
 s=V((440,-1890,315))
 turn('sector casting',s,Z,[(0,26),(3,30),(10,30),(14,32),(102,32),(114,34),(136,44),(141,45),(213,45),(217,43)],iron)
 ring('sector wiper',s+Z,Z,15,23,3,seal)
 # Rail-side mounting pads. Upper rear pad sits on the tower doubler.
 plate('foot web',(407,-1843,387),Y,Z,[(-63,14),(-57,-33),(-48,-43),(46,-16),(53,25),(51,39),(-43,29)],17,iron,holes=[((407,y,z),X,13.2,90) for y,z in [(-1899.37,402.94),(-1891.27,354.29),(-1795.39,381.72)]],b=2)
 for i,(y,z) in enumerate([(-1899.37,402.94),(-1891.27,354.29),(-1795.39,381.72),(-1778.35,418.27)]):
  p=V((412 if i==3 else 397.30 if i==2 else 390.16,y,z))
  length=425-p.x
  turn('cast mounting ear',p,X,[(0,6.6),(0,14),(2,15.5),(length-3,15.5),(length,13),(length,6.6)],iron,48,True)
  if i==3:ring("upper pilot",p-10.92*X,X,6.6,8,21.84,iron)
  if i==2:ring('rear land',p-3.57*X,X,6.6,9,7.14,iron)
  if i>=2:
   hexhead('mount bolt',p+length*X,X,9)
   rod('mount shank',p,p+length*X,5.8,bolt)
  else:rod('captive stud',p,p+X*22,5.8,bolt)
 rod("upper ear rib",(418,-1778,418),(411,-1811,409),10,iron)
 for i,z in enumerate([362,401]):
  rod('foot buttress',(417,-1880,z),(412,-1805,z+15),10,iron)
 # Cap and lash screw
 cyl('cover gasket',s+217*Z,Z,42,2,seal)
 plate('sector cover',s+224*Z,X,Y,rect(84,84,12),12,iron,b=4)
 for d in orbit(Z,42,4,pi/4):
  turn('cap column',s+d,Z,[(165,7),(174,11),(216,11),(217,10)],iron)
  hexhead('cover bolt',s+d+230*Z,Z,8)
 turn('adjuster land',s,Z,[(229,24),(232,21),(234,14)],iron)
 hexhead('lash locknut',s+234*Z,Z,11,dark)
 cyl('adjuster',s+244*Z,Z,5,8,light)
 plate('adjuster slot',s+248*Z,X,Y,rect(8,1.4,.2),.3,seal,b=0)
 # Inboard power piston, valve and splined input share one axis.
 w=V((369,-1890,516))
 a=V((-.32,1,.31)).normalized()
 u,v,_=basis(a)
 turn('power cylinder',w,a,[(-90,34),(-87,39),(-81,42),(59,42),(63,40),(66,37)],iron)
 turn('front plug',w,a,[(-94,30),(-92,34),(-89,34)],dark)
 ring('retaining wire',w-93*a,a,29,32,2,steel)
 turn('transfer neck',s+Z*194,w-(s+Z*194),[(0,40),(34,39),(69,35)],iron)
 turn('valve housing',w,a,[(66,34),(72,36),(78,36),(82,30),(120,30),(124,28),(126,20),(131,19)],iron)
 ring('valve joint',w+66*a,a,26,37,1.3,seal)
 for d in orbit(a,36,4,pi/4):
  rod('valve ear',w+d+46*a,w+d+78*a,9,iron)
  hexhead('valve bolt',w+d+78*a,a,7,dark)
 ring('input seal',w+131*a,a,9,16,4,seal)
 shaft=turn('input shaft',w,a,[(129,10),(140,10),(143,7.5),(149,7.5),(151,9),(172,9),(174,7)],light)
 shaft['tip_mm']=list(w+174*a)
 shaft['direction']=list(a)
 for d in orbit(a,9,32):rod('spline',w+152*a+d,w+171*a+d,.72,light,8)
 for i,t in enumerate([89,109]):
  p=w+t*a+u*(12 if i else -12)
  turn('hydraulic boss',p,v,[(15,13),(31,13),(35,11),(44,11)],iron)
  ring('port seat',p+44*v,v,5,10,3,light)
  cyl('port recess',p+44.1*v,v,5,.35,seal)
 for off in [18,-18]:
  q=w+103*a-u*27+v*off
  rod('oil gallery',w-56*a-u*37+v*off,q,6,iron)
  cyl('gallery plug',q,a,5,3,dark,6)
make_gear()
bpy.context.view_layer.update()
