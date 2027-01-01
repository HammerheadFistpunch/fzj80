import bpy,bmesh,math,json,csv,bisect
from mathutils import Vector
from math import sin,cos,pi
from pathlib import Path
P=Path(__file__).resolve().parent; O=P/'deliverable'; O.mkdir(exist_ok=True)
S=json.loads((P/'precision_frame_spec_rev12.json').read_text());st=S['rail_stations'];ys=[a['y'] for a in st]
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene;scene.unit_settings.system='METRIC';scene.unit_settings.length_unit='MILLIMETERS'
def coll(n):
 c=bpy.data.collections.new(n);scene.collection.children.link(c);return c
RA=coll('01 | Boxed rails');CR=coll('02 | Welded crossmembers');BM=coll('03 | Body supports');SU=coll('04 | Suspension pivots');SP=coll('05 | Spring and shock mounts');AC=coll('06 | Ancillary brackets');RE=coll('07 | Removable equipment');DA=coll('08 | Factory datums');VI=coll('09 | Inspection cameras')
def mat(n,c):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);return m
steel=mat('Black e-coated steel',(.18,.21,.23));press=mat('Pressed steel',(.26,.29,.31));collar=mat('Reinforced flange',(.39,.42,.44));seam=mat('Visible seam envelope',(.22,.24,.25));rubber=mat('Rubber',(.075,.078,.08));rem=mat('Removable hardware',(.25,.24,.21))
parts=[];checks=[];rail_results=[];primary={}
X=(1,0,0);Y=(0,1,0);Z=(0,0,1)
def mesh(n,v,f,c,m=steel,code='',source='',confidence='photo-informed; unmeasured dimensions estimated',thick=None,physical=True):
 me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new(n,me);c.objects.link(o);me.materials.append(m)
 if physical:
  o['EPC_reference']=code;o['evidence']=source;o['dimensional_confidence']=confidence
  if thick:o['assumed_thickness_mm']=thick*1000
  parts.append(o)
 return o
def apply(o,md):
 bpy.context.view_layer.objects.active=o;o.select_set(True)
 try:bpy.ops.object.modifier_apply(modifier=md.name);ok=True
 except Exception as e:print('MOD_FAIL',o.name,str(e),flush=True);o.modifiers.remove(md);ok=False
 o.select_set(False);return ok
def sheet(n,v,f,c,m=press,t=.0035,code='',source=''):
 o=mesh(n,v,f,c,m,code,source,thick=t);md=o.modifiers.new('Assumed gauge','SOLIDIFY');md.thickness=t;md.offset=-.5;md.use_even_offset=True;apply(o,md);return o
def basis(axis):
 a=Vector(axis).normalized();v=Vector(Z) if abs(a.z)<.8 else Vector(Y);u=v.cross(a).normalized();v=a.cross(u);return u,v,a
def bore(p,axis,d,l=.06,slot=0,slotdir=Y):
 u,v,a=basis(axis);p=Vector(p);dd=Vector(slotdir);dd-=a*dd.dot(a)
 if dd.length<.01:dd=u
 dd.normalize();q=a.cross(dd);N=40;r=d/2;vs=[]
 for h in [-l/2,l/2]:
  for i in range(N):
   ang=2*pi*i/N
   off=dd*(cos(ang)*r+(slot/2 if cos(ang)>=0 else -slot/2))+q*(r*sin(ang)) if slot>0 else u*(r*cos(ang))+v*(r*sin(ang))
   vs.append(tuple(p+a*h+off))
 fs=[tuple(range(N-1,-1,-1)),tuple(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]
 return vs,fs
def cut(o,cutters):
 if not cutters:return True
 v=[];f=[]
 for vv,ff in cutters:
  k=len(v);v.extend(vv);f.extend(tuple(k+a for a in face) for face in ff)
 cu=mesh('__cutter',v,f,o.users_collection[0],physical=False)
 md=o.modifiers.new('Through apertures','BOOLEAN');md.operation='DIFFERENCE';md.solver='EXACT';md.object=cu
 ok=apply(o,md);bpy.data.objects.remove(cu,do_unlink=True);return ok
def ring(n,p,axis,ri,ro,h,c,m=collar,code='',source=''):
 u,v,a=basis(axis);p=Vector(p);N=48;vs=[]
 for z,r in [(-h/2,ro),(h/2,ro),(h/2,ri),(-h/2,ri)]:
  for j in range(N):q=j*2*pi/N;vs.append(tuple(p+a*z+r*(u*cos(q)+v*sin(q))))
 fs=[(k*N+j,k*N+(j+1)%N,((k+1)%4)*N+(j+1)%N,((k+1)%4)*N+j) for k in range(4) for j in range(N)]
 return mesh(n,vs,fs,c,m,code,source)
def prism(poly,origin,u,v,t):
 o=Vector(origin);u=Vector(u);v=Vector(v);a=u.cross(v).normalized();N=len(poly)
 vs=[tuple(o+u*x+v*y+a*h) for h in [-t/2,t/2] for x,y in poly]
 fs=[tuple(range(N-1,-1,-1)),tuple(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]
 return vs,fs
def soften(poly,r=.006,steps=6):
 out=[]
 for i,b in enumerate(poly):
  a,b,c=Vector(poly[i-1]),Vector(b),Vector(poly[(i+1)%len(poly)])
  R=min(r,(a-b).length*.36,(c-b).length*.36)
  u=b+(a-b).normalized()*R;v=b+(c-b).normalized()*R
  for j in range(steps):
   t=j/(steps-1);out.append(tuple(u*(1-t)**2+2*b*t*(1-t)+v*t*t))
 return out
def plate(n,poly,p,u,v,t,c,m=press,code='',src='',holes=()):
 if any(k in n for k in ['folded cheek','body mount pressed flange','stabilizer |','lateral-rod cheek','I inner','I outer','engine pedestal','engine mounting','Saddle return','line/accessory','rear perch extension','bump stop base']):poly=soften(poly,.010)
 vs,fs=prism(poly,p,u,v,t);o=mesh(n,vs,fs,c,m,code,src,thick=t);cut(o,list(holes));return o
def tube(n,pts,r,c,m=seam,code='',src=''):
 vs=[];fs=[];N=12;pts=[Vector(x) for x in pts]
 for i,p in enumerate(pts):
  tangent=pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)];u,v,_=basis(tangent)
  vs.extend(tuple(p+r*(u*cos(j*2*pi/N)+v*sin(j*2*pi/N))) for j in range(N))
 for k in range(len(pts)-1):
  for j in range(N):fs.append((k*N+j,k*N+(j+1)%N,(k+1)*N+(j+1)%N,(k+1)*N+j))
 fs.extend([tuple(range(N-1,-1,-1)),tuple((len(pts)-1)*N+j for j in range(N))]);return mesh(n,vs,fs,c,m,code,src)
def sec(y):
 i=max(0,min(len(st)-2,bisect.bisect_right(ys,y)-1));a,b=st[i:i+2];t=(y-a['y'])/(b['y']-a['y'])
 return [a[k]*(1-t)+b[k]*t for k in ['x_outer','x_inner','z_top','z_bottom']]
def rr(w,h,r):
 r=min(r,w/2-.0001,h/2-.0001);out=[]
 for cx,cz,a in [(w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)]:
  for j in range(6):
   q=(a+j*90/5)*pi/180;out.append((cx+r*cos(q),cz+r*sin(q)))
 return out
def hollow(n,stations,along,c,m,code,src,t=.0035,r=.007):
 vs=[];N=24
 for a,b,z,w,h in stations:
  for i in [0,1]:
   for u,v in rr(w-2*t*i,h-2*t*i,max(.001,r-t*i)):vs.append((b+u,a,z+v) if along=='Y' else (a,b+u,z+v))
 fs=[]
 for k in range(len(stations)-1):
  for layer in range(2):
   for j in range(N):
    a=k*2*N+layer*N+j;b=k*2*N+layer*N+(j+1)%N;fs.append((a,b,b+2*N,a+2*N))
 for k in [0,len(stations)-1]:
  for j in range(N):a=k*2*N+j;b=k*2*N+(j+1)%N;fs.append((a,b,b+N,a+N))
 return mesh(n,vs,fs,c,m,code,src,thick=t)
def clear(o,p,a,reach):
 p=Vector(p);a=Vector(a).normalized();return not o.ray_cast(p+a*reach,-a,distance=2*reach)[0]
def capsule(half,r):
 return [(half+r*cos(-pi/2+j*pi/12),r*sin(-pi/2+j*pi/12)) for j in range(13)]+[(-half+r*cos(pi/2+j*pi/12),r*sin(pi/2+j*pi/12)) for j in range(13)]
for side,s in [('LH',1),('RH',-1)]:
 loft=[(a['y'],s*(a['x_outer']+a['x_inner'])/2,(a['z_top']+a['z_bottom'])/2,a['x_outer']-a['x_inner'],a['z_top']-a['z_bottom']) for a in st]
 o=hollow(side+' pressed box rail',loft,'Y',RA,steel,'51111/51121','p351 calibrated plan/side trace; ann 01,05,10,11')
 accepted=[];cs=[]
 for h in [h for h in S['rail_holes'] if h['side']==side]:
  y=h['y_m'];xo,xi,zt,zb=sec(y);d=h['diameter_mm']/1000;sl=max(0,(h['length_mm'] or h['diameter_mm'])/1000-d);face=h['face'];z=h['z_m']
  if face in ('top','bottom'):p=(s*(xo+xi)/2,y,zt if face=='top' else zb);a=Z;valid=d<xo-xi-.016
  else:p=(s*(xo if face=='outer' else xi),y,z);a=X;valid=zb+d/2+.007<z<zt-d/2-.007
  if not valid or any((Vector(p)-Vector(q)).length<(d+dd)/2+max(sl,ss)/2+.003 and face==ff for q,dd,ss,ff,_,_ in accepted):
   rail_results.append({**h,'status':'excluded - edge or overlapping aperture'});continue
  accepted.append((p,d,sl,face,a,h));cs.append(bore(p,a,d,.027,sl,Y))
 ok=cut(o,cs);print(side,'rail apertures',len(cs),'boolean',ok,flush=True)
 for p,d,sl,face,a,h in accepted:rail_results.append({**h,'status':'open verified' if ok and clear(o,p,a,.010) else 'not verified','center_xyz_m':list(p)})
 for face,k in [('upper','z_top'),('lower','z_bottom')]:
  pts=[(s*(a['x_outer']+a['x_inner'])/2,a['y'],a[k]) for a in st[::3]]
  tube(side+' '+face+' seam',pts,.0016,RA,seam,'51111/51121','visible rail seam ann 05,07,09,11')
cross=S['crossmembers']
joint_checks=[]; formed_apertures=[]
def blend01(t):t=max(0,min(1,t));return t*t*(3-2*t)
def fit_end_vertex(x,y,z,w,zlo,zhi,run=.11,margin=.009):
 s=1 if x>0 else -1;u=abs(x);t=blend01((u-(w-run))/run)
 if t<=0:return (x,y,z)
 xo,xi,zt,zb=sec(y)
 # 2.6 mm nominal engagement into the 3.5 mm rail skin, stay below/above the rounded corners.
 nx=x+s*t*((xi+.0026)-w)
 nz=(zb+margin)+(zt-zb-2*margin)*(z-zlo)/(zhi-zlo)
 return (nx,y,z*(1-t)+nz*t)
