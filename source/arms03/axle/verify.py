from pathlib import Path
import bpy,json,csv
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
D=Path(__file__).parent/'output'
counts={}
for path in sorted(D.glob('*.blend')):
 bpy.ops.wm.open_mainfile(filepath=str(path))
 objs=[o for o in bpy.context.scene.objects if 'axle' in o and o.type=='MESH']
 def pts(o):return [o.matrix_world @ v.co for v in o.data.vertices]
 counts[path.name]={}
 for ax in ['F','R']:
  obs=[o for o in objs if o['axle']==ax]
  w=[max(abs(p.x) for p in pts(o)) for o in obs if o.name.endswith(' WMS')]
  assert abs(sum(w)-1.6129)<.000001
  counts[path.name][ax]=[len(obs),round(sum(w)*1000,3)]
 if 'Frame' in path.name:continue
 vs=[];fs=[]
 for o in objs:
  k=len(vs);vs.extend(pts(o));fs.extend([[i+k for i in p.vertices] for p in o.data.polygons])
 tree=BVHTree.FromPolygons(vs,fs)
 blocked=[];n=0
 for ax,name,x,y,z,d,a,src in list(csv.reader((D/'Pickups_mm.csv').open()))[1:]:
  if not d:continue
  n+=1;origin=V((float(x),float(y),float(z)))*.001
  axis=V([int(c==a) for c in 'XYZ'])
  half=.046 if 'arm' in name else .032 if 'sway clevis' in name else .038 if 'Panhard' in name else .018
  vec=V((1,0,0)) if a!='X' else V((0,1,0))
  for t in [V(),vec,-vec,vec.cross(axis),-vec.cross(axis)]:
   hit=tree.ray_cast(origin-axis*half+t*float(d)*.00045,axis,half*2)
   if hit[0] is not None:
    blocked.append((ax,name,str(hit[0])));break
 counts['pickup_corridors']={'tested':n,'blocked':blocked}
 from math import sin,cos,pi
 samples={}
 for ax,name,x,y,z,d,a,src in list(csv.reader((D/'Pickups_mm.csv').open()))[1:]:
  if ax!='F' or ('shock stud' not in name and 'leading arm' not in name):continue
  origin=V((float(x),float(y),float(z)))*.001
  arm='arm' in name
  axis=V((1,0,0)) if arm else V((0,0,1))
  radial=V((0,1,0))
  for lo,hi in ([(-25,25)] if arm else [(-28,-7),(4,25)]):
   hits=0
   for i in range(64):
    v=radial*cos(i*pi/32)+axis.cross(radial)*sin(i*pi/32)
    for r in range(0,31 if arm else 25,2):
     if tree.ray_cast(origin+(axis*lo+v*r)*.001,axis,(hi-lo)*.001)[0] is not None:hits+=1
   samples[name+str((lo,hi))]=hits
 counts['sampled_clearance_hits']=samples
for p in D.glob('*.obj'):
 xs=[];n=0;w=False
 for line in p.read_text(encoding='utf8').splitlines():
  if line.startswith('o '):
   n+=1;w=line.endswith('_WMS')
  if w and line.startswith('v '):xs.append(float(line.split()[1]))
 counts[p.name]=[n,round((max(xs)-min(xs))*1000,3)]
print(counts)
(D/'Saved_file_checks.json').write_text(json.dumps(counts,indent=2))
