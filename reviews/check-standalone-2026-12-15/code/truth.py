"""my own read of the truth from the ntuples (no use of light_sa.py). writes /ceph/users/yagil/muhlt/check-standalone/truth.npz
rows: gev (event number in list order), pt, eta, phi, q, r, kind (1 = tp_ signal list, 0 = pumu_), bx, tp_trk ; events: gev, evt parity, label"""
import numpy as np, uproot, awkward as ak
LAB = ['BsToMuMu', 'Upsilon1S', 'EtaBToJpsiJpsi', 'ZMM', 'WToMuNu', 'ZpToMM_m6000', 'SingleMuPt1000', 'MinBias']
L='/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-15-direction-cut/out/full-list.txt'
rows=[]; evs=[]; ne=0
for l in open(L):
    lab,p=l.split()[:2]; a=uproot.open(p)['probe/t'].arrays(['evt','tp_pt','tp_eta','tp_phi','tp_q','tp_vx','tp_vy','tp_trk','pumu_pt','pumu_eta','pumu_phi','pumu_q','pumu_r','pumu_bx'])
    n=len(a); f=lambda x: ak.to_numpy(ak.flatten(a[x])).astype(float)
    ev=np.repeat(np.arange(n),ak.to_numpy(ak.num(a.tp_pt)))
    rows.append(np.c_[ev+ne,f('tp_pt'),f('tp_eta'),f('tp_phi'),f('tp_q'),np.hypot(f('tp_vx'),f('tp_vy')),np.ones(len(ev)),np.zeros(len(ev)),f('tp_trk')])
    ev=np.repeat(np.arange(n),ak.to_numpy(ak.num(a.pumu_pt))); h=f('pumu_pt')>1
    rows.append(np.c_[ev+ne,f('pumu_pt'),f('pumu_eta'),f('pumu_phi'),f('pumu_q'),f('pumu_r'),np.zeros(len(ev)),f('pumu_bx'),np.full(len(ev),-9)][h])
    evs.append(np.c_[np.arange(n)+ne,ak.to_numpy(a.evt)%2,np.full(n,LAB.index(lab))]); ne+=n
np.savez('/ceph/users/yagil/muhlt/check-standalone/truth.npz',mu=np.concatenate(rows),ev=np.concatenate(evs)); print('events',ne,'rows',sum(len(r) for r in rows))