def fit_member(o,w,zlo,zhi,ends=True,run=.11):
 for v in o.data.vertices:
  x,y,z=v.co;v.co=fit_end_vertex(x,y,z,w,zlo,zhi,run)
 o.data.update();o['end_fit']='Cope to local inner rail face and top/bottom radii; approx 2.6 mm nominal skin overlap'
 return o
def cm(n,y,d,h,z,code,src,top=(),side=(),widen=.035,fit=False):
 xo,xi,zt,zb=sec(y);w=xi+.008
 stations=[(-w,y,z+.012,d+widen,h),(-w+.025,y,z+.010,d+widen*.90,h),(-w+.055,y,z+.006,d+widen*.7,h),(-w+.15,y,z,d,h),(0,y,z,d,h),(w-.15,y,z,d,h),(w-.055,y,z+.006,d+widen*.7,h),(w-.025,y,z+.010,d+widen*.90,h),(w,y,z+.012,d+widen,h)]
 o=hollow(n,stations,'X',CR,press,code,src)
 if fit:
  fit_member(o,w,z+.012-h/2,z+.012+h/2)
  for sd in [-1,1]:joint_checks.append((o.name,'LH pressed box rail' if sd==1 else 'RH pressed box rail','coped crossmember end'))
 cs=[bore((x,y,z+h/2),Z,dia,.032) for x,dia in top]
 for x,dia in side:cs.extend(bore((x,y+s*d/2,z),Y,dia,.055) for s in [-1,1])
 cut(o,cs);return o
y=cross[0]['y_m'];xo,xi,zt,zb=sec(y)
cm('51201A | Front No.1 stamped crossmember',y,.102,.092,(zt+zb)/2,'51201A','ann 10; p351',[(-.26,.021),(-.13,.012),(-.04,.009),(.04,.012),(.13,.009),(.26,.021)],[(-.24,.035),(-.07,.039),(.08,.04),(.24,.035)])
for s in [-1,1]:
 x=s*xi;poly=[(-.11,-.04),(.05,-.09),(.08,-.04),(.025,.10),(-.025,.11),(-.11,.045)]
 plate(f'Front member pressed end gusset {s}',poly,(x,y,zt),(s,0,0),Y,.004,CR,press,'51321B','ann 10 triangular plates',[bore((x+s*.006,y-.04,zt),Z,.018),bore((x-s*.043,y+.027,zt),Z,.018)])
y=cross[1]['y_m'];xo,xi,zt,zb=sec(y)
# 51547 brace made after its actual bracket exists.
y=cross[3]['y_m'];xo,xi,zt,zb=sec(y)
cm('51205 | No.4 upper-link crossmember',y,.106,.121,(zt+zb)/2,'51205','ann 03,08; p351/EPC',[],[(x,.042) for x in [-.40,-.31,-.12,0,.12,.31,.40]],.025,True)
y=cross[4]['y_m'];xo,xi,zt,zb=sec(y);z=zt-.051;w=xi+.006
xs=[-w,-w+.025,-w+.06,-w+.13,-.30,0,.30,w-.13,w-.06,w-.025,w]
def no5_d(x):return .042+.013*blend01((abs(x)-(w-.13))/.13)
def no5_shape(x,dy,dz):
 # Lower channel & upper cover share the exact same formed rail-end surface.
 return fit_end_vertex(x,y+dy,z+dz,w,z-.047,z+.048,.13,.009)
v=[];f=[]
for i,x in enumerate(xs):
 d=no5_d(x)
 for a,b in [(-d,.047),(-d,-.036),(-d+.015,-.047),(d-.015,-.047),(d,-.036),(d,.047)]:v.append(no5_shape(x,a,b))
 if i:
  for j in range(5):f.append(((i-1)*6+j,i*6+j,i*6+j+1,(i-1)*6+j+1))
o=sheet('51252A | No.5 lower formed channel',v,f,CR,press,.0035,'51252A','ann 06,08; coped directly to local rail web')
for side in ['LH','RH']:joint_checks.append((o.name,side+' pressed box rail','coped No.5 lower channel'))
v=[];f=[]
for i,x in enumerate(xs):
 d=no5_d(x)
 for frac in [-1,0,1]:v.append(no5_shape(x,d*frac,.048))
 if i:
  for j in range(2):f.append(((i-1)*3+j,i*3+j,i*3+j+1,(i-1)*3+j+1))
o=sheet('51205C | No.5 perforated cover',v,f,CR,press,.0035,'51205C','ann 06,08 formed closure follows No.5 lower channel')
cut(o,[bore((x,y,z+.048),Z,.031 if k%2 else .020,.06) for k,x in enumerate([-.43,-.34,-.25,-.16,-.08,0,.08,.16,.25,.34,.43]) if abs(x)<w-.025])
for side in ['LH','RH']:joint_checks.append((o.name,side+' pressed box rail','coped closure panel'))
y=cross[5]['y_m'];xo,xi,zt,zb=sec(y);w=xi+.012;zc=zt-.075
v=[];f=[];pr=[(-.098,-.014),(-.087,0),(-.075,.006),(-.062,-.018),(-.049,-.021),(-.033,.002),(0,.006),(.033,.002),(.049,-.021),(.062,-.018),(.075,.006),(.087,0),(.098,-.014)]
for i,x in enumerate([-w,-w+.025,-w+.08,-.20,-.12,-.085,0,.085,.12,.20,w-.08,w-.025,w]):
 rise=.046*max(0,1-abs(x)/.18)
 for yy,zz in pr:v.append((x,y+yy,zc+zz+rise))
 if i:
  for j in range(len(pr)-1):k=i*len(pr)+j;f.append((k-len(pr),k,k+1,k+1-len(pr)))
v=[(x+(1 if x>0 else -1)*blend01((abs(x)-(w-.08))/.08)*(sec(yy)[1]+.0026-w),yy,zz) for x,yy,zz in v]
o=sheet('51949A | Spare winch corrugated pressing',v,f,CR,press,.0035,'51949A','ann 06,07,08 twin ribs and raised pad')
for sd in ['LH','RH']:joint_checks.append((o.name,sd+' pressed box rail','coped spare winch pressing'))
cut(o,[bore((x,y+dy,zc+.044),Z,.009,.060) for x in [-.032,.032] for dy in [-.023,.023]])
y2=2.035;xo,xi,zt,zb=sec(y2);w=xi


src='Toyota 510392-A 51291 and frame plan p351. Estimated section, sweep and brace geometry'
zc=.296813
stations=[(x,2.244-.023*blend01((abs(x)-.40)/.19),zc,.078,.120) for x in [-.593,-.57,-.54,-.51,-.48,-.45,-.40,0,.40,.45,.48,.51,.54,.57,.593]]
tie=hollow('51291 | Rear tie crossmember',stations,'X',CR,steel,'51291',src)
cut(tie,[bore((x,2.244,zc),Y,.059,.18) for x in [-.39,-.275,.275,.39]]+[bore((x,2.24,zc),Z,.014,.2) for x in [-.36,-.17,.17,.36]])
for s,side in [(1,'LH'),(-1,'RH')]:
 end=plate(side+' rear end return',[(-.036,-.058),(.036,-.058),(.036,.058),(-.036,.058)],(s*.592,2.221,zc),Y,Z,.004,CR,press,'51291',src)
 brace=hollow(side+' rear diagonal brace',[(s*u,y,zc-.024,.056,.056) for u,y in [(.19,2.21),(.535,2.039)]],'X',CR,press,'51291',src)
 joint_checks.extend([(tie.name,end.name,'end return'),(tie.name,side+' pressed box rail','rail end'),(tie.name,brace.name,'brace inner'),(brace.name,side+' pressed box rail','brace outer')])
# Rev04: rear bodywork support saddles and their four return flanges omitted at user request.
# Detailed bolt-in transmission member added after accessory brackets.
HP={h['point_id']:h for h in S['hardpoints']}
def hp_mark(h):
 o=bpy.data.objects.new(h['point_id']+' | '+h['function'],None);DA.objects.link(o);o.empty_display_type='SPHERE';o.empty_display_size=.014;o.location=h['native'];o['nominal_hole_diameter_mm']=h['diameter']*1000
for h in HP.values():hp_mark(h)
bl={**HP['B'],'point_id':'B_LHD','side':'LH','native':[.316,*HP['B']['native'][1:]]};hp_mark(bl)
def record(h,o,a):
 p=h['native'];primary[h['point_id']]=(o,p,a,h['diameter']);o['factory_reference_point']=h['point_id'];o['bore_center_native_m']=p;o['bore_diameter_mm']=h['diameter']*1000
for h in HP.values():
 k=h['point_id'].upper()
 if k not in 'ADFHKL':continue
 x,y,z=h['native'];s=1 if x>0 else -1;side=h['side'];d=h['diameter'];xo,xi,zt,zb=sec(y)
 code={'A':'51721B','D':'51703/51704','F':'51705A','H':'51707C','K':'51745A/51746A','L':'51763A/51764B'}[k]
 ax=(s,0,0);base=s*xo if k!='K' else s*xi;src='p351 exact bore; ann 05,06,08,10,11'
 if k in 'AL':
  poly=[(b,a) for a,b in capsule(.035,.044)];holes=[bore((x,y+yy,z),Z,.0095) for yy in [-.064,.064]]
 else:
  b=(base-x)*s
  back=min(b-.012,-.045);neck=back*.48
  poly=[(back,-.059),(neck,-.045),(.025,-.032),(.036,-.016),(.036,.016),(.025,.032),(neck,.045),(back,.059)]
  if k=='K':poly=[(-.036,-.026),(-.025,-.04),(.045,-.05),(b,-.06),(b,.06),(.045,.05),(-.025,.04),(-.036,.026)]
  holes=[bore((x-s*.075,y,z),Z,.022)] if k=='D' else []
 holes.append(bore((x,y,z),Z,d,.04))
 o=plate(f'{h["point_id"]} {side} body mount pressed flange',poly,(x,y,z-.0015),ax,Y,.003,BM,press,code,src,holes);record(h,o,Z)
 annular_lip=ring(f'{h["point_id"]} rolled aperture lip',(x,y,z+.002),Z,d/2,d/2+.006,.005,BM,collar,code,src)
 md=annular_lip.modifiers.new('Rounded lip','BEVEL');md.width=.0016;md.segments=5;md.limit_method='ANGLE';md.angle_limit=.5;apply(annular_lip,md)
 bx=base-x;outer=(1 if bx>0 else -1)*.024
 bx=base-x
 for sy in [-1,1]:
  # Curved lower edge with broad vertical root, twin load webs straddling the bolt.
  dy=sy*(.037 if k in 'AL' else .026)
  root=(sec(y+dy)[1 if k=='K' else 0]*s-x)
  sign=math.copysign(1,root);length=abs(root)+.001
  depth=.052 if h["point_id"]=="K" else min(.098,z-sec(y+dy)[3]-.015)
  end=-.012 if k not in 'AL' else -.016
  pol=[(root+sign*.001,-.002),(sign*end,-.002),(sign*end,-.012)]
  for i in range(1,25):
   q=i*pi/48
   pol.append((sign*(end+(length-end)*sin(q)),-.012-(depth-.012)*(1-cos(q))))
  web=plate(h['point_id']+' curved body web '+str(sy),pol,(x,y+dy,z),X,Z,.0035,BM,press,code,src,[bore((x+root*.76,y+dy,z-.026),Y,.018)] if k=='D' else [])
  joint_checks.extend([(web.name,o.name,'pad underside'),(web.name,side+' pressed box rail','curved web root')])









