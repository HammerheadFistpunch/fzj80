import bpy,numpy as np,heapq,math
from mathutils.bvhtree import BVHTree
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
(root/'build').mkdir(exist_ok=True)
raw=np.memmap(sys.argv[sys.argv.index('--')+1],dtype='3f4,(3,3)f4,u2',offset=84)['f1']
v,f=np.unique(raw.reshape(-1,3),axis=0,return_inverse=True)
f=f.reshape(-1,3)
a=f.ravel();b=np.roll(f,-1,axis=1).ravel()
keys=np.minimum(a,b).astype('int64')*len(v)+np.maximum(a,b)
_,i,c=np.unique(keys,return_index=True,return_counts=True)
i=i[c==1];a,b=a[i],b[i]
nxt=dict(zip(b.tolist(),a.tolist()));prev={j:i for i,j in nxt.items()}
assert len(nxt)==len(a) and set(nxt)==set(prev)
def sub(a,b):return (a[0]-b[0],a[1]-b[1],a[2]-b[2])
def dot(a,b):return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def unit(a):
 d=math.sqrt(dot(a,a)) or 1
 return (a[0]/d,a[1]/d,a[2]/d)
P=v.tolist()
normals={}
edges=set()
for i,j,k in f[np.isin(f,a).sum(1)>=2].tolist():
 for x,y in ((i,j),(j,k),(k,i)):
  if x in nxt and y in nxt:
   edges.add((min(x,y),max(x,y)))
   if nxt[y]==x:normals[y]=unit(cross(sub(P[j],P[i]),sub(P[k],P[i])))
assert len(normals)==len(a)
patch=[];loops=0;fails=[];groups=[]
src=f.tolist()
tree=BVHTree.FromPolygons(P,src,all_triangles=True)
def clash(i,j,k):
 t=BVHTree.FromPolygons([P[i],P[j],P[k]],[(0,1,2)],all_triangles=True)
 return sum(set(src[x]).isdisjoint((i,j,k)) for x,_ in tree.overlap(t))

import random
rng=random.Random(13)
def localcost(new):
 t=BVHTree.FromPolygons(P,new,all_triangles=True)
 hits=sum(not set(src[i]).isdisjoint(new[j]) for i,j in tree.overlap(t))
 hits+=sum(not set(new[i]).isdisjoint(new[j]) for i,j in t.overlap(t) if i<j)
 return hits
while nxt:
 start=next(iter(nxt));loop=[start]
 while nxt[loop[-1]]!=start:loop.append(nxt[loop[-1]])
 loops+=1
 heap=[];startidx=len(patch)
 def add(j):
  i,k=prev[j],nxt[j]
  if (min(i,k),max(i,k)) in edges:return
  u=sub(P[j],P[i]);w=sub(P[k],P[j]);q=sub(P[k],P[i])
  N=cross(u,w)
  if dot(N,N)<1e-16:return
  n=unit(N)
  score=math.sqrt(dot(q,q))*(2.35+dot(unit(u),unit(w))-.63*(dot(n,normals[i])+dot(n,normals[j])))
  if attempt:score*=rng.uniform(.55,1.65)
  heapq.heappush(heap,(score,i,j,k,n))
 oldnorm={j:normals[j] for j in loop}
 winner=None
 for attempt in range(6 if len(loop)>25 else 1):
  added=[];heap=[]
  for ii,j in enumerate(loop):
   prev[j]=loop[ii-1];nxt[loop[ii-1]]=j;normals[j]=oldnorm[j]
  del patch[startidx:]
  for j in loop:add(j)
  left=len(loop)
  while left>3 and heap:
   cost,i,j,k,n=heapq.heappop(heap)
   if j not in nxt or prev[j]!=i or nxt[j]!=k:continue
   if (min(i,k),max(i,k)) in edges:continue
   if cost<1e5:
    penalty=clash(i,j,k)
    if left==4:penalty+=clash(i,k,nxt[k])
    if penalty:
     heapq.heappush(heap,(cost+1e5*penalty,i,j,k,n))
     continue
   patch.append((i,j,k));added.append((min(i,k),max(i,k)));edges.add((min(i,k),max(i,k)))
   del nxt[j],prev[j];nxt[i]=k;prev[k]=i;normals[i]=n
   add(i);add(k);left-=1
  rest=[j for j in loop if j in nxt]
 
  if left==3 and not clash(*rest):patch.append((rest[0],nxt[rest[0]],prev[rest[0]]))
  else:
   fails.append(rest)
   if left==3:patch.append(tuple(rest))
   else:
    center=len(P);P.append(v[rest].mean(0).tolist())
    for j in rest:patch.append((j,nxt[j],center))
 
  new=patch[startidx:]
  if len(loop)<=25:break
  pts=v[np.array(new)]
  area=np.linalg.norm(np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]),axis=1).sum()
  hits=localcost(new)
  cost=hits+area*.02
  if winner is None or cost<winner[0]:winner=(cost,new)
  for e in added:edges.remove(e)
  if not hits:break
 if winner:patch[startidx:]=winner[1]
 groups.append((startidx,len(patch)))
 for j in rest:del nxt[j],prev[j]
print('Boundary loops',loops,'new triangles',len(patch))
F=np.vstack((f,patch)).astype(np.int32)
np.savez(root/'build/opt13.npz',v=np.array(P),f=F,source=len(f))

v=np.array(P);n=len(f);f=F
t=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
pairs=[(i,j) for i,j in t.overlap(t) if j>i and set(f[i]).isdisjoint(f[j])]
print('intersections',len(pairs),'source',sum(j<n for i,j in pairs),'patch faces',len(set(i for p in pairs for i in p if i>=n)),flush=True)
np.save(root/'build/optcoll.npy',np.array(pairs))
