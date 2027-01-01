def tree(o):
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
orig=[o for o in original if o.type=='MESH' and not o.hide_render ]
ts={o:tree(o) for o in orig+objects}
hits=[];bad=[]
for i,o in enumerate(objects+drives):
 bm=bmesh.new();bm.from_mesh(o.data)
 if any(not e.is_manifold for e in bm.edges):bad.append(o.name)
 bm.free()
 for b in (orig+objects[:i] if o in objects else [v for v in orig if v not in drives]):
  if o in objects and b.get('front_part')==o['front_part']:continue
  if ts[o].overlap(ts[b]):hits.append((o.name,b.name))
print('built',len(objects),'bad',bad,flush=True)
(O/'touch.json').write_text(json.dumps(hits))
with (O/'Geometry_mm.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['Group','Feature','X','Y','Z','Bore','Axis','Basis']);w.writerows(data)
cache={o:[o.matrix_world@v.co for v in o.data.vertices] for o in ts}
def nearest(A,B):
 return min((round(1000*ts[b].find_nearest(v)[3],3),a.name,b.name) for aa,bb in [(A,B),(B,A)] for a in aa for b in bb for v in cache[a])
gaps={}
for grp,keys in [('01',('F RH radius clevis','F RH leading arm front','RH forward','RH | forged leading')),('01',('F Banjo','F Oil fill','F Pressed shoulder')),('02',('RH | forged leading','LH | forged leading')),('02',('F Cast pinion','F Pinion','F Propeller','F Companion neck')),('02',('F ',)),('02',('F RH welded sway','F LH welded sway')),('02',('F RH shock stem','F LH shock stem')),('06 Steering damper radiator',('51201A',))]+[('07 Coil '+side,(key,)) for side in ['LH','RH'] for key in [side+' upper spring isolator','F '+side+' lower coil pan']]:
 gaps[grp+' vs '+(keys[0] if keys!=('F ',) else 'F assembly')]=nearest([o for o in objects if o.name.startswith(grp)],[o for o in orig if (o in drives and o.name.startswith('F '))] if keys==('F ',) else [o for o in orig if o.name.startswith(keys)])
for a,b in [('05','09'),('05','01'),('01 formed','09'),('01','F RH lower coil'),('09','F RH lower coil')]:
 A=[o for o in objects if o.name.startswith(a.replace('01 formed','01 Panhard formed'))]
 B=[o for o in orig+objects if o.name.startswith(b)]
 gaps[a+' vs '+b]=nearest(A,B)
(O/'gaps.json').write_text(json.dumps(gaps,indent=2))
hidden=[o for o in orig+objects if 'EPC_reference' in o or o.get('front_part','').startswith('07')]
for o in hidden:o.hide_render=True
hidecases=[o for o in orig+objects if not o.hide_render and o not in drives and not any(n in o.name for n in ['Differential flange','Carrier mounting register','Carrier gasket','Carrier fastener'])]
for o in hidecases:o.hide_render=True
view('FrontProfile',(.72,-1.561,.094),(-.198,-1.561,.094),.51,1270,820)
view('RearProfile',(.78,1.011,.094),(-.108,1.011,.094),.51,1270,820)
view('FrontCase',(-.91,-1.075,.47),(-.197,-1.569,.11),.495,1420,970)
view('RearCase',(-.83,.38,.39),(-.13,1.026,.093),.565,1420,970)
for o in hidecases:o.hide_render=False
hide_links=[o for o in objects if o.name.startswith(('06 ','03 '))]
for ob in hide_links:ob.hide_render=True
view('Plan',(-.103,-1.829,1.21),(-.103,-1.829,.15),1.29,1840,810)
view('Bends',(-.465,-2.73,.836),(-.34,-1.805,.143),.705,1600,840)
for ob in hide_links:ob.hide_render=False
view('Linkage',(-.17,-3.4,.68),(-.17,-1.805,.137),1.02,1720,780)
for o in objects:
 if o.name.startswith('05 '):o.hide_render=True
view('Mount',(-.31,-2.32,-.143),(-.452,-1.78,.141),.426,1380,870)
for o in objects:
 if o.name.startswith('05 '):o.hide_render=False
view('UnderPinion',(0,.55,.12),(0,-1.64,.108),1.81,1810,700)
view('Steering',(-1.07,.51,1.42),(0,-1.67,.112),1.97,1800,920)
view('FrontAxis',(-.198,-.25,.094),(-.198,-1.62,.094),.61,1280,830)
view('RearAxis',(-.108,-.18,.094),(-.108,1.04,.094),.61,1280,830)
view('High',(.24,-.52,-.16),(-.18,-1.56,.128),.78,1450,880)
view('Low',(-.54,.01,-.16),(-.108,1.02,.08),.84,1450,880)
for o in hidden:o.hide_render=False
hidden=[o for o in orig+objects if 'EPC_reference' in o or o.get('front_part','').startswith(('01','06','07')) or o.name.startswith(('F Banjo','F Pressed','F Oil','F Track','F RH lower','F RH spring','F RH pan','F RH shock','F RH stem','F RH radius','F RH leading','F RH welded','F RH clevis','RH ','F RH swivel neck'))]
for o in hidden:o.hide_render=True
hide2=[o for o in orig+objects if not o.hide_render and not o.name.startswith(('08 RH','F RH knuckle','F RH trunnion','F RH kingpin','F RH swivel ball','02 Tie rod RH','05 Drag link RH'))]
for o in hide2:o.hide_render=True
view('Knuckle',(-.13,-1.675,.218),(-.63,-1.692,.085),.53,1320,770)
view('Forging',(-.28,-1.34,-.48),(-.63,-1.692,.061),.56,1350,870)
hide3=[o for o in orig+objects if not o.hide_render and not o.name.startswith('08 RH') or o.name.endswith(('bearing housing','outer race')) and not o.hide_render]
for o in hide3:o.hide_render=True
view('Kingpin',(-.63,-1.14,.094),(-.63,-1.69,.094),.358,1300,1030)
view('Twist',(-.246,-1.262,.258),(-.639,-1.692,.082),.49,1450,950)
for o in hide3:o.hide_render=False
for o in hide2:o.hide_render=False
for o in hidden:o.hide_render=False
cam=view('Front',(.78,-5.6,-.41),(0,-1.8,.221),1.98,1850,950)
view('Passenger',(-.84,-2.7,.005),(-.372,-1.814,.126),.79,1450,950)
view('Below',(.42,-2.75,-2.18),(0,-1.8,.14),2.08,1720,945)
view('Gear',(.99,-2.61,.59),(.364,-1.915,.32),.686,1380,1020)
view('Tie',(-.82,-.48,-.41),(0,-1.56,.085),1.82,1700,840)
view('Clearance',(-.36,-2.35,.93),(-.35,-1.79,.133),.59,1340,900)
bpy.ops.object.select_all(action='DESELECT')
for ob in objects: ob.select_set(True)
bpy.ops.wm.obj_export(filepath=str(O/'Front_parts.obj'),export_selected_objects=True,forward_axis='Y',up_axis='Z')
bpy.ops.object.select_all(action='DESELECT')
for ob in drives:ob.select_set(True)
bpy.ops.wm.obj_export(filepath=str(O/'Pinions.obj'),export_selected_objects=True,forward_axis='Y',up_axis='Z')
bpy.ops.object.select_all(action='DESELECT')
viewport((0,-1.76,.25),1.45,cam);scene.camera=cam
for ref in json.loads((O/'native_fit.json').read_text())['flexbodies'][1:]:
 n,gr,xf=ref
 anchor=bpy.data.objects.new(n+' | native reference',None);root.objects.link(anchor);anchor.empty_display_size=.02
 anchor.location=[xf['pos'][a] for a in 'xyz'];anchor.rotation_euler.z=radians(xf['rot']['z'])
 anchor['mesh']=n;anchor['node group']=gr[0];anchor.hide_viewport=True
scene.render.filepath='//Front.png'
bpy.ops.wm.save_as_mainfile(filepath=str(O/'J80_Front_Suspension_07.blend'),compress=True)