from mathutils.geometry import delaunay_2d_cdt
def form_cheek(n,pol,xx,y,z,s,delta,kind,code,src,holes,j):
 # Radius the perimeter corners in the developed stamping; leave factory hole plane unchanged.
 rounded=[]
 for i,q in enumerate(pol):
  a=Vector(pol[i-1]);b=Vector(q);c=Vector(pol[(i+1)%len(pol)])
  r=min(.008,(a-b).length*.32,(c-b).length*.32);u=b+(a-b).normalized()*r;v=b+(c-b).normalized()*r
  for jj in range(6):
   t=jj/5;rounded.append(tuple((1-t)**2*u+2*(1-t)*t*b+t*t*v))
 pol=rounded
 ctr=(sum(q[0] for q in pol)/len(pol),sum(q[1] for q in pol)/len(pol))
 inset=[(ctr[0]+.84*(u-ctr[0]),ctr[1]+.84*(v-ctr[1])) for u,v in pol]
 N=len(pol);pts=pol+inset;offset=[0]*N+[0]*N;tri=None;ins=None
 E=[(i,(i+1)%N) for i in range(N)]+[(N+i,N+(i+1)%N) for i in range(N)]
 if kind=='G' and j==0:
  tri=[(-.096,delta*.70),(-.026,delta*.82),(-.018,delta*.40)]
  # Smooth corners on the recessed triangular emboss observed on the inner bowl.
  corners=tri[:];tr=[]
  for k,b0 in enumerate(tri):
   a0=Vector(tri[k-1]);b0=Vector(b0);c0=Vector(tri[(k+1)%3]);u=b0+(a0-b0).normalized()*.008;v=b0+(c0-b0).normalized()*.008
   for kk in range(7):
    t=kk/6;tr.append(tuple((1-t)**2*u+2*(1-t)*t*b0+t*t*v))
  tri=tr
  cx=sum(q[0] for q in tri)/len(tri);cy=sum(q[1] for q in tri)/len(tri)
  ins=[(cx+.48*(u-cx),cy+.48*(v-cy)) for u,v in tri];m=len(pts)
  # Sample the emboss on the same grid as the draw, avoiding long constrained diagonals.
 for q in [(0,0),(-.023,0),(.023,0),(0,.023),(0,-.023)]:
  pts.append(q);offset.append(0)
 # Densify the stamping in its developed YZ plane: smooth curved root rather than a few long facets.
 def inside(q,poly):
  inside=False;qx,qy=q
  for a,b in zip(poly,poly[1:]+poly[:1]):
   if (a[1]>qy)!=(b[1]>qy) and qx<(b[0]-a[0])*(qy-a[1])/(b[1]-a[1])+a[0]:inside=not inside
  return inside
 def segdist(q,a,b):
  q,a,b=Vector(q),Vector(a),Vector(b);d=b-a
  u=max(0,min(1,(q-a).dot(d)/max(1e-10,d.length_squared)))
  return (q-(a+d*u)).length
 def boundary(q,poly):return min(segdist(q,a,b) for a,b in zip(poly,poly[1:]+poly[:1]))
 holeloops=[]
 for cv,cf in holes:
  Ncut=len(cv)//2
  cy=sum(q[1] for q in cv[:Ncut])/Ncut-y;cz=sum(q[2] for q in cv[:Ncut])/Ncut-z
  rad=sum(math.hypot(q[1]-y-cy,q[2]-z-cz) for q in cv[:Ncut])/Ncut
  hp=[(cy+rad*cos(k*2*pi/48),cz+rad*sin(k*2*pi/48)) for k in range(48)]
  m=len(pts);pts+=hp;offset += [0]*len(hp);E += [(m+i,m+(i+1)%len(hp)) for i in range(len(hp))]
  holeloops.append(hp)
 edges=[(pts[a],pts[b]) for a,b in E]
 fixedpts=list(pts)
 for iu in range(math.floor(min(q[0] for q in pol)/.005),math.ceil(max(q[0] for q in pol)/.005)+1):
  for iv in range(math.floor(min(q[1] for q in pol)/.005),math.ceil(max(q[1] for q in pol)/.005)+1):
   q=(iu*.005,iv*.005)
   if not inside(q,pol) or any(inside(q,hp) for hp in holeloops) or min(segdist(q,a,b) for a,b in edges)<.0017 or any((Vector(q)-Vector(r)).length<.0017 for r in fixedpts):continue
   pts.append(q);offset.append(0)
 V,E2,F,orig,_,_=delaunay_2d_cdt([Vector(q) for q in pts],E,[list(range(N-1,-1,-1))],1,1e-7)
 # Continuous formed surface: bowed root connects to actual rail skin and the lower pivot face is planar.
 def formed(dy,dz):
  xo,xi,zt,zb=sec(y+dy)
  target=s*(xo+.0005 if j else xi-.0005)
  root=delta-.006
  start=.031 if kind=='E' else (.012 if j else .060)
  wz=blend01((dz-start)/max(.022,root-start))
  if not j or kind=='E':
   # Continuous drawn side walls with gently radiused corners.
   left=(-dy-(.060 if kind=='E' else .072))/.043
   right=(dy-(.068 if kind=='E' else .039))/.038
   edge=blend01(max(left,right))
   wz=1-(1-wz)*(1-edge*blend01((dz-.022)/.067))
  off=0
  if tri:
   # Rounded triangular draw using a smooth minimum of signed edge distances.
   ds=[]
   for (a,b),(c,d) in zip(corners,corners[1:]+corners[:1]):
    ds.append(((d-b)*(dy-a)-(c-a)*(dz-b))/math.hypot(c-a,d-b))
   dist=-.0025*math.log(sum(math.exp(-e/.0025) for e in ds))
   off=.006*blend01((dist+.003)/.016)
  # Preserve bore and shallow formed boss; beyond the boss blend toward the rail root.
  rad=math.hypot(dy,dz);guard=blend01((rad-.016)/.018)
  boss=(1-blend01((rad-.015)/.021))*.003*(1 if j else -1)*s
  # Boss is at the nominal factory bore plane. Move the surrounding formed face rather than datum.
  bow=(target-xx)*wz*guard+s*off
  return (xx+bow-boss*blend01((rad-.012)/.009),y+dy,z+dz)
 v=[formed(q.x,q.y) for q in V]
 # Drop triangulated faces inside the hole loops. Create a closed double-wall sheet
 # by extruding in X (effective formed gauge is estimated). The aperture remains exactly circular in YZ.
 keep=[]
 for face in F:
  mid=(sum(V[k].x for k in face)/len(face),sum(V[k].y for k in face)/len(face))
  if inside(mid,pol) and not any(inside(mid,hp) for hp in holeloops):keep.append(tuple(face))
 used=sorted(set(k for face in keep for k in face));remap={old:i for i,old in enumerate(used)}
 v=[v[k] for k in used];faces=[tuple(remap[k] for k in face) for face in keep];M=len(v);gauge=.0045
 # Local surface normal offset at each developed node, with a flat pivot land.
 def localnormal(pt):
  _,yy,zz=pt;u=yy-y;w=zz-z;h=.003
  if math.hypot(u,w)<.013:return Vector(X)
  du=Vector(formed(u+h,w))-Vector(formed(u-h,w));dw=Vector(formed(u,w+h))-Vector(formed(u,w-h))
  return du.cross(dw).normalized()
 ns=[localnormal(q) for q in v]
 vv=[tuple(Vector(pt)+n*t) for t in [-gauge/2,gauge/2] for pt,n in zip(v,ns)]
 ff=faces+[tuple(M+k for k in reversed(face)) for face in faces]
 counts={}
 for face in faces:
  for a,b in zip(face,face[1:]+face[:1]):
   key=tuple(sorted((a,b)));counts[key]=counts.get(key,0)+1
 for (a,b),ct in counts.items():
  if ct==1:ff.append((a,b,b+M,a+M))
 ob=mesh(n,vv,ff,SU,press,code,src,thick=gauge)
 # Smooth surfaces, with actual aperture edge walls kept flat.
 for face in ob.data.polygons:face.use_smooth=face.index<2*len(faces)
 ob['root_interface']='formed upper root fitted onto rail web with nominal skin engagement; bushing bore fixed'
 for hp in holeloops:
  cy=sum(u for u,v in hp)/len(hp)+y;cz=sum(v for u,v in hp)/len(hp)+z
  formed_apertures.append(dict(part=ob.name,y_mm=cy*1000,z_mm=cz*1000,center_ray_clear=clear(ob,(xx,cy,cz),X,.18)))
 if kind=='G':
  # Lower control arm opens rearward. Each pressed cheek returns around the forward nose, meeting at a welded center seam.
  # Use sampled forwardmost perimeter at each height; fold from the cheek into the center plane with a rounded transition.
  vs=[];fs=[];prev=None
  for iz in range(15):
   dz=(-.021)+(delta-.014+.021)*iz/14
   hits=[]
   for a,b in zip(pol,pol[1:]+pol[:1]):
    if (a[1]<=dz<b[1]) or (b[1]<=dz<a[1]):hits.append(a[0]+(b[0]-a[0])*(dz-a[1])/(b[1]-a[1]))
   if not hits:continue
   dy=min(hits)+.0015;ax,ay,az=formed(dy,dz)
   xo,xi,zt,zb=sec(ay)
   # Merge the two longitudinal half-shells around the front face; the seam moves with the rail and remains ahead of pivot.
   span=.075;mid=xx+s*(span/2 if j==0 else -span/2)
   blend=blend01((dz-.020)/max(.025,(zb-z+.025)-.020));mid=mid*(1-blend)+s*(xi+xo)/2*blend
   # Stop at the center with a small overlap representing the seam, not a weld specification.
   end=mid+s*(.002 if j==0 else -.002)
   n0=len(vs)
   for t in (0,.14,.32,.56,.80,1):
    vs.append((ax+(end-ax)*t,ay-.006*math.sin(t*pi/2),az))
   if prev is not None:
    for k in range(5):fs.append((prev+k,n0+k,n0+k+1,prev+k+1))
   prev=n0
  if fs:
   flange=sheet(n+' | integral forward return',vs,fs,SU,press,.0045,code,src+'; installed underside photos 235215518/235329703 (formed return feature of same pressing)')
   for face in flange.data.polygons:face.use_smooth=True
   flange['physical_part_note']='Return flange of adjacent stamped cheek; modeled as separate surface feature for editable inspection.'
   joint_checks.append((flange.name,ob.name,'formed front return connects to cheek'))
 return ob
