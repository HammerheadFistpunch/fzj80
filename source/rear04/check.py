import bpy,json,math
from pathlib import Path
from mathutils import Vector
O=Path(bpy.data.filepath).parent
results={}
for j,y in enumerate([1342,1400]):
 o=bpy.data.objects['J lateral pivot reinforcement '+str(j)]
 v=[o.matrix_world@p.co*1000 for p in o.data.vertices]
 c=Vector([(max(a)+min(a))/2 for a in zip(*v)])
 d=2*min(math.hypot(p.x-c.x,p.z-c.z) for p in v)
 assert (c-Vector((-576,y,188))).length<.01 and abs(d-16.5)<.01
 results[o.name]=dict(center_mm=list(c),bore_mm=d)
from mathutils.bvhtree import BVHTree
def tree(o):
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
for side,x in [('RH',-434),('LH',434)]:
 o=bpy.data.objects['R '+side+' sway saddle land']
 for y in (1220,1288):
  assert tree(o).ray_cast(Vector((x,y,40))*.001,Vector((0,0,1)))[0] is None
  assert tree(o).ray_cast(Vector((x+7,y,40))*.001,Vector((0,0,1)))[0] is not None
  results[side+str(y)]=[x,y,56.75]
for j,y in enumerate([1274.05,1333.55]):
 t=tree(bpy.data.objects['R LH stock panhard ear'+('.001' if j else '')])
 for r in [0,8,9]:
  assert (t.ray_cast(Vector((434+r,y-9,162))*.001,Vector((0,1,0)),.018)[0] is None)==(r<9)
t=tree(bpy.data.objects['J inboard closure'])
results['closure_to_rod_mm']=min(1000*t.find_nearest(o.matrix_world@v.co)[3] for o in bpy.context.scene.objects if o.name.startswith('Rear panhard ') for v in o.data.vertices)
print(results)
(O/'checks.json').write_text(json.dumps(results,indent=2))
