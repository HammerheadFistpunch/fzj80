"""Install the repaired STL using the Complete 11 pose, in scan millimetres."""
def install_scan():
 import numpy as np
 parent=bpy.data.collections['HF2AV | transfer and mounting']
 for name in ['12 | Case castings','12 | Selector and fittings']:
  collection=bpy.data.collections.get(name)
  if collection:
   for ob in list(collection.objects):
    me=ob.data;bpy.data.objects.remove(ob,do_unlink=True)
    if not me.users:bpy.data.meshes.remove(me)
   bpy.data.collections.remove(collection)
 a=np.load(P.parents[1]/'data/hf2av_filled.npz')
 A=V((0,cos(radians(4)),-sin(radians(4))));B=-X;C=A.cross(B)
 origin=bpy.data.objects['Front prop case pivot'].matrix_world.translation*1000+184*A
 vs=(a['v'].astype('float64')-[0,182,-158])@np.array([A,B,C])+np.array(origin)
 me=bpy.data.meshes.new('HF2AV | original STL with boundary patches')
 me.from_pydata((vs*.001).tolist(),[],a['f'].tolist());me.update()
 ob=bpy.data.objects.new('HF2AV repaired scan',me);parent.objects.link(ob)
 me.materials.append(mat('HF2AV | cast aluminium',(.36,.387,.396)))
 me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),dtype=bool))
 attr=me.attributes.new('scan_patch','BOOLEAN','FACE')
 attr.data.foreach_set('value',np.arange(len(me.polygons))>=int(a['source']))
 ob['source']='hf2av_aligned.stl'
 ob['repair']='Original coordinates. Select scan_patch to inspect added faces.'
 ob['scope']='Visual reference. Intersecting patch faces remain.'
 bpy.context.view_layer.update()
install_scan()
def hardware13():
 global ax,group,base
 base=V()
 cap=mat('HF2AV | plated heads',(.403,.383,.326))
 for n in ('HF2AV F output','HF2AV R output'):
  data=bpy.data.objects[n].data
  bm=bmesh.new();bm.from_mesh(data)
  bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000001)
  bm.to_mesh(data);bm.free();data.update()

 bpy.context.view_layer.update()
hardware13()