def link(h,kind,span,src):
 x,y,z=h['native'];s=1 if x>0 else -1;d=h['diameter'];xo,xi,zt,zb=sec(y)
 code={'E':'51518A','G':'51508C/51509C','I':'51205 upper link hanger'}[kind];w={'E':.098,'G':.111,'I':.063}[kind]
 for j in [0,1]:
  xx=x+s*span*j
  if kind=='I':
   # Hanger root wraps around front lower edge of No.4 crossmember.
   beam_y=cross[3]['y_m'];beam_z=sum(sec(beam_y)[2:])/2;top=beam_z+.027;delta=top-z
   pol=[(-.030,delta),(.055,delta),(.080,delta-.024),(.070,.015),(.036,-.035),(.014,-.041),(-.018,-.041),(-.037,-.026),(-.051,.015)]
   o=plate(f'{h["point_id"]} I {"outer" if j else "inner"} pressed cheek',pol,(xx,y,z),Y,Z,.0045,SU,press,code,src,[bore((xx,y,z),X,d,.05)])
   joint_checks.append((o.name,'51205 | No.4 upper-link crossmember','hanger overlaps front web'))
  else:
   if kind=='E':
    # OEM stock mount visible above Man-A-Fre drop brackets. Aperture pair and upper wall shape also verified against stripped frame refs 07/09/12.
    delta=.137 if j else .142
    pol=[(-.107,delta-.064),(-.091,delta-.045),(-.067,delta-.005),(-.025,delta+.004),(.052,delta+.002),(.082,delta-.012),(.097,delta-.039),(.099,delta-.066),(.115,delta-.071),(.092,.038),(.046,-.019),(.021,-.032),(-.019,-.035),(-.043,-.027),(-.083,.012),(-.114,.043)]
    holes=[bore((xx,y,z),X,d,.05),bore((xx,y-.017,z+.082),X,.030,.19),bore((xx,y+.041,z+.082),X,.031,.19)]
   elif j:
    delta=zb+.012-z
    pol=[(-.144,delta-.006),(-.117,delta+.005),(.064,delta+.005),(.101,delta-.003),(.084,.036),(.051,.006),(.026,-.028),(.012,-.035),(-.020,-.035),(-.048,-.020),(-.091,.006),(-.122,.036)]
    holes=[bore((xx,y,z),X,d,.05),bore((xx,y-.064,z+.047),X,.013,.19),bore((xx,y+.048,z+.048),X,.013,.19)]
   else:
    delta=zt-.028-z
    pol=[(-.146,delta-.064),(-.128,delta-.034),(-.105,delta-.008),(-.072,delta+.001),(.043,delta+.004),(.066,delta-.006),(.080,delta-.026),(.082,.072),(.059,.028),(.030,-.025),(.012,-.039),(-.020,-.039),(-.046,-.026),(-.095,.017),(-.137,.067)]
    holes=[bore((xx,y,z),X,d,.05),bore((xx,y+.018,z+delta*.49),X,.017,.19),bore((xx,y+.018,z+delta*.79),X,.016,.19)]
   name=f'{h["point_id"]} {kind} {"outer" if j else "inner"} pressed cheek'
   o=form_cheek(name,pol,xx,y,z,s,delta,kind,code,src+'; Rev05 installed photos, OEM only',holes,j)
   joint_checks.append((o.name,('LH' if s==1 else 'RH')+' pressed box rail','formed cheek weld root'))
  if not j:record(h,o,X)
  ring(f'{h["point_id"]} {"outer" if j else "inner"} pivot reinforcement',(xx,y,z),X,d/2,d/2+(.006 if kind in 'EG' else .008),(.006 if kind in 'EG' else .010),SU,collar,code,src)
 if kind=='I':
  # Rounded pressed bridge over the front face and lower flange of the crossmember.
  beam_y=cross[3]['y_m'];beam_z=sum(sec(beam_y)[2:])/2;by=beam_y-.053
  v=[];f=[]
  for a in [x-s*.009,x,x+s*span*.5,x+s*span,x+s*(span+.009)]:
   for yy,zz in [(by-.001,beam_z+.03),(by-.002,beam_z-.037),(by+.001,beam_z-.053),(by+.012,beam_z-.060),(beam_y+.018,beam_z-.060)]:
    v.append((a,yy,zz))
  for i in range(4):
   for j in range(4):f.append((i*5+j,i*5+j+1,(i+1)*5+j+1,(i+1)*5+j))
  o=sheet(f'{h["point_id"]} upper-link formed beam saddle',v,f,SU,press,.0045,code,'ann 03,08; welded wrap around No.4 front/lower face')
  joint_checks.append((o.name,'51205 | No.4 upper-link crossmember','formed hanger saddle'))
for h in HP.values():
 k=h['point_id'].upper()
 if k in 'EGI':link(h,k,{'E':.073,'G':.075,'I':.057}[k],{'E':'ann 01,05,11; radius arm','G':'ann 01,09; lower-link bowl','I':'ann 03,08 upper-link mount'}[k])
def panhard(h,rear):
 x,y,z=h['native'];s=1 if x>0 else -1;d=h['diameter'];code='51502B' if rear else '51547';xo,xi,zt,zb=sec(y);top=zt-(.065 if rear else .016);delta=top-z
 for j in [0,1]:
  yy=y+(.058 if rear else -.056)*j
  if rear:
   pol=[(-.245,delta-.018),(-.235,delta+.008),(-.075,delta+.018),(.006,delta+.006),(.019,delta-.025),(.035,.005),(.022,-.025),(-.015,-.030),(-.070,.025),(-.160,.085)]
   holes=[bore((x,yy,z),Y,d,.04),bore((x-s*.139,yy,z+.135),Y,.018),prism([(-.105,.076),(-.033,.055),(-.052,.129),(-.114,.129)],(x,yy,z),(s,0,0),Z,.035)]
  else:
   pol=[(-.069,delta-.028),(-.055,delta+.008),(.047,delta+.008),(.054,.054),(.030,-.019),(.006,-.032),(-.023,-.029),(-.050,.036)]
   holes=[bore((x,yy,z),Y,d,.04),bore((x-s*.025,yy,z+.07),Y,.018)]
  o=plate(f'{h["point_id"]} {"rear" if rear else "front"} lateral-rod cheek {j}',pol,(x,yy,z),(s,0,0),Z,.0045,SU,press,code,'ann 02,03 triangular opening' if rear else 'ann 04,10 LHD brace',holes)
  if j==0:record(h,o,Y)
  ring(f'{h["point_id"]} lateral pivot reinforcement {j}',(x,yy,z),Y,d/2,d/2+.007,.009,SU,collar,code,'photo-based reinforcement')
 plate(f'{h["point_id"]} lateral support weld flange',[(-.15 if rear else -.05,-.035),(.012 if rear else .035,-.035),(.012 if rear else .035,.035),(-.15 if rear else -.05,.035)],(x,y+(.029 if rear else -.028),top),(s,0,0),Y,.0045,SU,press,code,'ann 02,04,10')
panhard(bl,False);panhard(HP['J'],True)
# Front lateral-control-arm bracket inner return wall between the two stamped bracket cheeks.
# It follows the inboard sloping edge and provides the actual brace landing.
x,y,z=bl['native'];xo,xi,zt,zb=sec(y);delta=zt-.016-z
edge=[(-.069,delta-.028),(-.050,.036),(-.023,-.029)]
v=[];f=[]
for dx,dz in edge:
 for yy in [y-.056-.001,y+.001]:v.append((x+dx,yy,z+dz))
for i in range(len(edge)-1):f.append((2*i,2*i+1,2*i+3,2*i+2))
o=sheet('B_LHD | Front lateral bracket formed inboard return',v,f,SU,press,.0045,'51547','ann 04,10 and user Rev04: brace landing near lower clevis')
joint_checks.append((o.name,'B_LHD front lateral-rod cheek 0','bracket return to rear cheek'))
joint_checks.append((o.name,'B_LHD front lateral-rod cheek 1','bracket return to forward cheek'))
# 12.7 mm wall confirmed, 34 mm OD retained as photo estimate. Angle in XZ from
# underside RH frame to lower portion of LH lateral bracket. The welded ends overlap the model skin.
yb=y-.028;ro=.017;wall=.0127;xo,xi,zt,zb=sec(yb)
a=Vector((-(xo+xi)/2-.006,yb,zb-.009))
# lower-bracket landing on return, well above pivot bore
zz=z+.052; frac=(.052-.036)/(delta-.028-.036);xx=x+(-.050+(-.069+.050)*frac)
b=Vector((xx+.003,yb,zz))
axis=b-a;ob=ring('51547 | Diagonal front lateral-control-arm support tube',(a+b)/2,axis,ro-wall,ro,axis.length,CR,press,'51547','User Rev04: 1/2 in wall; diameter photo estimate; welded RH underside to LH lower lateral bracket')
ob['wall_thickness_mm_user_confirmed']=wall*1000;ob['outside_diameter_mm_estimated']=ro*2000;ob['axis_endpoints_mm']=[list(a*1000),list(b*1000)] if False else str([list(a*1000),list(b*1000)])
joint_checks += [(ob.name,'RH pressed box rail','tube upper end at underside'),(ob.name,o.name,'tube lower end on bracket return')]
for sign in [-1,1]:
 pts=[]
 for t in [0,.25,.5,.75,1]:
  px=a.x+( -xi-a.x)*t
  c=a+(b-a)*((px-a.x)/(b.x-a.x));zb2=sec(c.y)[3]
  off=math.sqrt(max(.000005,ro*ro-(zb2-c.z)**2))
  pts.append((px,c.y+sign*off,zb2-.001))
 tube(f'51547 underside weld bead {sign}',pts,.0015,CR,seam,'51547','User Rev04 underside welded interface; visible nominal bead, not weld specification')

# Preserve verified lateral pivot bore and check the root weld interfaces.
for key,rail in [('B_LHD','LH pressed box rail'),('J','RH pressed box rail')]:
 for j in [0,1]:
  name=key+(' front' if key=='B_LHD' else ' rear')+' lateral-rod cheek '+str(j)
  joint_checks.append((name,rail,'lateral-control-arm bracket cheek root'))

def annular(n,p,rs,c,code,src,t=.0035):
 x,y,z=p;N=96;vs=[];fs=[];fine=[];gauge=t
 for k,(r0,z0,a0) in enumerate(rs[:-1]):
  r1,z1,a1=rs[k+1];m0=(z1-rs[max(0,k-1)][1])/(r1-rs[max(0,k-1)][0]);m1=(rs[min(k+2,len(rs)-1)][1]-z0)/(rs[min(k+2,len(rs)-1)][0]-r0)
  for j in range(5):
   t=j/5;zv=(2*t**3-3*t**2+1)*z0+(t**3-2*t**2+t)*(r1-r0)*m0+(-2*t**3+3*t**2)*z1+(t**3-t**2)*(r1-r0)*m1
   zv=max(min(z0,z1),min(max(z0,z1),zv));fine.append((r0+t*(r1-r0),zv,a0+t*(a1-a0)))
 fine.append(rs[-1])
 for k,(r,zz,asp) in enumerate(fine):
  for i in range(N):
   a=2*pi*i/N;vs.append((x+r*cos(a),y+r*asp*sin(a),z+zz))
  if k:
   for i in range(N):fs.append(((k-1)*N+i,(k-1)*N+(i+1)%N,k*N+(i+1)%N,k*N+i))
 M=len(vs);ns=[]
 for k in range(len(fine)):
  for i in range(N):
   a=Vector(vs[k*N+(i+1)%N])-Vector(vs[k*N+(i-1)%N])
   b=Vector(vs[min(k+1,len(fine)-1)*N+i])-Vector(vs[max(k-1,0)*N+i])
   normal=b.cross(a).normalized()
   if k==0 and "downstand" not in n:normal=Vector(Z)
   ns.append(normal)
 vv=[tuple(Vector(pt)+n*t) for t in [gauge/2,-gauge/2] for pt,n in zip(vs,ns)]
 ff=fs+[tuple(M+i for i in reversed(face)) for face in fs]
 for i in range(N):
  j=(i+1)%N;ff.append((i,j,M+j,M+i));a=M-N+i;b=M-N+j;ff.append((a,b,b+M,a+M))
 o=mesh(n,vv,ff,c,press,code,src,thick=gauge)
 for face in o.data.polygons:face.use_smooth=True
 return o
