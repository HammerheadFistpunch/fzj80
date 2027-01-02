import bpy,bmesh
from mathutils.bvhtree import BVHTree
def tree(o):return BVHTree.FromPolygons([o.matrix_world@v.co*1000 for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
parts=[o for o in bpy.context.scene.objects if o.type=='MESH' and not o.hide_render]
trees={o.name:tree(o) for o in parts}
xm=[n for n in trees if n.startswith(('51203','LH 51321','RH 51321'))]
bad=[]
for n in xm+['LH pressed box rail','RH pressed box rail']:
 bm=bmesh.new();bm.from_mesh(bpy.data.objects[n].data)
 if any(not e.is_manifold for e in bm.edges):bad.append((n,sum(not e.is_manifold for e in bm.edges)))
 bm.free()
import json
from pathlib import Path
from mathutils import Vector as V
upper='51203 | Upper pressing'
lower='51203 | Lower pressing'
assert not bad,bad
assert not trees[upper].overlap(trees[lower])
def pick(s):return [n for n in xm if s in n]
def center(n):
 o=bpy.data.objects[n]
 return sum((o.matrix_world@V(v)*1000 for v in o.bound_box),V())/8
assert len(pick('Bent L bracket'))==2
assert len(pick('M12 shank'))==8
assert len(pick('Captive nut'))==8
assert len(pick('Rail pad'))==4
def contacts(a,b):return bool(trees[a].overlap(trees[b]))
for n in pick('Spot weld'):
 assert contacts(n,upper) and contacts(n,lower),n
# Distinguish weld penetration into parent material from unintended interference.
outside=[(n,b) for n in xm for b in trees if b not in xm and contacts(n,b) and not ('weld' in n.lower() and 'pressed box rail' in b)]
assert not outside,outside
for n in [upper,lower]:
 for b in pick('Bent L bracket')+pick('M12 shank')+pick('Rail pad'):
  assert not contacts(n,b),(n,b)
positions=[]
for n in pick('M12 shank'):
 q=center(n)
 outer=abs(q.x)>330
 side='LH' if q.x>0 else 'RH'
 support=side+(' pressed box rail' if outer else ' 51321B | Bent L bracket')
 layers=[upper,lower,support]
 if outer:layers.append(min(pick('Rail pad'),key=lambda k:(center(k)-q).length))
 nut=min(pick('Captive nut'),key=lambda k:(center(k)-q).length)
 assert (center(nut)-q).xy.length<.03 and not contacts(n,nut)
 for b in layers:
  assert not contacts(n,b),(n,b)
  # A center ray must pass, while a ray beside the bore must meet the steel.
  c=V((q.x,q.y,119))
  assert trees[b].ray_cast(c,(0,0,1),27)[0] is None,(n,b)
  assert trees[b].ray_cast(c+V((0,8,0)),(0,0,1),27)[0] is not None,(n,b)
 positions.append([round(q.x,2),round(q.y,2),support])
assert sum('rail' in s for x,y,s in positions)==4
studs=pick('mount | Stud')
studs=[n for n in studs if n.endswith('Stud') or 'Stud.' in n]
assert len(studs)==2 and abs((center(studs[0])-center(studs[1])).length-98)<.01
for n in studs:assert not contacts(n,upper)
out=dict(bolt_xy_mm=positions,spot_welds=len(pick('Spot weld')),mount_studs_mm=98,external_interference=outside,nonmanifold=bad)
def z_at(n,x,y):
 hit=trees[n].ray_cast((x,y-624.69017,260),(0,0,-1))[0]
 assert hit is not None,(n,x,y)
 return hit.z
floor=[z_at(upper,x,y) for x in range(-147,-108,2) for y in range(27,60,2)]
assert max(floor)<105 and min(floor)>102
wing='51203 mount | Double bent V bridge'
from math import atan,degrees
angles=[degrees(atan((z_at(wing,s*80,0)-z_at(wing,s*55,0))/25)) for s in (-1,1)]
assert all(abs(t-16)<.1 for t in angles)
out.update(wing_angles=angles,relief_max_z=max(floor),relief_min_z=min(floor))
print(out,flush=True)
(Path(__file__).resolve().parents[1]/'validation/crossmember15.json').write_text(json.dumps(out,indent=2))

