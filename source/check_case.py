import bpy,bmesh
from mathutils.bvhtree import BVHTree
def tree(o):return BVHTree.FromPolygons([o.matrix_world@v.co*1000 for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
parts=[o for o in bpy.context.scene.objects if o.type=='MESH' and not o.hide_render]
trees={o.name:tree(o) for o in parts}
case=[n for n in trees if n.startswith('HF2AV')]
fast=[n for n in trees if n.startswith('51203 fastener')]
bad=[]
for n in case+fast:
 bm=bmesh.new();bm.from_mesh(bpy.data.objects[n].data)
 if any(not e.is_manifold for e in bm.edges):bad.append(n)
 bm.free()
def hits(n,prefix):return [b for b in trees if b.startswith(prefix) and b!=n and trees[n].overlap(trees[b])]
import json
from pathlib import Path
assert len([n for n in fast if 'shank' in n])==8
clashes=[(n,h) for n in fast if (h:=hits(n,('LH 51321','RH 51321','51203 |','LH pressed','RH pressed')))]
external=[(n,b) for n in case for b in trees if not b.startswith('HF2AV') and trees[n].overlap(trees[b])]
conn={n:set(hits(n,'HF2AV')) for n in case}
seen=set();q=[case[0]]
while q:
 n=q.pop();seen.add(n);q.extend(conn[n]-seen)
out=dict(case_meshes=len(case),connected=len(seen),fastener_meshes=len(fast),nonmanifold=bad,fastener_interference=clashes,case_external_interference=external)
print(out,flush=True)
assert not (bad or clashes or external) and len(case)==len(seen)
root=Path(__file__).resolve().parents[1]
(root/'validation/case15.json').write_text(json.dumps(out,indent=2))


