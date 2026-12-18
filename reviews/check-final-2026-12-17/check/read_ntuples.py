# Reads the needed truth/L1 branches of every ntuple in files.txt, saves one pickle per sample.
import uproot, numpy as np, awkward as ak, pickle, sys
from multiprocessing import Pool
B=['run','lumi','evt','tp_pt','tp_eta','tp_phi','tp_vx','tp_vy','pumu_pt','pumu_eta','pumu_phi','pumu_bx',
   'l1tkfix_pt','l1sa_eta','l1sa_phi','l3_pt','l3_eta','l3_phi']
def rd(a):
    s,p=a
    t=uproot.open(p)['probe/t']
    return s,p,t.arrays(B,library='ak')
if __name__=='__main__':
    L=[tuple(l.split()) for l in open('/ceph/users/yagil/muhlt/check-final-2026-12-17/files.txt') if l.strip()]
    with Pool(8) as pool: R=pool.map(rd,L)
    out={}
    for s,p,a in R: out.setdefault(s,[]).append(a)
    for s in out:
        a=ak.concatenate(out[s])
        print(s,'files',len(out[s]),'events',len(a))
        with open(f'/home/users/yagil/csa28/exchange/muhlt/reviews/check-final-2026-12-17/check/nt_{s}.pkl','wb') as f: pickle.dump(a,f)
