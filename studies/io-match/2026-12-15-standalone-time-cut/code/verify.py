"""v15 production against v14, all 150 files: every v14 branch bit for bit, same events. usage: verify.py <processes>"""
import sys,glob,os,uproot,awkward as ak,numpy as np
from multiprocessing import Pool
def f(p):
    a,b=[uproot.open(q)['probe/t'] for q in (p,p.replace('v14-prod','v15-prod'))]; bad=[]
    for k in a.keys():
        x,y=a[k].array(),b[k].array(); ok=len(x)==len(y) and (x.ndim==1 or bool(ak.all(ak.num(x)==ak.num(y))))
        if ok:
            u,v=[ak.to_numpy(ak.flatten(z,axis=None)) if z.ndim>1 else np.asarray(ak.to_list(z)) for z in (x,y)]; ok=len(u)==len(v) and np.array_equal(u,v,equal_nan=u.dtype.kind=='f')
        if not ok: bad.append(k)
    return os.path.basename(p),a.num_entries,b.num_entries,len(a.keys()),sorted(set(b.keys())-set(a.keys())),bad
L=sorted(x for x in glob.glob('/ceph/users/yagil/muhlt/probe-v14-prod-v1/RelVal*/*.root'))
with Pool(int(sys.argv[1])) as P: Q=P.map(f,L,chunksize=1)
for q in Q:
    if q[1]!=q[2] or q[5]: print('DIFFERENT',*q)
print('files',len(Q),'events v14',sum(q[1] for q in Q),'v15',sum(q[2] for q in Q),'branches',{q[3] for q in Q},'new',{tuple(q[4]) for q in Q},'files with a difference',sum(q[1]!=q[2] or bool(q[5]) for q in Q)); print('END ok')
