for ob in original:
 if 'illustrative spring' in ob.name:ob.hide_render=True;ob.hide_set(True)
scene.render.engine='BLENDER_WORKBENCH'
sh=scene.display.shading;sh.light='STUDIO';sh.color_type='MATERIAL';sh.studio_light='paint.sl';sh.show_cavity=True;sh.cavity_type='BOTH';sh.curvature_ridge_factor=1.45;sh.curvature_valley_factor=1.55;sh.show_shadows=False;sh.show_specular_highlight=True;sh.background_type='WORLD';scene.world.color=(.84,.868,.89)
scene.display.render_aa='16';scene.render.film_transparent=False;scene.render.image_settings.file_format='PNG'
bpy.ops.object.select_all(action='DESELECT')
# Give components local origins without changing their world-space surfaces
for ob in objects:
 c=sum((V(x) for x in ob.bound_box),V())/8
 for vert in ob.data.vertices:vert.co-=c
 ob.location=c
 ob.data.update()
for ix,root in enumerate(roots):
 emp=bpy.data.objects.new(root.name+' | center',None);root.objects.link(emp);emp.empty_display_type='PLAIN_AXES';emp.empty_display_size=.09
 emp.location=V((0,-1.6932 if ix==0 else 1.1568,.094))
 for ob in list(root.all_objects):
  if ob==emp:continue
  ob.parent=emp;ob.location-=emp.location
bpy.context.view_layer.update()
def view(title,pos,at,scale,w=1800,h=800):
 ca=bpy.data.cameras.new(title);o=bpy.data.objects.new(title,ca);scene.collection.objects.link(o)
 ca.type='ORTHO';ca.ortho_scale=scale;ca.clip_start=.005;ca.clip_end=100
 o.location=pos;o.rotation_euler=(V(at)-o.location).to_track_quat('-Z','Y').to_euler();scene.camera=o
 scene.render.resolution_x=w;scene.render.resolution_y=h;scene.render.resolution_percentage=100
 scene.render.filepath=str(O/(title+'.png'));bpy.ops.render.render(write_still=True)
 return o
def viewport(at,dist,cam):
 for sc in bpy.data.screens:
  for ar in sc.areas:
   if ar.type=='VIEW_3D':
    sp=ar.spaces.active;sp.overlay.show_overlays=False;sp.clip_start=.001;sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True;sp.shading.cavity_type='BOTH';sp.region_3d.view_location=at;sp.region_3d.view_distance=dist;sp.region_3d.view_rotation=cam.rotation_euler.to_quaternion();sp.region_3d.view_perspective='ORTHO'
cam=view('Frame_fit',(4,-5,3.6),(0,-.04,.28),5.45,1900,1300)
viewport((0,-.04,.28),3.7,cam)
bpy.ops.wm.save_as_mainfile(filepath=str(O/'J80_Frame12_Axles07.blend'),compress=True)
for o in original:bpy.data.objects.remove(o,do_unlink=True)
for c in list(scene.collection.children):
 if c not in roots:scene.collection.children.unlink(c)
for i,(y,sg) in enumerate([(-1.6932,1),(1.1568,-1)]):
 name=['Front','Rear'][i];roots[1-i].hide_render=True
 for ob in roots[i].all_objects:
  if ob.type=='MESH':ob.select_set(True)
 bpy.ops.wm.obj_export(filepath=str(O/(name+'_Axle_07.obj')),export_selected_objects=True,forward_axis='Y',up_axis='Z')
 bpy.ops.object.select_all(action='DESELECT')
 cam=view(name+'_carrier',(-1.25*sg,y+3.85*sg,1.88),(0,y,.095),1.974)
 view(name+'_bowl',(1.04*sg,y-3.3*sg,1.22),(0,y,.09),1.97)
 cx=-.198 if i==0 else -.108
 view(name+'_housing',(cx+.36*sg,y-1.15*sg,.333),(cx,y-.055*sg,.094),.546,1440,920)
 view(name+'_face',(cx,y-1.25*sg,.094),(cx,y,.094),.52,1440,920)
 view(name+'_below',(.84,y+sg*2.7,-1.8),(0,y,.074),1.99)
 view(name+'_end',(-1.58,y+sg*1.14,.69),(-.553,y,.125),.87,1360,940)
 if i==0:
  view('Front_sway',(-.89,-1.13,.425),(-.402,-1.59,.144),.269,1500,1120)
  view('Front_mounts',(-.89,-.97,.64),(-.443,-1.624,.105),.51,1530,1180)
  view('Front_stem',(-.93,-.88,-.23),(-.455,-1.626,.095),.49,1450,1040)
  view('Front_overhead',(-.455,-1.61,1.1),(-.455,-1.65,.094),.51,1450,1060)
 if i==1:
  view('Rear_pin',(-.29,.27,.12),(-.57,1.11,.045),.53,1400,1060)
  view('Rear_box',(-.32,2.07,-.17),(-.57,1.13,.045),.53,1400,1060)
 roots[1-i].hide_render=False
scene.camera=cam
viewport((0,-.275,.094),2.52,cam)
bpy.ops.wm.save_as_mainfile(filepath=str(O/'J80_Axles_07.blend'),compress=True)
