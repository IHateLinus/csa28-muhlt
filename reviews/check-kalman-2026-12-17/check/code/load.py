"""Read the inputs. Ntuple branches are cached as flat numpy arrays in check/out/cache_*.npz."""
import numpy as np, uproot, awkward as ak, os
B='/ceph/users/yagil/muhlt/blind-2026-12-17-kalman/'
IN=B+'inputs/'; OUT=B+'check/out/'
FILES={}
for l in open(IN+'files.txt'):
    s,f=l.split(); FILES.setdefault(s,[]).append(f)
BR=dict(tp=['pt','eta','phi','q','vx','vy','vz','motherId','nst_dt','nst_csc'],l1sa=['pt','eta','phi','q','kind','tf','qual'],pumu=['pt','eta','phi','bx'])
def build(s):
    """dict: ev (lumi,evt) per event, and for each group the flat columns plus <g>_i = event index"""
    ev=[];c={};n=0
    for f in FILES[s]:
        t=uproot.open(f)['probe/t']
        a=t.arrays(['run','lumi','evt']+[g+'_'+x for g in BR for x in BR[g]])
        ev.append(np.c_[ak.to_numpy(a.lumi).astype('i8'),ak.to_numpy(a.evt).astype('i8')])
        for g in BR:
            cnt=ak.to_numpy(ak.num(a[g+'_'+BR[g][0]]))
            c.setdefault(g+'_i',[]).append(np.repeat(np.arange(len(cnt)),cnt)+n)
            for x in BR[g]: c.setdefault(g+'_'+x,[]).append(ak.to_numpy(ak.flatten(a[g+'_'+x])).astype('f8'))
        n+=len(a)
    d={k:np.concatenate(v) for k,v in c.items()}; d['ev']=np.concatenate(ev)
    return d
def ntuple(s):
    p=OUT+'cache_%s.npz'%s
    if not os.path.exists(p): np.savez_compressed(p,**build(s))
    return dict(np.load(p))
def index(ev,keys):
    """position of each (lumi,evt) in ev, -1 if absent"""
    m={(int(a),int(b)):i for i,(a,b) in enumerate(ev)}
    return np.array([m.get((int(a),int(b)),-1) for a,b in keys])
def dR(e1,p1,e2,p2): return np.hypot(e1-e2,(p1-p2+np.pi)%(2*np.pi)-np.pi)
