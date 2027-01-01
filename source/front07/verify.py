import bpy,math,bmesh,json
from mathutils import Vector as V
from pathlib import Path
o=bpy.context.scene.objects
def vertices(n):
 a=o[n];return [a.matrix_world@v.co*1000 for v in a.data.vertices]
def ctr(n):
 vs=vertices(n);return sum(vs,V())/len(vs)
checks={}
for s,side in [(-1,'RH'),(1,'LH')]:
 prefix='08 '+side+' knuckle '
 a,b=[ctr(prefix+n+' outer race') for n in ['lower','upper']]
 v=b-a
 sai=math.degrees(math.atan2(-s*v.x,v.z));caster=math.degrees(math.atan2(v.y,v.z))
 assert abs(sai-13)<.001 and abs(caster-3)<.001
 levels={}
 for name in (['front','rear'] if s<0 else ['rear']):
  vs=vertices(prefix+name+' machined land')
  z=max(x.z for x in vs)
  assert sum(abs(x.z-z)<.001 for x in vs)==128
  levels[name]=round(z,3)
 checks[side]=dict(sai_deg=round(sai,4),caster_deg=round(caster,4),land_z_mm=levels)
 for name in ['swivel ball','knuckle casting']:
  bm=bmesh.new();bm.from_mesh(o['F '+side+' '+name].data);assert all(e.is_manifold for e in bm.edges),name;bm.free()
tube=vertices('02 Tie rod cross tube')
checks['lowest_tube_station_z_mm']=round(min(sum(p.z for p in tube[j:j+24])/24 for j in range(0,len(tube),24)),2)
checks['new_meshes']=sum('front_part' in ob for ob in o)
assert all(abs(math.hypot(v.y+1514.2,v.z-75)-15)<.002 for v in tube)
for tag,c,sg,L,dx,dz in [('F',V((-198,-1693.2,94)),1,232,34,50),('R',V((-108,1156.8,94)),-1,257,-34,-50)]:
 def bounds(n):
  return [(min(k),max(k)) for k in zip(*vertices(tag+' '+n))]
 for name in ['Propeller flange','Pinion seal','Companion neck','Pinion nut']:
  x,y,z=bounds(name)
  assert abs(sum(x)/2-c.x-dx)<.02 and abs(sum(z)/2-c.z-dz)<.02,(name,x,z)
  if name=='Propeller flange':
   assert abs(y[int(sg>0)]-c.y-sg*L)<.02
   checks[tag+' flange xyz mm']=[round(sum(x)/2,2),round(y[int(sg>0)],2),round(sum(z)/2,2)]
 x,y,z=bounds('Differential flange')
 assert abs(sum(x)/2-c.x)<.02 and abs(sum(z)/2-c.z)<.02
 for sub in ('Cast pinion snout','Propeller flange','seal lip'):
  assert bounds(sub)[2][1]<z[1],(tag,sub)
 assert ctr(tag+' electric motor').x<c.x
 checks[tag+' flange rim below register top mm']=round(z[1]-bounds('Propeller flange')[2][1],2)
print(checks)
Path('output/angle_check.json').write_text(json.dumps(checks,indent=2))
from mathutils.bvhtree import BVHTree
def tree(a):
 return BVHTree.FromPolygons([a.matrix_world@v.co for v in a.data.vertices],[p.vertices[:] for p in a.data.polygons])
for side,tag in [('Rear','R'),('Front','F')]:
 motor=bpy.data.collections[side+' | E-locker actuator']
 case=tree(o[tag+' Cast pinion snout'])
 print(side,'case interfaces:',[a.name for a in motor.objects if case.overlap(tree(a))])
 if side=='Front':
  samples=[V((x*.001,-1.5142,.075)) for x in range(-496,497)]
  gap=min(case.find_nearest(v)[-1]*1000-15 for v in samples)
  print('Tube axis samples, less OD radius',gap)
  assert gap>0
a=V((-616,-1876.2,133));b=V((410.43,-2024.26,222.8));d=(b-a).normalized()
for n,r in [('relay tube',15.5),('end forging',13),('end forging.001',13)]:
 err=max(abs((v-a).cross(d).length-r) for v in vertices('05 Drag link '+n))
 assert err<.002,(n,err)
checks['drag_collinear']=True
assert not any(a.name.startswith('F Track rod') for a in o)
for prefix,p in [('RH axle',V((-503,-1823.2,162))),('LH chassis',V((316,-1859,193)))]:
 assert (ctr('01 Panhard '+prefix+' sleeve')-p).length<.005
checks['panhard_pivots_checked']=True
for key in ('01 Panhard','09 Panhard'):
 trees=[tree(x) for x in o if x.name.startswith(key)]
 gap=min(t.find_nearest((a+d*i)*.001)[3]*1000-15.5 for t in trees for i in range(58,int((b-a).length-88)))
 print('Drag cylinder to',key,gap)
 checks['drag_tube_to_'+key]=round(gap,2)
 assert gap>0
Path('output/angle_check.json').write_text(json.dumps(checks,indent=2))
