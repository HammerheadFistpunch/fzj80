def tree(o):
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
orig=[o for o in original if o.type=='MESH' and not o.hide_render and o.get('axle')!='R']
ts={o:tree(o) for o in orig+objects}
hits=[];bad=[];blocked=[]
for o in objects:
 bm=bmesh.new();bm.from_mesh(o.data)
 if any(not e.is_manifold for e in bm.edges):bad.append(o.name)
 bm.free()
 for b in orig:
  if ts[o].overlap(ts[b]):hits.append((o.name,b.name))
for name,x,y,z,L in rows:
 for o,t in ts.items():
  for i in range(9):
   start=V((x-46,y+(8.9 if i else 0)*cos(i*pi/4),z+(8.9 if i else 0)*sin(i*pi/4)))*.001
   if t.ray_cast(start,X,.092)[0]!=None:blocked.append((name,o.name));break
for k in [-1,1]:
 for r in [11,14,20,28]:
  vec=V((.3985,-.855,.105+r*.001))
  print('frame face',k,r,[(o.name,round(t.ray_cast(vec,X*k,.05)[3]*1000,3)) for o,t in ts.items() if o in orig and t.ray_cast(vec,X*k,.05)[0]!=None])
res=dict(nonmanifold=bad,contacts=hits,bore_conflicts=blocked)
print(res,flush=True)
(O/'Static_fit.json').write_text(json.dumps(res,indent=2))
for sg,root in zip([1,-1],roots):
 emp=bpy.data.objects.new(root.name+' | pivot',None);root.objects.link(emp)
 emp.empty_display_size=.04;emp.location=(sg*.3985,-.855,.105)
 for ob in list(root.all_objects):
  if ob==emp:continue
  c=sum((V(x) for x in ob.bound_box),V())/8
  for v in ob.data.vertices:v.co-=c
  ob.data.update();ob.parent=emp;ob.location=c-emp.location
bpy.context.view_layer.update()
# Optional fitted hardware, separate from the axle and standalone arm exports.
group=col('J80 | Axle pivot hardware')
fast=[]
for name,x,y,z,L in rows:
 if 'frame' in name:continue
 ax,key=name.split()
 q=V((x,y,z));a=X*(1 if x>0 else -1)
 fast.extend([turn(key+' pivot shaft',q,a,[(-46,8),(-45,9),(51,9),(52,8)],cast,48),
 turn(key+' head',q,-a,[(33.5,13),(35,15.4),(44,15.4),(46,13)],cast,6),
 turn(key+' lock nut',q,a,[(33.5,13),(35,15.4),(47,15.4),(48.5,13),(48.5,9.1),(33.5,9.1)],cast,6,True)])
 for j in [-1,1]:fast.append(ring(key+' pivot washer',q+j*a*32.5,a,9.1,17,2.2,steel))
for o in fast:
 objects.remove(o);del o['arm'];o['hardware']=o.name[:2]
 center=sum((V(x) for x in o.bound_box),V())/8
 for v in o.data.vertices:v.co-=center
 o.location=center;o.data.update()
bpy.context.view_layer.update()
conflicts=[]
for o in fast:
 t=tree(o)
 for b in orig+objects:
  if 'radius clevis cheek' not in b.name and t.overlap(ts[b]):conflicts.append([o.name,b.name])
res['hardware_intersections_excluding_seats']=conflicts
(O/'Static_fit.json').write_text(json.dumps(res,indent=2))
print('hardware check',conflicts,flush=True)
view('Frame_eye',(.23,-1.064,-.033),(.3985,-.877,.103),.359,1300,940)
cam=view('Installed',(1.5,-.5,-1.25),(0,-1.32,.12),2.25,1700,1100)
view('Bridge',(-.02,-1.54,-.39),(-.397,-1.68,.048),.49,1360,910)
viewport((0,-1.32,.12),1.7,cam);scene.camera=cam
bpy.ops.wm.save_as_mainfile(filepath=str(O/'J80_Frame12_Axles07_Arms02.blend'),compress=True)
for ob in original:bpy.data.objects.remove(ob,do_unlink=True)
for c in list(scene.collection.children):
 if c not in roots:scene.collection.children.unlink(c)
for o in objects:o.select_set(True)
bpy.ops.wm.obj_export(filepath=str(O/'J80_Radius_Arms_02.obj'),export_selected_objects=True,forward_axis='Y',up_axis='Z')
bpy.ops.object.select_all(action='DESELECT')
cam=view('Pair',(2,-1.7,2.1),(0,-1.31,.09),1.38,1580,1120)
viewport((0,-1.31,.09),1.14,cam)
roots[1].hide_render=True
view('Eye_detail',(.72,-1.94,.22),(.397,-1.686,.057),.398,1350,880)
view('Arm', (1.7,-1.53,.42),(.398,-1.31,.057),1.12,1850,690)
view('Profile',(1.9,-1.31,.085),(.398,-1.31,.057),1.10,1800,530)
roots[1].hide_render=False;scene.camera=cam
bpy.ops.wm.save_as_mainfile(filepath=str(O/'J80_Radius_Arms_02.blend'),compress=True)
