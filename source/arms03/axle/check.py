dg=bpy.context.evaluated_depsgraph_get()
trees={o:BVHTree.FromObject(o,dg,epsilon=.000015) for o in objects+frame}
box={o:[(min(q),max(q)) for q in zip(*o.bound_box)] for o in trees}
def touch(a,b):
 if any(x[0]>y[1]+.00002 or y[0]>x[1]+.00002 for x,y in zip(box[a],box[b])):return False
 return bool(trees[a].overlap(trees[b]))
def groups(obs):
 near={o:set() for o in obs}
 for i,a in enumerate(obs):
  for b in obs[:i]:
   if touch(a,b):near[a].add(b);near[b].add(a)
 un=set(obs);out=[]
 while un:
  q=[un.pop()];g=[]
  while q:
   a=q.pop();g.append(a);r=un&near[a];q.extend(r);un-=r
  out.append(sorted(a.name for a in g))
 return sorted(out,key=len,reverse=True)
report={}
for ax in ['F','R']:
 obs=[o for o in objects if o['axle']==ax]
 gg=groups(obs)
 conflicts=[(a.name,b.name) for a in obs for b in frame if touch(a,b)]
 holes=[]
 for o,p,w,L,d in bores:
  if o not in obs:continue
  if o.ray_cast(p-w*L/2,w,distance=L)[0]:holes.append(o.name)
 non=[]
 for o in obs:
  bm=bmesh.new();bm.from_mesh(o.data)
  if any(not e.is_manifold for e in bm.edges):non.append(o.name)
  bm.free()
 wm=sorted([max((abs(v.co.x)*1000 for v in o.data.vertices)) for o in obs if o.name.endswith(' WMS')])
 report[ax]=dict(parts=len(obs),width_mm=round(sum(wm),3),contact_groups=[len(g) for g in gg],separate=gg[1:],frame_intersections=conflicts,blocked_center_rays=holes,nonmanifold=non)
 print(ax,str(report[ax])[:1200],flush=True)
(O/'Static_checks.json').write_text(json.dumps(report,indent=2))
