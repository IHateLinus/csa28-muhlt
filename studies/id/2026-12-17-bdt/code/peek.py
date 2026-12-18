"""Look at truth branches in one file per sample: tp_motherId, trk_tp, trk_any_*, pumu_mother. usage: peek.py"""
import uproot,numpy as np,awkward as ak,collections,sys; sys.path.insert(0,'/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-16-standalone-redesign/code'); import sa
P={}
for l,p in sa.cc.paths(): P.setdefault(l,p)
for l in('WToMuNu','ZMM','BsToMuMu','MinBias'):
    a=uproot.open(P[l])['probe/t'].arrays(['tp_motherId','tp_pt','trk_pt','trk_tp','trk_any_pdg','trk_any_bx','trk_any_evt','trk_any_mudec_r','trk_any_qual','pumu_mother','pumu_pt'])
    print('==',l,len(a),'events')
    print(' tp_motherId (tp_pt>3):',collections.Counter(ak.flatten(a.tp_motherId[a.tp_pt>3]).tolist()).most_common(15))
    h=a.trk_pt>3; tt=ak.flatten(a.trk_tp[h]); print(' trk pt>3:',len(tt),'with trk_tp>=0:',int(ak.sum(tt>=0)))
    print(' trk_any_pdg (pt>3):',collections.Counter(ak.flatten(a.trk_any_pdg[h]).tolist()).most_common(8))
    print(' trk_any_bx:',collections.Counter(ak.flatten(a.trk_any_bx[h]).tolist()).most_common(5),' trk_any_evt:',collections.Counter(ak.flatten(a.trk_any_evt[h]).tolist()).most_common(4))
    mu=h&(abs(a.trk_any_pdg)==13); print(' muon tracks pt>3:',int(ak.sum(mu)),'evt:',collections.Counter(ak.flatten(a.trk_any_evt[mu]).tolist()).most_common(4),'trk_tp>=0:',int(ak.sum(a.trk_tp[mu]>=0)),'mudec_r sample',ak.flatten(a.trk_any_mudec_r[mu])[:8].tolist(),'qual',ak.flatten(a.trk_any_qual[mu])[:8].tolist())
    print(' pumu_mother (pt>3):',collections.Counter(ak.flatten(a.pumu_mother[a.pumu_pt>3]).tolist()).most_common(12))
    # are muon-mother tps in events that also have a W/Z-mother tp, and their vertex
    a=uproot.open(P[l])['probe/t'].arrays(['tp_motherId','tp_pt','tp_vx','tp_vy','tp_vz','tp_eta'])
    for e in range(4): print('  ev',e,[(int(m),round(float(p),1),round(float(np.hypot(x,y)),3)) for m,p,x,y in zip(a.tp_motherId[e],a.tp_pt[e],a.tp_vx[e],a.tp_vy[e]) if p>3])
