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
 # Four existing 12.5 mm slots per side, centered on the actual saddle pattern.
 group=col('12 | Crossmember fasteners',drive_root)
 ax='51203 fastener'
 # Seats follow the pressed returns. Sample the uninterrupted strip beside each slot.
 def surface(n):
  ob=bpy.data.objects[n]
  return BVHTree.FromPolygons([ob.matrix_world@v.co*1000 for v in ob.data.vertices],[f.vertices[:] for f in ob.data.polygons])
 lower=surface('51203 | Removable transmission crossmember lower hat pressing')
 for sign in (-1,1):
  upper=surface(('RH' if sign<0 else 'LH')+' 51321B | Frame-side transmission saddle')
  for dx in (265.87,313.87):
   for dy in (-73,73):
    pt=V((sign*(dx-1.3),-624.69017+dy,132.74))
    turn('M12 shank',pt,Z,[(-5.2,5.85),(24,5.85),(25,5.0)],steel,32)
    soften(cyl('hex head',pt-9.1*Z,Z,10.97,7.8,bolt,6),.56)
    for lo in [True,False]:
     def seat(offset):
      start=V((sign*(dx-13),pt.y+offset,100 if lo else 165))
      return (lower if lo else upper).ray_cast(start,Z if lo else -Z)[0].z+(-.10 if lo else .10)
     rings=[]
     for r,flat in [(6.2,True),(12.15,True),(12.15,False),(10,False),(8,False),(6.2,False)]:
      rings.append([V((pt.x+d.x,pt.y+d.y,(127.54 if lo else 144.14) if flat else seat(d.y))) for d in orbit(Z,r,64)])
     wrap('lower washer' if lo else 'upper washer',rings,cap,False,True)
    soften(ring('hex nut',pt+16.4*Z,Z,7.0,10.97,10,bolt,6),.55)
    for dz in (22,23.5):ring('thread',pt+dz*Z,Z,5.5,6,.55,light,32)
 bpy.context.view_layer.update()


hardware13()