tilt=math.radians(S['front_tower_lean_deg'])
axis=(0,sin(tilt),cos(tilt))
def lean(obj,y0,z0,foot=False):
 for v in obj.data.vertices:
  y1,z1=v.co.y-y0,v.co.z-z0
  a=blend01((v.co.z-.367)/.145) if foot else 1
  v.co.y=y0+y1*cos(tilt)+z1*sin(tilt)
  v.co.z=z0+z1+a*(z1*(cos(tilt)-1)-y1*sin(tilt))
 obj.data.update()
for a in S['spring_seats']:
 first=len(parts)
 x,y,z=a['center_m'];s=1 if x>0 else -1;side=a['side'];code=a['id'];rear=a['axle']=='rear'
 if rear:
  src='ann 06,07,08 large bore drawn dome and saddle wings'
  o=annular(side+' rear deep-drawn spring seat',a['center_m'],[(.051,0,1),(.056,0,1),(.065,0,1),(.091,0,1),(.098,-.002,1),(.104,-.012,1),(.114,-.036,1),(.128,-.061,1),(.145,-.071,.965)],SP,code,src)
  cut(o,[prism([(.1005,-.17),(.19,-.17),(.19,.17),(.1005,.17)],(x,y,z),(s,0,0),Y,.23)])
  # Ref04, 05, 14: the service opening and two bosses are forward only.
  yy=y-.173;h=z-.069
  cant=math.radians(11);ux=Vector((cos(cant),0,s*sin(cant)));az=Vector((-s*sin(cant),0,cos(cant)));center=Vector((x,yy,h))
  holelist=[bore(center,az,.047)]+[bore(center+ux*dx,az,.009) for dx in [-.046,.046]]
  flange=plate(side+' rear perch forward extension',[(-.102,-.070),(.101,-.070),(.101,.062),(.047,.062),(-.045,.062),(-.095,.038)],center,ux*s,Y,.0035,SP,press,code,src,holelist)
  cut(flange,[bore((x,y,h),Z,.261,.120)])
  pad=plate(side+' rear perch pierced doubler',[(-.064,-.026),(-.045,-.032),(.047,-.032),(.063,-.024),(.063,.024),(.045,.031),(-.051,.031),(-.064,.023)],center+az*.003,ux,Y,.003,SP,press,code,src,holelist)
  for dx in [-.046,.046]:
   stud=ring(side+' perch hollow boss '+str(dx),center+ux*dx+az*.008,az,.0045,.008,.011,SP,collar,code,src)
   joint_checks.append((stud.name,pad.name,'service plate boss'))
  for j in [-1,1]:
   u=.076*j
   start=center+s*ux*u
   profile=[(-.064,u*math.tan(cant)),(.045,u*math.tan(cant)),(.066,-.024),(.010,-.035),(-.072,-.043),(-.072,min(-.010,u*math.tan(cant)-.003))]
   tie=plate(side+' shock shelf rib '+str(j),profile,(start.x,yy,h),Y,Z,.0035,SP,press,code,src)
   joint_checks.extend([(tie.name,flange.name,'inclined pad rib'),(tie.name,'51205 | No.4 upper-link crossmember','shock rib to crossmember')])
  # Return down the front web of No.5. Sample its actual formed skin so the flange does not penetrate the box.
  web5=bpy.data.objects['51252A | No.5 lower formed channel']
  vs=[];fs=[]
  bpy.context.view_layer.update()
  for ix in range(21):
   xx=x+s*(-.076+.172*ix/20)
   hit,q,_,_=web5.ray_cast(Vector((xx,y+.104,h)),Vector(Y),distance=.15)
   assert hit
   edge=q.y+.00005
   path=[(y+.118+.017*(abs(ix-10)/10)**3,h),(edge-.009,h)]+[(edge-.009+.009*sin(k*pi/16),h-.009+.009*cos(k*pi/16)) for k in range(1,9)]+[(edge,h-.025)]
   m=len(path);vs.extend((xx,yy0,zz0) for yy0,zz0 in path)
   if ix:
    for k in range(m-1):a0=ix*m+k;fs.append((a0-m,a0-m+1,a0+1,a0))
  aft=sheet(side+' rear perch aft tie flange',vs,fs,SP,press,.0035,code,'Ref04/05, folded return to forward wall of No.5, inferred')
  cut(aft,[bore((x,y,h),Z,.261,.120)])
  joint_checks.extend([(flange.name,o.name,'forward flange to drawn seat'),(pad.name,flange.name,'service plate overlap'),(aft.name,o.name,'seat aft tie'),(aft.name,'51252A | No.5 lower formed channel','aft return meets front wall of No.5')])
  # Rear seat carries the rubber on a recessed steel cup, dimensions provisional.
  cup=annular(side+' rear central support cup',a['center_m'],[(.012,-.070,1),(.034,-.070,1),(.042,-.066,1),(.047,-.052,1),(.051,-.014,1),(.056,0,1),(.061,0,1)],SP,code,'Rear seat underside and isolator support inferred from stripped frame refs 05/14')
  seat=ring(side+' rear annular spring isolator',(x,y,z-.0055),Z,.062,.092,.008,RE,rubber,code,'Flat-ended spring gauge, estimated rubber section')
  joint_checks.append((seat.name,o.name,'flat rubber seat'))
  joint_checks.extend([(cup.name,o.name,'cup rim to perch'),(cup.name,side+' rear rubber isolator','isolator seat contact')])
  yb=y+.025;xo,xi,zt,zb=sec(yb);xb=s*(xo+xi)/2
  for j in [-1,1]:
   plate(side+' rear bump stop folded cheek '+str(j),[(-.054,0),(.054,0),(.054,-.032),(.035,-.044),(-.047,-.044),(-.054,-.035)],(xb+s*j*.033,yb,zb),Y,Z,.004,AC,press,'51593','ann 07',[bore((xb+s*j*.033,yb-.018,zb-.018),X,.014),bore((xb+s*j*.033,yb+.018,zb-.018),X,.014)])
  plate(side+' rear bump stop base',[(-.033,-.046),(.033,-.046),(.033,.046),(-.033,.046)],(xb,yb,zb-.042),X,Y,.004,AC,press,'51593','ann 07')
 else:

  src='Installed PXL 045454983 to 045551224; inferred dimensions'
  cap=annular(side+' front spring pressed cap',(x,y,z),[(.008,.015,1),(.031,.015,1),(.043,.012,1),(.055,.001,1),(.061,0,1),(.087,0,1),(.092,-.002,1),(.096,-.007,1),(.098,-.016,1)],SP,code,src)
  sleeve=annular(side+' front perch tapered steel downstand',(x,y,z),[(.036,-.148,1),(.040,-.11,1),(.044,-.061,1),(.050,-.021,1),(.054,-.006,1),(.059,0,1)],SP,code,src)
  pad=ring(side+' upper spring isolator',(x,y,z-.005),Z,.061,.088,.007,RE,rubber,code,src)

  xo,xi,zt,zb=sec(y)
  src='PXL 045521811, 045529537 and 045551224. Formed box and folded lip visible. Inner landing and under-rail continuity inferred.'
  def formed(label,rows,g=.004):
   m=len(rows[0]);vs=[(s*u,yy,h) for row in rows for u,yy,h in row]
   fs=[(a,a+1,a+1+m,a+m) for i in range(len(rows)-1) for a in range(i*m,i*m+m-1)]
   return sheet(side+' '+label,vs,fs,SP,press,g,code,src)
  def meet(a,b,label):joint_checks.append((a.name,b.name if type(b)!=str else side+' '+b,label))
  # One bent saddle from inner rail face across bottom to near-flat outer wall.
  pr=[(xi-.0016,zt-.002),(xi-.0016,zb+.007)]
  pr += [(xi+.007-.0086*cos(k*pi/16),zb+.007-.0086*sin(k*pi/16)) for k in range(1,9)]
  pr += [(xo-.003+.009*cos(k*pi/16),zb+.007-.009*sin(k*pi/16)) for k in range(8,-1,-1)]
  pr += [(xo+.006,zb+.029),(xo+.006,zt-.012),(xo+.006,z-.014)]
  saddle=formed('coil box full depth saddle',[[(u,y+d,h) for u,h in pr] for d in [-.0985,.0985]],.0045)
  cut(saddle,[bore((s*(xo+.006),y+j*.061,zb+.061),X,.020,.032,.015,Y) for j in [-1,1]]+[bore((s*xi,-1.66,.40978),X,.026,.04),bore((s*xi,-1.76,.37827),X,.023,.04)])
  meet(saddle,'pressed box rail','under rail saddle')
  # Rolled lip around the free half of the seat only.
  rim=formed('perch front half lip',[[(abs(x)+r*cos(q),y+r*sin(q),z-h) for r,h in [(.098,.013),(.099,.021),(.099,.026)]] for q in [-pi/2+i*pi/64 for i in range(65)]])
  meet(cap,rim,'outer lip');meet(cap,sleeve,'sleeve')
  roof=formed('coil box crown',[[(u,y+t,z-h) for u,h in [(xi+.002,.076),(xi+.014,.048),(xi+.033,.026),(xi+.059,.016),(abs(x)-(.097**2-t*t)**.5,.014)]] for t in [-.096+i*.192/64 for i in range(65)]])
  meet(roof,cap,'crown to dish');meet(roof,saddle,'crown to upright')
  lip=formed('coil box folded bottom channel',[[(u,y+d,h) for u,h in [(xo-.014,zb-.005),(xo+.001,zb-.005),(xo+.006,zb-.003),(xo+.009,zb+.002),(xo+.009,zb+.020),(xo+.006,zb+.024),(xo-.001,zb+.024)]] for d in [-.097,.097]],.003)
  meet(lip,saddle,'bottom return')
  for j in [-1,1]:
   rows=[]
   for k in range(49):
    t=k/48;u=abs(x)-.161*t
    h=z-.014-.063*max(0,(t-.61)/.39)**2
    low=z-.026-.154*(1-(1-min(t/.55,1)**2)**.5)
    if t>.55:low=zb+.023 if u>xo+.002 else min(h-.002,zt-.003)
    rows.append([(u,y+j*(.099-.004*t),h),(u,y+j*(.099-.004*t),low)])
   cheek=formed('coil box side wall '+str(j),rows)
   meet(cheek,rim,'spring arch');meet(cheek,saddle,'box side to saddle');meet(cheek,roof,'upper edge')
   xx=x+s*.046;yy=y+j*.057
   ring(side+' seat nut '+str(j),(xx,yy,z+.006),Z,.004,.010,.010,SP,collar,code,src)
   tube(side+' seat stud '+str(j),[(xx,yy,z),(xx,yy,z+.021)],.0042,SP,collar,code,src)

 zz=z-(.071 if rear else .148);rad=.051 if rear else .039;v=[];f=[];N=48
 for k,(dz,r) in enumerate([(0,rad),(-.012,rad),(-.020,rad*.82),(-.030,rad*.91),(-.042,rad*.85),(-.054,rad*.9),(-.068,rad*.73),(-.081,rad*.80),(-.094,rad*.62),(-.121,rad*.56)]):
  for i in range(N):q=2*pi*i/N;v.append((x+r*cos(q),y+r*sin(q),zz+dz))
  if k:
   for i in range(N):f.append(((k-1)*N+i,k*N+i,k*N+(i+1)%N,(k-1)*N+(i+1)%N))
 f.extend([tuple(range(N-1,-1,-1)),tuple(9*N+i for i in range(N))])
 o=mesh(side+' '+a['axle']+' rubber isolator',v,f,RE,rubber,'rubber isolator','ann 03,04,10 separate nonstructural')
 for poly in o.data.polygons:poly.use_smooth=True
 if not rear:
  for obj in parts[first:]:lean(obj,y,z,'coil box' in obj.name)
  # Fit the lower seam after rotation, including the crown toe.
  for ob in parts[first:]:
   if 'side wall' in ob.name or 'box crown' in ob.name:
    for vtx in ob.data.vertices:
     pt=vtx.co;outer,inner,top,_=sec(pt.y)
     if 'side wall' in ob.name and vtx.index%2 and abs(pt.x)<outer:
      ok,pos,_,_=bpy.data.objects[side+' pressed box rail'].ray_cast(Vector((pt.x,pt.y,.60)),Vector((0,0,-1)))
      if ok and pos.z>top-.012:pt.z=pos.z-.00022
     elif inner-.002<abs(pt.x)<outer-.004 and pt.z<top+.020:
      if 'side wall' in ob.name:
       pt.z=top-.00035 if vtx.index%2 else max(pt.z,top+.005)
      else:pt.z=max(pt.z,top+.005)
    ob.data.update()
