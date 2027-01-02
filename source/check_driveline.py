import bpy,csv,json
from mathutils import Vector as V,Matrix
from mathutils.bvhtree import BVHTree
from pathlib import Path
root=Path(__file__).resolve().parents[1]
poses=list(csv.DictReader((root/'validation/kinematics.csv').open()))
ob=bpy.data.objects
update=bpy.context.view_layer.update
def tree(o):return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
out={}
for k,name,y in [('F','Front',-1693.2),('R','Rear',1156.8)]:
 C=V((0,y,94))*.001
 axle=ob[k+' Propeller flange'].parent;orig=axle.matrix_world.copy()
 def part(n):return ob[name+' prop '+n]
 a=part('axle pivot');b=part('case pivot');male=part('tube carrier');female=part('sliding fork')
 span=female['neutral_joint_span_mm']
 axis=(a.matrix_world.translation-b.matrix_world.translation).normalized()
 tests=[(str(x),Matrix.Translation(axis*(x*.001))) for x in (-63.5,0,63.5)]
 for r in poses:
  if r['axle']!=name or (r['sector'] and float(r['sector'])):continue
  d=V([float(r[q]) for q in ('dx','dy','heave')])*.001
  R=Matrix([[float(r[f'r{i}{j}']) for j in range(3)] for i in range(3)]).to_4x4()
  tests.append((r['heave']+'/'+r['roll'],Matrix.Translation(C+d)@R@Matrix.Translation(-C)))
 parts=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith(name+' prop ')]
 fixed={o:tree(o) for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith(('HF2AV','51203','51205','LH 51321B','RH 51321B'))}
 log=[]
 for i,(label,m) in enumerate(tests):
  axle.matrix_world=m@orig;update()
  d=(a.matrix_world.translation-b.matrix_world.translation).length*1000-span
  assert abs(d-female['extension_mm'])<.005,(label,d,female['extension_mm'])
  assert abs(d)<63.51
  if i<3:assert abs(float(label)-d)<.005
  for z,other in [(female,male),(male,female)]:
   p=z.matrix_world.translation
   assert (p+z.matrix_world.to_3x3().col[2]*(span+d)*.001-other.matrix_world.translation).length<.00001
  trees={o:tree(o) for o in parts};hits=set()
  for o,t in trees.items():
   for q,u in fixed.items():
    if t.overlap(u):hits.add((o.name,q.name))
   if o.parent in (male,female) or 'spider' in o.parent.name or 'flange rotation' in o.parent.name:
    for q,u in trees.items():
     if 'yoke root' in o.name and q.parent in (a,b) and q.name.startswith((name+' prop axle flange',name+' prop case flange')):continue
     if q.parent!=o.parent and t.overlap(u):hits.add((o.name,q.name))
  log.append([label,round(d,3),sorted(hits)])
 axle.matrix_world=orig;update()
 out[name]=log
 print(name,'poses',len(log),'plunge',min(r[1] for r in log[3:]),max(r[1] for r in log[3:]),'hits',set(tuple(h) for r in log for h in r[-1]),flush=True)
(root/'validation/slip11.json').write_text(json.dumps(out,indent=2))

assert not any(row[2] for rows in out.values() for row in rows),out


