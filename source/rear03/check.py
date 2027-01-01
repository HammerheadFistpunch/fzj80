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
print(results)
(O/'J_check.json').write_text(json.dumps(results,indent=2))
for o in bpy.context.scene.objects:
 if o.type=='MESH':o.hide_render=not o.name.startswith('J ')
s=bpy.context.scene
s.camera=bpy.data.objects['Straight'];s.render.filepath='//Detail.png';bpy.ops.render.render(write_still=True)
