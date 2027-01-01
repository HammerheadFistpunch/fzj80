import bpy,math
from pathlib import Path
from mathutils import Vector
from math import pi,cos,sin
P=Path(bpy.data.filepath).parent
scene=bpy.context.scene;scene.render.resolution_x=1280;scene.render.resolution_y=860;scene.render.resolution_percentage=100
scene.display.render_aa='16'
def view(name,pos,at,scale):
 c=scene.camera;c.location=pos;c.rotation_euler=(Vector(at)-c.location).to_track_quat('-Z','Y').to_euler();c.data.ortho_scale=scale
 scene.render.filepath=str(P/(name+".png"));bpy.ops.render.render(write_still=True)
scene.render.resolution_x=900;scene.render.resolution_y=650
import bmesh
from mathutils.bvhtree import BVHTree
dg=bpy.context.evaluated_depsgraph_get()
for o in list(scene.objects):
 if 'front stabilizer |' not in o.name:continue
 bm=bmesh.new();bm.from_mesh(o.data)
 assert all(e.is_manifold for e in bm.edges)
 tree=BVHTree.FromObject(o,dg)
 for ob in scene.objects:
  if ob.type!='MESH' or "illustrative" in ob.name or ob==o:continue
  hits=tree.overlap(BVHTree.FromObject(ob,dg))
  if hits:print('CONTACT',o.name,ob.name,len(hits),sorted(set(round(o.data.polygons[i].center.y,3) for i,j in hits)))
 print('VOLUME',bm.calc_volume()*1e6)
 bm.free()
scene.camera.data.clip_start=.001
view('Outer',(.045,-1.57,.46),(.30,-1.32,.25),.236)
view('Under',(.21,-1.43,-.14),(.30,-1.32,.25),.225)
for side,s in [('LH',1),('RH',-1)]:
 rail=bpy.data.objects[side+' pressed box rail']
 cup=bpy.data.objects[side+' front stabilizer | single shear cup']
 for j in range(101):
  u=j/100
  for dy,dz in [(-.028969,.0412+.028*u),(.028969,.0412+.028*u),(-.028969+.057938*u,.0696)]:
   pos=(s*.321,-1.32+dy,.22841+dz)
   hit,point,_,_=rail.ray_cast(pos,(s,0,0),distance=.005)
   assert hit and abs(abs(point.x)-.3248333)<.00001,(side,dy,dz,point)
   assert cup.ray_cast((s*.326,pos[1],pos[2]),(-s,0,0),distance=.002)[0]
  assert cup.ray_cast((s*.30,-1.344+.048*u,.22841),(0,0,1),distance=.060)[0]
  assert not cup.ray_cast((s*.30,-1.344+.048*u,.22841),(0,0,-1),distance=.060)[0]
 print(side,'three seams continuous at 101 samples each, roof and bottom checks passed')