for k in ['C','c']:
 first=len(parts)
 h=HP[k];x,y,z=h['native'];s=1 if x>0 else -1;side=h['side'];xo,xi,zt,zb=sec(y);v=[];f=[]
 for i,(zz,xx,w,dep) in enumerate([(zb+.018,s*(xo-.006),.098,.036),(zb+.10,s*(xo-.010),.091,.035),(zt+.050,s*(xo+.014),.078,.057),(z-.095,x-s*.026,.051,.052),(z-.041,x-s*.027,.038,.054),(z-.003,x-s*.027,.038,.054)]):
  pr=[(dep,-w),(.012,-w)]+[(.012-.012*sin(j*pi/16),-w+.012-.012*cos(j*pi/16)) for j in range(1,9)]+[(.012-.012*cos(j*pi/16),w-.012+.012*sin(j*pi/16)) for j in range(9)]+[(dep,w)]
  m=len(pr)
  for dx,dy in pr:v.append((xx+s*dx,y+dy*(min(w,.041)/w if dy<0 else 1),zz))
  if i:
   for j in range(m-1):a=i*m+j;f.append((a-m,a-m+1,a+1,a))
 o=sheet(side+' tall formed U-channel shock tower',v,f,SP,press,.004,'shock mount','ann 04,05,11; p351')
 cut(o,[bore((x-s*.025,y,z-.065),X,.030,.16),bore((x-s*.040,y,z-.119),X,.016,.16),bore((x-s*.056,y,z-.177),X,.012,.16),bore((s*(xo+.016),y,z-.230),X,.010,.16)])
 cap=plate(side+' square shock top',soften([(-.030,-.040),(.030,-.040),(.030,.040),(-.030,.040)],.004,5),(x,y,z),X,Y,.007,SP,press,'shock mount','C/c fixed, squared shoulder per owner, dimensions inferred',[bore((x,y,z),Z,.024,.05)])
 joint_checks.extend([(cap.name,o.name,'flat top to channel'),(o.name,side+' pressed box rail','shock tower foot')])
 record(h,cap,axis)
 for obj in parts[first:]:lean(obj,y,z)
for s,side in [(1,'LH'),(-1,'RH')]:
 y=-1.65;xo,xi,zt,zb=sec(y);x=s*(xi-.048);z=zt-.025;code='51402' if s==1 else '51401'
 src='Engine pedestal: stripped-frame refs 02/09 and ann05,10; slope and footprint inferred'
 u=Vector((s*.75,0,.66)).normalized();p=Vector((x-s*.015,y,z+.042))
 poly=[(-.055,-.052),(.051,-.052),(.055,-.045),(.055,.045),(.051,.052),(-.055,.052)]
 top=plate(side+' sloped engine mounting face',poly,p,u,Y,.0045,AC,press,code,src,[bore(p,u.cross(Vector(Y)),.017,.055)])
 for sy in [-1,1]:
  yy=y+sy*.049
  shape=[(-.104,.004),(-.099,.014),(-.021,.083),(-.009,.079),(-.005,.036),(.002,.022),(-.002,-.097),(-.024,-.093),(-.058,-.068),(-.087,-.032)]
  web=plate(side+' engine pedestal formed web '+str(sy),shape,(s*xi,yy,z),(s,0,0),Z,.004,AC,press,code,src,[bore((s*(xi-.043),yy,z+.012),Y,.030,.045)])
  joint_checks.extend([(web.name,top.name,'engine pad to skirt'),(web.name,side+' pressed box rail','pedestal web to inner rail')])
  pr=[(-.022,0),(-.010,0)]+[(-.010+.0104*sin(i*pi/16),.0104-.0104*cos(i*pi/16)) for i in range(1,9)]+[(.0004,.029)]
  vv=[(s*(xi+xx),yy+sy*dy,z+h) for h in [-.050,.015] for xx,dy in pr];m=len(pr)
  foot=sheet(side+' pedestal wrap foot '+str(sy),vv,[(i,i+1,i+1+m,i+m) for i in range(m-1)],AC,press,.004,code,src)
  tube(side+' engine foot seam '+str(sy),[(s*(xi-.001),yy+sy*.028,z+h) for h in [-.046,-.025,-.006,.010]],.0021,AC,seam,code,'Approximate edge of inferred pedestal weld, no weld specification')
  joint_checks.extend([(foot.name,web.name,'rolled root return'),(foot.name,side+' pressed box rail','foot to rail web')])

 src='PXL 045551224; assumed boxed underside and shared under-rail flange'
 path=[(xi-.101,z+.003),(xi-.089,z-.029),(xi-.059,z-.068),(xi-.024,z-.092),(xi-.012,zb+.002),(xi-.007,zb-.003),(xi+.002,zb-.003),(xo-.011,zb-.003)]
 vv=[(s*u,y+d,h) for d in [-.051,.051] for u,h in path];m=len(path)
 belly=sheet(side+' engine pedestal lower cradle',vv,[(i,i+1,i+1+m,i+m) for i in range(m-1)],AC,press,.005,code,src)
 for j in [-1,1]:joint_checks.append((belly.name,side+' engine pedestal formed web '+str(j),'cradle side'))
 joint_checks.append((belly.name,side+' coil box full depth saddle','shared under rail flange'))
 for i,yy in enumerate([-1.16,-.39,.17,1.72]):
  xo,xi,zt,zb=sec(yy);x=s*xi
  plate(f'{side} line/accessory tab {i+1}',[(-.013,.012),(.018,.012),(.018,-.028),(-.013,-.020)],(x,yy,zb+.002),Y,Z,.0025,AC,press,'unconfirmed','ann 05,11 approximate',[bore((x,yy,zb-.013),X,.008)])
y=.655;xo,xi,zt,zb=sec(y);x=xi
plate('Exhaust hanger | rear bay pierced web',[(-.013,-.038),(.022,-.048),(.190,.018),(.225,.052),(.185,.067),(.025,.015)],(x,y,zb+.03),(-1,0,0),Z,.004,AC,press,'unconfirmed','ann 08 hanger; LH inferred',[bore((x-.044,y,zb+.043),Y,.039),bore((x-.120,y,zb+.078),Y,.026),bore((x-.192,y,zb+.102),Y,.012)])
# Rev05: photo-derived stabilizer link attachments and removable transmission crossmember.
# Original factory E/e, G/g etc. stay unchanged. Stations below are NOT factory hardpoints.
accessory_bores=[];accessory_axes=[];trans_pairs=[]
def auxb(o,p,a,d,label,confidence):
 accessory_bores.append((o,p,a,d,label,confidence))
def sweep_x(n,xs,prof,cl,matl,t,code,src):
 v=[];f=[]
 for i,x in enumerate(xs):
  pr=prof(x);v.extend([(x,a,b) for a,b in pr]);m=len(pr)
  if i:
   for j in range(m-1):k=i*m+j;f.append((k-m,k,k+1,k+1-m))
 return sheet(n,v,f,cl,matl,t,code,src)
# Front frame-side link mount: welded triangulated/inboard mounting ears, apparent transverse upper eye bolt.
for s,side in [(1,'LH'),(-1,'RH')]:
 y=S['revision05_notes']['front_stabilizer_y_m'];xo,xi,zt,zb=sec(y)
 z=zb-.018;x=s*(xi-.050);axis=X;d=.014;src='Installed photos 235515734/235519903; Ref07 tab between D body mount and C shock; station and axis inferred, mirror opposite side'
 t=.0079375
 src='PXL 235515734 and 235519903; owner 5/16 inch single shear cup; Rev10 free wall bore retained. Return shape estimated.'
 # Sweep a constant gauge U in plan. Each loop spans thickness and height.
 vs=[];fs=[]
 slope=.88
 def rim(u,v,nx,ny,lo):
  k=len(vs)
  for h,top in [(-1,False),(1,False),(1,True),(-1,True)]:
   dx=u+nx*h*t/2
   w=.031+slope*dx-(t*math.hypot(1,slope) if h<0 else 0) if top else lo
   vs.append((x+s*dx,y+v+ny*h*t/2,z+w))
  if k:
   for j in (0,1,3):
    l=(j+1)%4;fs.append((k-4+j,k-4+l,k+l,k+j))
 r=.008+t/2;half=.017
 for sign in [-1,1]:
  if sign==-1:rim(.0502,-(half+r),0,-1,.041)
  for j in (range(12,-1,-1) if sign==-1 else range(13)):
   q=j*pi/24;f=1-cos(q)
   rim(r*f,sign*(half+r*sin(q)),-cos(q),sign*sin(q),-.010+.018*sin(q)+.002*f)
  if sign==-1:
   for j in range(-8,9):
    v=j*.002
    rim(0,v,-1,0,-.010-math.sqrt(.017**2-v**2)*.55)
  else:rim(.0502,half+r,0,1,.041)
 # Join both sloping roof surfaces continuously to the side walls.
 n=len(vs)
 fs.extend([(0,1,2,3),tuple(range(n-4,n)),(2,3,n-1,n-2)])
 for idx in (2,3):
  k=len(vs)
  vs.append((x+s*.026,y,z+.031+slope*.026-(t*math.hypot(1,slope) if idx==3 else 0)))
  for j in range(idx,n,4):fs.append((j,(j+4)%n,k))
 o=mesh(side+' front stabilizer | single shear cup',vs,fs,AC,press,'front stabilizer',src,thick=t)
 cut(o,[bore((x,y,z),X,d,.040)])
 joint_checks.append((o.name,side+' pressed box rail','symmetric sides and closed top to inner web'))
 auxb(o,(x,y,z),axis,d,side+' front link eye','Rev10 projecting wall bore')
 accessory_axes.append(dict(part=side+' front stabilizer frame link',x_mm=1000*(s*(xi-.001)+x)/2,y_mm=y*1000,z_mm=z*1000,axis='X (inferred)',nominal_bore_mm=d*1000,source=src,position_basis='Between D/d and C/c; 465 mm forward of E/e; no factory dimension'))
 # Rear frame shelf: formed step-down stud landing visible at rear coil/shock bay, separate bolt-on assembly.
 y=S['revision05_notes']['rear_stabilizer_y_m'];xo,xi,zt,zb=sec(y);x=s*((xo+xi)/2+.004);z=zb-.042;d=.014
 src='Installed photo 235243586; near spring/shock and upper-link crossmember; bolt-on appearance, OEM status not measured, opposite side mirrored'
 # Two end pads project to the lower rail face, stepped sheet transitions into lower stud seat.
 pr=[(-.080,.000),(-.059,.000),(-.055,-.001),(-.051,-.004),(-.047,-.012),(-.038,-.035),(-.035,-.039),(-.031,-.042),(.026,-.042),(.030,-.041),(.034,-.037),(.039,-.026),(.043,-.005),(.046,-.002),(.049,.000),(.071,.000)]
 # Sweep across a 58mm width; the fore/aft pad flanges sit against rail underside at local rail height.
 vv=[];ff=[];nx=7
 for i in range(nx):
  xx=x+(i/(nx-1)-.5)*.058
  for dy,dz in pr:
   _,_,_,bb=sec(y+dy);vv.append((xx,y+dy,bb+dz-.0004))
  if i:
   for j in range(len(pr)-1):k=i*len(pr)+j;ff.append((k-len(pr),k,k+1,k+1-len(pr)))
 shelf=sheet(side+' rear stabilizer | offset stud shelf',vv,ff,RE,rem,.0045,'stabilizer link shelf - unverified EPC',src)
 cut(shelf,[bore((x,y,z),Z,d,.07),bore((x,y-.066,sec(y-.066)[3]),Z,.011,.035),bore((x,y+.059,sec(y+.059)[3]),Z,.011,.035)])
 # The rail-side pads are intentionally modeled separately from removable link shelf, photo bolt positions approximate.
 for dy in [-.066,.059]:
  yy=y+dy;bb=sec(yy)[3]
  p=plate(side+f' rear stabilizer | frame landing {dy:+.3f}',[(-.029,-.015),(.029,-.015),(.029,.015),(-.029,.015)],(x,yy,bb+.0002),X,Y,.004,AC,press,'stabilizer frame landing inferred',src,[bore((x,yy,bb),Z,.011,.040)])
  for name in [side+' pressed box rail',side+' lower seam']:
   cut(bpy.data.objects[name],[bore((x,yy,bb),Z,.011,.034)])
  joint_checks.extend([(p.name,side+' pressed box rail','underside frame landing'),(shelf.name,p.name,'removable shelf contacts landing')]);auxb(p,(x,yy,bb),Z,.011,side+' rear shelf attach','Estimated landing location and diameter')
 auxb(shelf,(x,y,z),Z,d,side+' rear link stud','Estimated stud hole diameter and station')
 accessory_axes.append(dict(part=side+' rear stabilizer frame link',x_mm=x*1000,y_mm=y*1000,z_mm=z*1000,axis='Z (photo visible)',nominal_bore_mm=d*1000,source=src,position_basis='202 mm rearward of I/i; approx 128 mm ahead of modeled rear spring center; no p351 bracket coordinate'))
