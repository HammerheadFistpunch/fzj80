import bpy,bmesh
from mathutils.bvhtree import BVHTree
def tree(o):return BVHTree.FromPolygons([o.matrix_world@v.co*1000 for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
parts=[o for o in bpy.context.scene.objects if o.type=='MESH' and not o.hide_render]
trees={o.name:tree(o) for o in parts}


import json
from pathlib import Path
report={}
for key,side in [('e','LH'),('E','RH')]:
 rail=side+' pressed box rail'
 cheeks=[key+' E '+s+' pressed cheek' for s in ['inner','outer']]
 gusset=key+' closed end gusset'
 welds=[n for n in trees if n.startswith(side+' radius support top weld')]
 assert len(welds)==2
 for n in cheeks+[gusset]+welds:
  bm=bmesh.new()
  bm.from_mesh(bpy.data.objects[n].data)
  assert all(e.is_manifold for e in bm.edges),n
  bm.free()
  hits={m for m in trees if m!=n and trees[n].overlap(trees[m])}
  if n==gusset:
   assert hits==set(cheeks),hits
  elif n in cheeks:
   doubler=key+' '+('inner' if n==cheeks[0] else 'outer')+' pivot reinforcement'
   assert hits-set(welds)=={gusset,doubler} and len(hits)==3,hits
  else:
   assert rail in hits and len(hits)==2 and hits.intersection(cheeks),hits
  report[n]=sorted(hits)

# Reuse the suspension screen's rigid arm approximation for each front row.
import csv
from mathutils import Vector as V, Matrix
root=Path(__file__).resolve().parents[1]
P={(a,k):V(list(map(float,row[:3]))) for a,k,*row in list(csv.reader((root/"data/current_design_points_mm.csv").open(encoding="utf-8-sig")))[1:]}
rows=list(csv.DictReader((root/'validation/kinematics.csv').open(encoding='utf-8-sig')))
for key,side in [('e','LH'),('E','RH')]:
 fixed={n:trees[n] for n in [key+' E inner pressed cheek',key+' E outer pressed cheek',key+' closed end gusset',side+' pressed box rail',side+' lower seam']}
 a,b=[P["front radius arm",side+" "+n] for n in ("frame","aft")]
 arm=bpy.data.objects[side+" | forged leading arm"]
 points=[arm.matrix_world@v.co*1000-a for v in arm.data.vertices]
 faces=[p.vertices[:] for p in arm.data.polygons]
 count=0
 for state in rows:
  if state["axle"]!="Front":continue
  R=Matrix([[float(state[f"r{i}{j}"]) for j in range(3)] for i in range(3)])
  C=V((0,-1693.2,94))
  offset=V([float(state[k]) for k in ("dx","dy","heave")])
  rotation=(b-a).rotation_difference(C+offset+R@(b-C)-a)
  moved=BVHTree.FromPolygons([a+rotation@p for p in points],faces)
  collisions=[n for n,t in fixed.items() if moved.overlap(t)]
  assert not collisions,(collisions,state['heave'],state['roll'])
  count+=1
 assert count>0
 report[side+' clear front rows']=count
 print(side,count,'arm poses clear')
(Path(__file__).resolve().parents[1]/'validation/radius16.json').write_text(json.dumps(report,indent=2))

