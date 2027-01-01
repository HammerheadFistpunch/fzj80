import bpy,math
from mathutils import Vector as V
pts=[]
for n in ('R Pinion seal','R Pinion nut'):
 o=bpy.data.objects[n]
 v=[o.matrix_world@a.co for a in o.data.vertices];pts.append(sum(v,V())/len(v))
d=pts[1]-pts[0]
print(pts,math.degrees(math.atan2(d.z,-d.y)))
