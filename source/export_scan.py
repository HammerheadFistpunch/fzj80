from pathlib import Path
import numpy as np,json
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
root=Path(__file__).resolve().parents[1]
d=np.load(root/'build/opt13.npz');v=d['v'].astype('<f4');f=d['f'];n=int(d['source'])
raw=np.memmap(__import__('sys').argv[1],dtype='3f4,(3,3)f4,u2',offset=84)['f1']
assert np.array_equal(v[f[:n]],raw)
a=f.ravel();b=np.roll(f,1,axis=1).ravel()
assert np.array_equal(np.sort(a.astype('int64')*len(v)+b),np.sort(b.astype('int64')*len(v)+a))
assert len(np.unique(a.astype('int64')*len(v)+b))==len(a)
l=connected_components(coo_matrix((np.ones(len(a)),(a,b)),shape=(len(v),len(v))),directed=False)[1]
use=np.array([(x.min()>-129 and x.max()<298) for x in [v[l==i,0] for i in range(l.max()+1)]])
keep=use[l[f[:,0]]]
print('omit',np.where(~use)[0])
out=np.empty(len(f),dtype='3f4,(3,3)f4,u2');out['f1']=v[f];t=out['f1'];N=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);L=np.linalg.norm(N,axis=1)
assert L.min()>0
out['f0']=N/L[:,None];out['f2']=0
with open(root/'build/HF2AV_Filled_13.stl','wb') as fp:
 fp.write(b'HF2AV original facets plus boundary fills in scan coordinates (mm)'.ljust(80,b' '));fp.write(len(f).to_bytes(4,'little'));out.tofile(fp)
ids,idx=np.unique(f[keep],return_inverse=True)
np.savez_compressed(root/'data/hf2av_filled.npz',v=v[ids],f=idx.reshape(-1,3).astype('<i4'),source=np.int32(keep[:n].sum()))
pairs=np.load(root/'build/optcoll.npy')
report=dict(scan_facets=n,retained_exact=n,added_facets=len(f)-n,open_edges_after=0,components=int(l.max()+1),installed_facets=int(keep.sum()),installed_source=int(keep[:n].sum()),intersecting_pairs=int(len(pairs)),installed_intersecting_pairs=int(keep[pairs].all(1).sum()))
print(report)
(root/'validation/scan13.json').write_text(json.dumps(report,indent=2))
