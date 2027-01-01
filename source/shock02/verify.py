import bpy,bmesh,json
from pathlib import Path
from mathutils import Vector
O=Path(bpy.data.filepath).parent
records=json.loads((O/'Lengths.json').read_text())
for n,r in records.items():
 ctrl=bpy.data.objects[n+' | stroke']
 a=(Vector(r['upper_mm'])-Vector(r['lower_mm'])).normalized()
 body=bpy.data.objects[n+' reservoir 38.1 OD']
 ref=ctrl.location
 diameter=max(((v.co-ref).cross(a)).length for v in body.data.vertices)*2000
 assert abs(diameter-38.1)<.01
 for o in ctrl.users_collection[0].objects:
  if o.type=='MESH':
   bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges),o.name;bm.free()
 for k in ['compressed_mm','extended_mm','installed_mm']:
  ctrl['length_mm']=r[k];ctrl.update_tag();bpy.context.view_layer.update()
  ob=bpy.data.objects[n+' rod shoulder']
  pos=max((ob.matrix_world@v.co-ref).dot(a) for v in ob.data.vertices)*1000
  print(n,k,pos)
  assert abs(pos-r[k])<.01
  ob=bpy.data.objects[n+' piston']
  z=[(ob.matrix_world@v.co-ref).dot(a)*1000 for v in ob.data.vertices]
  assert min(z)>(15 if n.startswith('Front') else 36) and max(z)<r['compressed_mm']-28
for o,b in json.loads((O/'Contact.json').read_text()):
 assert 'grommet' in o or ('radius arm frame washer' in o and 'pivot reinforcement' in b)

from mathutils.bvhtree import BVHTree
obs=bpy.data.objects
assert not any(any(k in o.name for k in ['Exhaust hanger | rear bay','perch hollow boss','shock adapter','shock stem adapter']) for o in obs)
def pts(o):return [o.matrix_world@v.co for v in o.data.vertices]
def center(o):
 return Vector([(max(k)+min(k))*500 for k in zip(*pts(o))])
for side in ['LH','RH']:
 for pos in ['frame','forward','aft']:
  tube=obs[side+' '+pos+' crush tube']
  bolt=obs[side+' radius arm frame M18 bolt' if pos=='frame' else side+' '+pos+' pivot shaft']
  assert (center(tube)-center(bolt)).yz.length<.01
  a,b=[[p.x for p in pts(o)] for o in [tube,bolt]]
  assert min(b)<min(a) and max(b)>max(a)
  print(side,pos,'aligned')
 pad=obs['Rear '+side+' shock flush stem reinforcement']
 shelf=obs[side+' rear perch forward extension']
 tree=BVHTree.FromPolygons(pts(shelf),[p.vertices[:] for p in shelf.data.polygons])
 gap=min(tree.find_nearest(p)[3] for p in pts(pad))*1000
 print(side,'seat gap',gap)
 assert gap<.01
