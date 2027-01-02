"""Static mesh interference and input extension screen, world mm."""
import bpy,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
def tree(o):
 return BVHTree.FromPolygons([o.matrix_world@v.co*1000 for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
scene=bpy.context.scene
scene.frame_set(71)
trees={o.name:tree(o) for o in scene.objects if o.type=='MESH' and not o.hide_render}
gear='03 Steering gear '
external={n:t for n,t in trees.items() if not n.startswith(gear)}
contacts=[(n,b) for n,t in trees.items() if n.startswith(gear) and n!=gear+'sector shaft' for b,u in external.items() if t.overlap(u)]
shaft=bpy.data.objects[gear+'input shaft']
p=V(shaft['tip_mm'])
a=V(shaft['direction'])
out=dict(contacts=contacts,tip_mm=list(p),axis=list(a))
# Conservative capsule approximation. Deduct half the 1 mm sampling pitch.
for key,start,end,r in [('coupler',-22,58,25),('intermediate',58,308,15)]:
 samples=[p+i*a for i in range(start,end+1)]
 for label,prefix in [('all',''),('spring','07 Coil LH'),('tower',('LH coil box','LH front spring','LH front perch','LH tall formed'))]:
  d,n=min((hit[3],name) for name,t in external.items() if name.startswith(prefix) and t.find_nearest(p,550)[0]!=None for q in samples if (hit:=t.find_nearest(q,600))[0]!=None)
  out[key+'_'+label]=dict(radius_mm=r,min_gap_bound_mm=round(d-r-.5,2),nearest=n)
  assert d>r+.5,(key,n,d)
print('GEAR CHECK',out,flush=True)
assert not contacts,contacts
Path(__file__).resolve().parents[1].joinpath('validation/gearbox.json').write_text(json.dumps(out,indent=2))

