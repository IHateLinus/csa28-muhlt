# Read only the needed branches of the probe/t ntuples listed in files.txt; save per-sample pickles.
import uproot, numpy as np, pickle, sys
P='/ceph/users/yagil/muhlt/check-final-2026-12-17/'
br=['run','lumi','evt','tp_pt','tp_eta','tp_phi','tp_q','tp_vx','tp_vy','pumu_pt','pumu_eta','pumu_phi','pumu_bx','l1tkfix_pt','l1sa_eta','l1sa_phi']
out={}
for line in open(P+'files.txt'):
    s,fn=line.split()
    if s=='gun': continue
    a=uproot.open(fn)['probe/t'].arrays(br,library='ak')
    out.setdefault(s,[]).append((fn,a))
    print(s,fn.split('/')[-1],len(a),flush=True)
import awkward as ak
res={s:ak.concatenate([a for _,a in v]) for s,v in out.items()}
nf={s:[(fn,len(a)) for fn,a in v] for s,v in out.items()}
pickle.dump((res,nf),open('ntuples.pkl','wb'))
for s in res: print(s,'events',len(res[s]))