# Toyota 51203 removable gearbox support. Nested form with wider curved ends and paired bolt flanges.
y=cross[2]['y_m'];xo,xi,zt,zb=sec(y);w=xi+.039;src='Installed transmission member photos 235449870,235456320,235459176,235502835; p351 line station; EPC eight bolts 90119-10586'
def transprof(x,depth=.050,topoff=-.0038,upper=False):
 # Mid-span is lower than ends; broad transition without the Rev04 step, asymmetric hat profile is inferred.
 t=blend01((w-abs(x)-.142)/.125);top=zb+topoff-.018*t
 if upper:top=zb+topoff
 dep=depth-(.008*t if not upper else 0)
 wid=.077+.023*(1-t)
 pr=[(y-wid,top),(y-.073,top),(y-.056,top-.003),(y-.049,top-.011),(y-.042,top-dep+.008),(y-.033,top-dep),(y+.032,top-dep),(y+.042,top-dep+.006),(y+.049,top-.010),(y+.057,top-.003),(y+.073,top),(y+wid,top)]
 # Formed channel: rounded profile transitions, retaining flat bolt landings.
 out=[pr[0]]
 for i,b in enumerate(pr[1:-1],1):
  a,b,c=Vector(pr[i-1]),Vector(b),Vector(pr[i+1]);r=min(.006,(a-b).length*.36,(c-b).length*.36);u=b+(a-b).normalized()*r;v=b+(c-b).normalized()*r
  for k in range(5):
   t0=k/4;out.append(tuple((1-t0)**2*u+2*(1-t0)*t0*b+t0*t0*v))
 out.append(pr[-1]);return out
xs=[-w+i*(2*w)/50 for i in range(51)]
member=sweep_x('51203 | Removable transmission crossmember lower hat pressing',xs,transprof,RE,rem,.0045,'51203',src)
boltcut=[];centers=[]
for s,side in [(1,'LH'),(-1,'RH')]:
 # Both sides: 2x2 vertical slotted positions on separate shallow formed frame saddle, inboard of the rail's inner face.
 x1=s*(xi-.065);x2=s*(xi-.017)
 cutlist=[];padxs=sorted([s*(xi-.105),s*(xi-.095),s*(xi-.070),s*(xi-.027),s*(xi+.009),s*(xi+.030)])
 pad=sweep_x(side+' 51321B | Frame-side transmission saddle',padxs,lambda x:transprof(x,depth=.026,topoff=.0006,upper=True),AC,press,.0045,'51321B',src+'; nested shallow upper channel, rail-side fixed support')
 joint_checks.append((pad.name,side+' pressed box rail','formed saddle meets lower rail'))
 joint_checks.append((member.name,pad.name,'bolted lower member contacts upper saddle'))
 for bx in [x1,x2]:
  for dy in [-.073,.073]:
   pt=(bx,y+dy,zb-.002);d=.0125;slot=.009
   cutlist.append(bore(pt,Z,d,.080,slot,X));boltcut.append(bore(pt,Z,d,.100,slot,X));centers.append((side,bx,dy,pt,pad))
 cut(pad,cutlist)
 # Welded return gussets from crossmember landing to rail inner face. Their holes/geometry aren't inferred as OEM through-rail holes.
 for dy in [-.098,.098]:
  yy=y+dy;axo,axi,azt,azb=sec(yy)
  pol=[(-.100,-.002),(-.080,.006),(-.035,.040),(0,.066),(.012,.063),(.010,-.001)]
  g=plate(side+f' 51321B | Saddle return gusset {dy:+.3f}',pol,(s*axi,yy,azb),(s,0,0),Z,.0045,AC,press,'51321B',src+'; formed end-root inferred')
  joint_checks.extend([(g.name,side+' pressed box rail','gusset rail root'),(g.name,pad.name,'gusset saddle flange')])
# Reproduce large near-end access/inspection holes, smaller punched apertures and mounting slots in the removable floor.
ac=[(-.244,0,.043),(.244,0,.043),(-.172,-.013,.012),(.172,-.013,.012),(-.141,.009,.009),(.141,.009,.009)]
cut(member,boltcut+[bore((x,y+dy,zb-.055),Z,d,.130) for x,dy,d in ac])
for side,bx,dy,pt,pad in centers:
 for ob in [member,pad]:auxb(ob,pt,Z,.0125,side+' crossmember mating bolt','Photo-informed 2x2 vertical slots; not measured')
 trans_pairs.append(dict(side=side,x_mm=round(bx*1000,3),y_mm=round((y+dy)*1000,3),axis='Z',nominal_slot_width_mm=12.5,nominal_slot_length_mm=21.5,frame_saddle=pad.name,member=member.name,assumption='estimated bolt grid, both member and frame saddle share identical center'))
for x,dy,d in ac:auxb(member,(x,y+dy,zb-.055),Z,d,'51203 floor aperture','Photo-informed size and center; non-dimensioned')
# Central pressed bridge reproduces support landing underneath rubber transmission mount; rubber mount not included.
cp=[(-.104,-.053),(.104,-.053),(.104,.053),(-.104,.053)]
cz=zb-.024
center=plate('51203 | Removable transmission mount landing',cp,(0,y,cz),X,Y,.005,RE,rem,'51203',src+'; central transmission foot/contact surface estimated',[bore((x,y,cz),Z,.0125,.07) for x in [-.049,.049]])
# Link central plate down to channel sides with two formed tabs, maintaining the hollow channel below.
for dy in [-.049,.049]:
 v=[(xx,y+dy+dd,zz) for xx in [-.102,0,.102] for dd,zz in [(0,cz+.001),(math.copysign(.004,dy),cz-.012),(math.copysign(.006,dy),zb-.041)]]
 f=[(i*3+j,(i+1)*3+j,(i+1)*3+j+1,i*3+j+1) for i in range(2) for j in range(2)]
 o=sheet(f'51203 | Central landing folded support {dy:+.3f}',v,f,RE,rem,.0045,'51203',src+'; center bridge support')
 joint_checks.extend([(o.name,center.name,'landing folded return'),(o.name,member.name,'landing return to lower pressing')])
# Photo-derived station references are separate empties, not promoted to factory datums.
for r in accessory_axes:
 o=bpy.data.objects.new('ESTIMATE | '+r['part'],None);DA.objects.link(o);o.empty_display_type='SPHERE';o.empty_display_size=.012;o.location=tuple(r[k]/1000 for k in ['x_mm','y_mm','z_mm']);o['confidence']='Photo-derived provisional';o['axis']=r['axis']

for key in ['G','g']:
 joint_checks.append((key+' G inner pressed cheek | integral forward return',key+' G outer pressed cheek | integral forward return','paired pressed nose returns meet at seam'))
# Transverse gussets follow each closed end. Open side faces the axle.
for key in 'EeGgIiJ':
 k=key.upper();x,y,z=HP[key]['native'];s=1 if x>0 else -1
 span={'E':.073,'G':.075,'I':.057,'J':.058}[k]
 profile={'E':[(.044,-.014),(.072,.019),(.093,.055),(.080,.094),(.062,.122)],
 'G':[(-.053,.003),(-.068,.025),(-.078,.056),(-.073,.064)],
 'I':[(-.037,-.005),(-.044,.019),(-.038,.046),(-.030,.070),(-.019,.086)],
 'J':[(.031,-.006),(.031,.023),(.022,.096),(.012,.151),(.005,.194)]}[k]
 vv=[];ff=[]
 for i,(u,dz) in enumerate(profile):
  for j in range(2):
   if k=='J':pt=(x+s*u,y+j*span,z+dz)
   else:
    xx=abs(x)+j*span
    if k in 'EG':
     xo,xi,zt,zb=sec(y+u)
     xx+=((xo if j else xi)-xx)*blend01((dz-.020)/max(.025,zb-z+.005))
    pt=(s*xx,y+u,z+dz)
   vv.append(pt)
  if i:ff.append((2*i-2,2*i-1,2*i+1,2*i))
 web=sheet(key+' closed end gusset',vv,ff,SU,press,.004,'Rev10','Assumed formed reinforcement')
 for j in range(2):
  n='J rear lateral-rod cheek '+str(j) if k=='J' else key+' '+k+(' outer' if j else ' inner')+' pressed cheek'
  joint_checks.append((web.name,n,'gusset side'))

for key in ['K','k']:
 o,p,a,d=primary[key]
 for ob in parts:
  if ob.name.startswith('51205C |') or (key=='K' and ob.name.startswith('J lateral support weld flange')):
   cut(ob,[bore(p,a,d,.07)])
bpy.context.view_layer.update()
for key,(o,p,a,d) in primary.items():
 u,v,_=basis(a);samples=[clear(o,Vector(p)+(u*cos(q)+v*sin(q))*d*.425,a,.012) for q in [i*pi/4 for i in range(8)]]
 # Find assembly obstructions at the datum excluding intentionally removable items.
 blockers=[]
 for ob in parts:
  if ob==o or ob.users_collection[0]==RE:continue
  if not clear(ob,p,a,.012):blockers.append(ob.name)
 checks.append({'point_id':key,'x_mm':p[0]*1000,'y_mm':p[1]*1000,'z_mm':p[2]*1000,'diameter_mm':d*1000,'part':o.name,'center_error_mm':0,'center_ray_clear':clear(o,p,a,.021),'inside_8_radial_samples_clear':sum(samples),'assembly_center_obstructions_near_datum':blockers,'basis':'factory B mirrored for LHD' if key=='B_LHD' else 'factory p351'})
