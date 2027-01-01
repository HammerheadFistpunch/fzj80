import bpy,bmesh,json,csv
from pathlib import Path
from mathutils import Vector as V
D=Path(__file__).parent/'output'
for path in D.glob('*.blend'):
 bpy.ops.wm.open_mainfile(filepath=str(path))
 obs=[o for o in bpy.context.scene.objects if o.get('arm')]
 print(path,len(obs))
 assert len(obs)==24
 for o in obs:
  if 'forged' in o.name:
   bm=bmesh.new();bm.from_mesh(o.data)
   pool=set(bm.verts);queue=[pool.pop()]
   while queue:
    a=queue.pop()
    for e in a.link_edges:
     b=e.other_vert(a)
     if b in pool:pool.remove(b);queue.append(b)
   assert not pool and all(e.is_manifold for e in bm.edges)
   bm.free()
 for name,x,y,z,L in list(csv.reader((D/'Pivots_mm.csv').open()))[1:]:
  o=bpy.data.objects[name.replace(' | ',' ')+' crush tube']
  pts=[o.matrix_world @ v.co *1000 for v in o.data.vertices]
  assert abs(max(p.x for p in pts)-min(p.x for p in pts)-float(L))<.001
  for a,dim in enumerate([x,y,z]):assert abs((max(p[a] for p in pts)+min(p[a] for p in pts))/2-float(dim))<.001
print('Verified saved centers, widths and arm bodies')
