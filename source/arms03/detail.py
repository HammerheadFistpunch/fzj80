import bpy
from mathutils import Vector as V
from pathlib import Path
scene=bpy.context.scene
O=Path(__file__).parent/'output'
for o in scene.objects:
 if o.type=='MESH':
  o.hide_render=not (o.get('axle')=='F' and not any('wheel end' in c.name for c in o.users_collection) or o.get('hardware')=='LH' or o.get('arm')=='LH')
def render(name,pos,target,scale):
 o=scene.camera;o.location=pos;o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler()
 scene.render.resolution_x=1650;scene.render.resolution_y=790;o.data.ortho_scale=scale
 scene.render.filepath=str(O/(name+'.png'));bpy.ops.render.render(write_still=True)
render('Axle_fit',(1.42,-1.94,.45),(.393,-1.596,.071),.76)
render('Side_fit',(1.42,-1.61,.074),(.393,-1.596,.071),.72)


render('DS_bracket',(.96,-1.29,-.132),(.398,-1.645,.058),.47)
render('DS_outboard',(1.45,-1.59,.033),(.398,-1.637,.066),.50)
