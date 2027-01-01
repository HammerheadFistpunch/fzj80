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
assert all(a.endswith(('washer','sleeve')) for a,b in json.loads((O/'touch.json').read_text()))
gap('locker',group('Rear RH upper link'),[o for o in bpy.data.collections['Rear | E-locker actuator'].objects if o in m])
gap('crossmember',group('Rear RH upper link')+group('Rear LH upper link'),group('51205'))
gap('panhard',group('Rear panhard'),group('R Banjo bowl'))
for side in ['LH','RH']:
 c=group('Rear '+side+' coil')[0]
 for key,h in zip(c.data.shape_keys.key_blocks,[c['installed_seat_mm'],c['free_mm']]):
  z=[v.co.z*1000 for v in key.data]
  print(side,key.name,max(z)-min(z),h)
  assert abs(max(z)-min(z)-h)<.1
 gap(side+' bottom',[c],group('R '+side+' lower coil pan'))
 gap(side+' top',[c],group(side+' rear annular spring isolator'))
(O/'Checks.json').write_text(json.dumps(checks,indent=2))