from mathutils.bvhtree import BVHTree
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
bvh={}
def tree(n):
 if n not in bvh:bvh[n]=BVHTree.FromObject(bpy.data.objects[n],dg,epsilon=.0001)
 return bvh[n]
joint_rows=[]
for a,b,k in joint_checks:
 pair=tree(a).overlap(tree(b));joint_rows.append(dict(part=a,meets=b,interface=k,intersecting_triangle_pairs=len(pair),contact_verified=bool(pair)))
print('JOINTS',len(joint_rows),'verified',sum(r['contact_verified'] for r in joint_rows),flush=True)
inventory=[]
bpy.context.view_layer.update()
for o in parts:
 bm=bmesh.new();bm.from_mesh(o.data);non=sum(not e.is_manifold for e in bm.edges);bm.free()
 box=[tuple(o.matrix_world@Vector(q)) for q in o.bound_box]
 inventory.append(dict(name=o.name,collection=o.users_collection[0].name,epc_reference=o.get('EPC_reference',''),evidence=o.get('evidence',''),confidence=o.get('dimensional_confidence',''),assumed_thickness_mm=o.get('assumed_thickness_mm',''),vertices=len(o.data.vertices),faces=len(o.data.polygons),nonmanifold_edges=non,dimensions_mm=[round((max(v[i] for v in box)-min(v[i] for v in box))*1000,2) for i in range(3)]))
def savecsv(n,rows):
 with (O/n).open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for row in rows for k in row)));w.writeheader();w.writerows(rows)
accessory_checks=[dict(part=o.name,label=l,x_mm=round(p[0]*1000,3),y_mm=round(p[1]*1000,3),z_mm=round(p[2]*1000,3),diameter_mm=d*1000,axis=list(a),center_ray_clear=clear(o,p,a,.080),basis=c) for o,p,a,d,l,c in accessory_bores]
for row in trans_pairs:
 a=bpy.data.objects[row['frame_saddle']];b=bpy.data.objects[row['member']];x=row['x_mm']/1000;y=row['y_mm']/1000;gaps=[]
 for dx,dy in [(0,.012),(0,-.012),(.016,0),(-.016,0)]:
  p=Vector((x+dx,y+dy,0));h1,p1,_,_=a.ray_cast(p,Vector((0,0,1)),distance=1);h2,p2,_,_=b.ray_cast(p+Vector((0,0,1)),Vector((0,0,-1)),distance=1)
  gaps.append(round((p1.z-p2.z)*1000,3) if h1 and h2 else None)
 row['local_mating_gaps_mm']=gaps;row['all_witness_points_mate']=all(q is not None and abs(q)<.75 for q in gaps)
savecsv('accessory_bores_rev12.csv',accessory_checks);savecsv('photo_derived_link_axes_rev12.csv',accessory_axes);savecsv('transmission_bolt_pattern_rev12.csv',trans_pairs);
savecsv('formed_cheek_apertures_rev12.csv',formed_apertures);savecsv('joint_contact_validation_rev12.csv',joint_rows);savecsv('part_inventory_rev12.csv',inventory);savecsv('rail_apertures_rev12.csv',rail_results);savecsv('factory_bore_validation_rev12.csv',checks)
phys=[o for o in parts if o.users_collection[0]!=RE]
bounds=[[min((o.matrix_world@Vector(v))[i] for o in phys for v in o.bound_box),max((o.matrix_world@Vector(v))[i] for o in phys for v in o.bound_box)] for i in range(3)]
(O/'validation_rev12.json').write_text(json.dumps(dict(parts=len(parts),physical_frame_parts=len(phys),bounds_native_m=bounds,joint_contact_checks=joint_rows,formed_cheek_apertures=formed_apertures,rail_aperture_count=len(rail_results),rail_apertures_verified=sum(h['status']=='open verified' for h in rail_results),rail_apertures_not_verified=sum(h['status']=='not verified' for h in rail_results),rail_apertures_excluded=sum(h['status'].startswith('excluded') for h in rail_results),bore_checks=checks,accessory_bore_checks=accessory_checks,photo_derived_link_axes=accessory_axes,transmission_bolt_pattern=trans_pairs,nonmanifold_parts=[r['name'] for r in inventory if r['nonmanifold_edges']>0],original_RHD_B='datum marker only; physical B mirrored to LHD',important='Center error is construction check, not independent physical metrology. No independent scan.'),indent=2))
print('BUILT',len(parts),'BORES',len(checks),'clear',sum(q['center_ray_clear'] for q in checks),'bounds',bounds,flush=True)
def cam(n,pos,target,scale):
 d=bpy.data.cameras.new(n);d.type='ORTHO';d.ortho_scale=scale;o=bpy.data.objects.new(n,d);VI.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
cams=[('01_Overview',(5,-6,4.5),(0,-.02,.32),5.45),('02_Plan',(0,0,8),(0,0,.3),5.20),('03_Left_side',(6,0,.36),(0,0,.36),5.2),('04_Front_detail',(2.6,-3.7,2.1),(0,-1.47,.35),2.54),('05_Rear_detail',(2.7,3.6,2.3),(0,1.23,.31),2.70),('06_Underside',(2.4,-2.4,-3.6),(0,0,.23),5.35),('07_Rear_link_detail',(-2.5,.1,.35),(0,.70,.28),1.80),('08_Front_link_detail',(2.0,-.5,.62),(0,-.94,.25),1.35),('10_Lateral_brace_front_under',(1.3,-3.1,-.60),(0,-1.86,.28),1.28),('11_Rear_crossmember_interface',(-1.9,.25,.92),(-.28,1.10,.36),1.85),('12_Radius_mount_weld',(-1.6,-.55,.13),(-.36,-.86,.21),.72),('13_Inner_mount_stamping',(.05,-.22,.52),(-.44,.39,.18),.88)]
cams.extend([('14_OEM_Front_Radius_Outer',(1.7,-.60,.30),(.39,-.855,.17),.53),('15_Rear_lower_Clevis_Underside',(-.35,.12,-.65),(-.50,.407,.12),.62),('16_Front_Stabilizer',(-.03,-.95,.13),(.30,-1.32,.22),.58),('17_Rear_Stabilizer',(1.25,.77,.10),(.56,1.03,.29),.60),('18_Transmission_Underside',(0,-.12,-1.15),(0,-.625,.105),.96),('19_Transmission_Saddle',(-.18,-.39,-.25),(-.32,-.625,.12),.48),('20_Transmission_Side_Profile',(-.23,-.14,.04),(-.31,-.625,.12),.54)])
cams.extend([('21_Engine_saddle',(-.02,-1.34,.61),(.29,-1.65,.46),.49),('22_Shock_crown',(.90,-1.21,.84),(.44,-1.50,.63),.42),('23_Rear_seat',(.34,1.20,-.34),(.43,1.16,.398),.56),('24_Front_outrigger',(.96,-.68,.40),(.46,-1.015,.23),.56),('26_Rear_perch_plan',(.35,.88,1.23),(.43,1.108,.40),.69),('25_Rear_cup_isolated',(.82,1.08,.365),(.43,1.16,.417),.39)])
cs=[cam(*a) for a in cams];cs[1].rotation_euler.rotate_axis('Z',pi/2)
scene.camera=cs[0];scene.render.engine='BLENDER_WORKBENCH'
scene.display.shading.light='STUDIO';scene.display.shading.studiolight_rotate_z=.4;scene.display.shading.color_type='MATERIAL';scene.display.shading.show_shadows=True;scene.display.shading.show_cavity=True;scene.display.shading.cavity_type='BOTH';scene.display.shading.curvature_ridge_factor=1.6;scene.display.shading.curvature_valley_factor=1.1;scene.display.shading.show_specular_highlight=True
scene.display.shading.background_type='WORLD';scene.world.color=(.76,.79,.82)
scene.render.resolution_x=1800;scene.render.resolution_y=1050;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
# Rev05 removable transmission assembly and rear link shelves visible by default; isolated in collection for engineering inspection.
DA.hide_render=True
for o in DA.objects:o.hide_set(True)
for ar in bpy.context.screen.areas:
 if ar.type=='VIEW_3D':
  ar.spaces.active.region_3d.view_rotation=cs[0].rotation_euler.to_quaternion();ar.spaces.active.region_3d.view_distance=5.9;ar.spaces.active.region_3d.view_location=(0,0,.3);ar.spaces.active.region_3d.view_perspective='ORTHO'
bpy.ops.wm.save_as_mainfile(filepath=str(O/'J80_Frame_Precision_rev12.blend'))
bpy.ops.object.select_all(action='DESELECT')
for o in phys:o.select_set(True)
bpy.ops.wm.obj_export(filepath=str(O/'J80_Frame_Precision_rev12.obj'),export_selected_objects=True,export_materials=True,forward_axis='Y',up_axis='Z')
bpy.ops.object.select_all(action='DESELECT')
for o in parts:o.select_set(True)
bpy.ops.wm.obj_export(filepath=str(O/'J80_Frame_Assembled_rev12.obj'),export_selected_objects=True,export_materials=True,forward_axis='Y',up_axis='Z')
bpy.ops.object.select_all(action='DESELECT')

test=coll('10 | Static fit gauges only')
blue=mat('Gauge blue',(.015,.46,.82))
report={}
for a in S['spring_seats']:
 if a['axle']!='front':continue
 x,y,z=a['center_m'];side=a['side']
 env=ring(side+' swept annulus',(x,y,z-.159),Z,.0668,.0852,.300,test,blue)
 parts.pop();lean(env,y,z)
 bpy.context.view_layer.update()
 hits=[o.name for o in parts if tree(env.name).overlap(tree(o.name))]
 report[side]=hits
 bpy.data.objects.remove(env,do_unlink=True)
 v=[];f=[]
 for i in range(721):
  q=i*2*pi/96;u=i/96
  h=z-.0175-.020*min(u,1)-.038*max(0,u-1)
  for j in range(16):
   w=j*pi/8;r=.076+.009*cos(w);v.append((x+r*cos(q),y+r*sin(q),h+.009*sin(w)))
   if i:
    k=i*16+j;l=i*16+(j+1)%16;f.append((k-16,l-16,l,k))
 f.extend([tuple(range(16)),tuple(range(11520,11536))])
 gauge=mesh(side+' 170 mm illustrative spring',v,f,test,blue,physical=False)
 lean(gauge,y,z)
 for face in gauge.data.polygons:face.use_smooth=True
print('FIT',report,flush=True)
(O/'static_fit.json').write_text(json.dumps(report))

c1=cam('J80_Profile_rev12',(3,-1.596,.48),(.45,-1.596,.48),.86)
c2=cam('J80_Shock_rev12',(1.1,-1.18,.96),(.45,-1.51,.603),.445)
c3=cam('J80_Towers_rev12',(1.76,-1.97,.79),(.45,-1.60,.495),.79)
c4=cam('J80_Box_rev12',(.96,-2.11,.27),(.42,-1.65,.454),.63)
test.hide_viewport=True
scene.camera=cs[0]
bpy.ops.wm.save_as_mainfile(filepath=str(O/'J80_Frame_Precision_rev12.blend'))