"""Why rows below 50 cm differ between v13 and v14 production settings: compare per detector, and for tracks with a v13 DT/CSC match. And what the pull objects are."""
import sys, uproot, numpy as np, csv
from collections import Counter
A=uproot.open(sys.argv[1])['probe/t'].arrays(); B=uproot.open(sys.argv[2])['probe/t'].arrays()
ib={int(e):i for i,e in enumerate(B.evt)}
def rows(E,i):
    c=np.asarray(E.io_seg_ch[i]); t=np.asarray(E.io_ch_trk[i]); d=np.asarray(E.io_ch_det[i]); s=np.asarray(E.io_ch_st[i]); dx=np.asarray(E.io_seg_dx[i]); dy=np.asarray(E.io_seg_dy[i])
    k=np.abs(dx)<49.99
    return list(zip(t[c][k].tolist(),d[c][k].tolist(),s[c][k].tolist(),np.round(dx[k],2).tolist(),np.round(dy[k],2).tolist()))
on=Counter();oo=Counter();same=0;newt=Counter()
for i in range(len(A)):
    x,y=Counter(rows(A,i)),Counter(rows(B,ib[int(A.evt[i])])); tb={r[0] for r in y}
    for r in (x-y).elements(): on[r[1]]+=1; newt[(r[1], r[0] in tb)]+=1
    for r in (y-x).elements(): oo[r[1]]+=1
    same+=sum((x&y).values())
print(sys.argv[1]); print('same rows',same,'| only v14 by det',dict(on),'| only v13 by det',dict(oo),'| only v14 (det, track had rows in v13)',dict(newt))
# pull objects, f=0.99 thresholds of the checked recompute
import pandas as pd
c=pd.read_csv('/ceph/users/yagil/muhlt/blind-2026-12-15-matchcuts/check/out/cuts_T_f0.99_all.csv'); print(c.columns.tolist(), len(c)); print(c.head(3).to_string())
