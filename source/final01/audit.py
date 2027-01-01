import bpy,json
from mathutils.bvhtree import BVHTree
from pathlib import Path
o=[o for o in bpy.context.scene.objects if o.type=='MESH' and not o.hide_render]
t={i:BVHTree.FromPolygons([i.matrix_world@v.co for v in i.data.vertices],[p.vertices[:] for p in i.data.polygons]) for i in o}
def select(st):return [i for i in o if i.name.startswith(st)]
groups=[(('F Pinion','F Third','F Carrier'),('01 Panhard','02 Tie rod','05 Drag','Front stabilizer')), (('08 LH knuckle swept','08 RH knuckle swept','08 LH knuckle relay','08 RH knuckle relay'),('LH forward','RH forward','LH aft','RH aft','01 Panhard','F LH welded','F RH welded')), (('Front LH shock reservoir','Front RH shock reservoir','Front LH shock dust','Front RH shock dust'),('07 Coil','F LH','F RH','09 Panhard','Front stabilizer','02 Tie rod','05 Drag'))]
for a,b in groups:
 for i in select(a):
  hits=[j.name for j in select(b) if t[i].overlap(t[j])]
  if hits:print(i.name,hits)
print('MESH COUNT',len(o))
for i in select(('07 Coil','J80   /   Front axle')):
 print(i.name,i.parent.name if i.parent else None,[(k.name) for k in i.data.shape_keys.key_blocks] if i.data.shape_keys else None)
