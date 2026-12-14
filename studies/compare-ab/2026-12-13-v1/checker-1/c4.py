import uproot, awkward as ak, numpy as np, glob
def load(s, br):
    return ak.concatenate([uproot.open(f)['probe/t'].arrays(br,library='ak') for f in sorted(glob.glob(f'/ceph/users/yagil/muhlt/probe-v10/{s}-pre5-*/probe.root'))])
def dphi(a,b): return (a-b+np.pi)%(2*np.pi)-np.pi
for s in ['singlemupt10','singlemupt100','zmm']:
    b=load(s,['l3_pt','l3_eta','l3_phi','l1tk_tp','l1tk_eta','l1tk_phi','tp_pt','tp_eta','tp_phi','tp_vx','tp_vy','evt'])
    r=np.hypot(b.tp_vx,b.tp_vy); m=(r<1)&(b.tp_pt>2)&(abs(b.tp_eta)<2.4)
    idx=ak.local_index(b.tp_pt)
    has=ak.Array([[int(i in set(t)) for i in ii] for ii,t in zip(idx.tolist(),b.l1tk_tp.tolist())])
    tp=ak.zip({'e':b.tp_eta,'p':b.tp_phi}); l=ak.zip({'e':b.l3_eta,'p':b.l3_phi})
    cp=ak.cartesian([tp,l],nested=True); d=ak.min(np.hypot(cp['0'].e-cp['1'].e,dphi(cp['0'].p,cp['1'].p)),axis=2)
    found=ak.fill_none(d,9)<0.05
    ae=abs(b.tp_eta)
    for lo,hi in [(0,.83),(.83,1.24),(1.24,2.4)]:
        sel=m&(ae>=lo)&(ae<hi)
        print(s,f'|eta| {lo}-{hi}: den',int(ak.sum(sel)),'L1TkMu truth-linked',int(ak.sum(has[sel])),'l3 dR<0.05',int(ak.sum(found[sel])),'l3 found but no L1TkMu',int(ak.sum(found[sel]&(has[sel]==0))))
    # duplicate events?
    print('  unique evt numbers',len(set(b.evt.tolist())),'of',len(b))
