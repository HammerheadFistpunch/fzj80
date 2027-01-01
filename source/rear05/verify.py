from pathlib import Path
import bpy,json,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
O=Path(bpy.data.filepath).parent
m=[o for o in bpy.context.scene.objects if o.type=='MESH' and not o.hide_render]
def group(n):return [o for o in m if o.name.startswith(n)]
def verts(o):return [o.matrix_world@v.co for v in o.data.vertices]
def tree(o):return BVHTree.FromPolygons(verts(o),[p.vertices[:] for p in o.data.polygons])
checks={}
def gap(n,A,B):
 ts={o:tree(o) for o in A+B}
 checks[n]=min((round(1000*ts[b].find_nearest(v)[3],4),a.name,b.name) for aa,bb in ((A,B),(B,A)) for a in aa for b in bb for v in verts(a))
 print(n,checks[n])
for o in m:
 if o.get('rear_part'):
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges);bm.free()
for n,d in json.loads((O/'Links.json').read_text()).items():
 points=[]
 for e in ['Frame','Axle']:
  vs=verts(bpy.data.objects[n+' '+e+' inner sleeve'])
  p=Vector([(min(a)+max(a))*500 for a in zip(*vs)])
  assert (p-Vector(d[e.lower()])).length<.01
  points.append(p)
 assert abs((points[1]-points[0]).length-d['centers_mm'])<.01

import math
def center(n):
 v=verts(bpy.data.objects[n]);return sum(v,Vector())/len(v)
d=center('R Pinion nut')-center('R Pinion seal')
checks['nose_up_deg']=math.degrees(math.atan2(d.z,-d.y))
print('angle',checks['nose_up_deg'])
assert abs(checks['nose_up_deg']-4)<.01
for s in ('LH','RH'):
 h=center('R '+s+' hub barrel')
 assert abs(h.y-1.1568)<.0001 and abs(h.z-.094)<.0001
ts={o:tree(o) for o in m if max((o.matrix_world@Vector(v)).y for v in o.bound_box)>.24}
hits=[]
for a in ts:
 if not a.name.startswith(('Rear ','R ')):continue
 for b in ts:
  if b.name.startswith('R ') or a==b or (a.get('rear_part') and a.get('rear_part')==b.get('rear_part')):continue
  if ts[a].overlap(ts[b]):hits.append((a.name,b.name))
print('unexpected',[p for p in hits if not any(k in str(p) for k in ['washer','inner sleeve'])])
(O/'touch.json').write_text(json.dumps(hits,indent=1))
gap('J closure',group('Rear panhard'),group('J inboard closure'))
gap('locker',group('Rear RH upper link'),[o for o in bpy.data.collections['Rear | E-locker actuator'].objects if o in m])
gap('crossmember',group('Rear RH upper link')+group('Rear LH upper link'),group('51205'))
gap('panhard',group('Rear panhard'),group('R Banjo bowl'))
for side in ['LH','RH']:
 c=group('Rear '+side+' coil')[0]
 for key,h in zip(c.data.shape_keys.key_blocks,[c['installed_seat_mm'],c['free_mm']]):
  z=[v.co.z*1000 for v in key.data]
  print(side,key.name,max(z)-min(z),h)
  if key.name=="Free length":assert abs(max(z)-min(z)-h)<.1
 gap(side+' bottom',[c],group('R '+side+' lower coil pan'))
 gap(side+' top',[c],group(side+' rear annular spring isolator'))
(O/'Checks.json').write_text(json.dumps(checks,indent=2))
s=bpy.context.scene
s.camera=bpy.data.objects['Profile']
s.camera.location.x=-1
s.render.resolution_x=1430;s.render.resolution_y=930
for o in m:o.hide_render=o.users_collection[0].name not in ['R 02 | Third member','R | Recast carrier','Rear | E-locker actuator']
s.render.filepath='//Profile.png'
bpy.ops.render.render(write_still=True)
