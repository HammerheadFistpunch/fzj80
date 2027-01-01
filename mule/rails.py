"""Collect symmetric rail sections from the built Blender chassis, in mm."""
import bpy,json
from pathlib import Path
o=bpy.data.objects["LH pressed box rail"]
vs=[o.matrix_world@v.co*1000 for v in o.data.vertices]
lo=min(v.y for v in vs)
hi=max(v.y for v in vs)
stations=[lo+6,-2090,-1830,-1570,-1310,-1040,-800,-480,-170,150,435,710,955,1190,1430,1690,hi-6]
rows=[]
for y in stations:
    p=[v for v in vs if abs(v.y-y)<25]
    assert p,y
    row=[y,min(v.x for v in p),max(v.x for v in p),min(v.z for v in p),max(v.z for v in p)]
    rows.append([round(v,2) for v in row])
print(rows)
Path(__file__).with_name("rails.json").write_text(json.dumps(rows)+"\n")
