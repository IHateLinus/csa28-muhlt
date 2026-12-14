import uproot, awkward as ak, numpy as np, glob
def load(s, br):
    return ak.concatenate([uproot.open(f)['probe/t'].arrays(br,library='ak') for f in sorted(glob.glob(f'/ceph/users/yagil/muhlt/probe-v10/{s}-pre5-*/probe.root'))])
def dphi(a,b): return (a-b+np.pi)%(2*np.pi)-np.pi
for s in ['singlemupt10','singlemupt100','zmm']:
    b=load(s,['l3_pt','l3_eta','l3_phi','l1tk_pt','l1tk_tp','tp_pt','tp_eta','tp_phi','tp_vx','tp_vy','gt_name','gt_pass'])
    e=ak.num(b.l3_pt)==0
    r=np.hypot(b.tp_vx,b.tp_vy); m=(r<1)&(b.tp_pt>2)&(abs(b.tp_eta)<2.4)
    nden=ak.sum(m,axis=1)
    print(s,'empty-l3 events',int(ak.sum(e)),'of',len(b),'; of these with 0 denominator muons:',int(ak.sum(e&(nden==0))))
    # per truth muon in denominator: has an l1tk with l1tk_tp == its index?
    idx=ak.local_index(b.tp_pt)
    has=ak.Array([[int(i in set(t)) for i in ii] for ii,t in zip(idx.tolist(),b.l1tk_tp.tolist())])
    for nm,sel in [('empty-l3 events',e),('non-empty',~e)]:
        mm=m[sel]; hh=has[sel]
        print('   ',nm,': denominator muons',int(ak.sum(mm)),'with a truth-linked L1 tracker muon',int(ak.sum(hh[mm]==1)))
    # truth eta of all tp in empty events
    te=abs(ak.flatten(b.tp_eta[e & (ak.num(b.tp_pt)>0)][b.tp_pt[e & (ak.num(b.tp_pt)>0)]>2])).to_numpy()
    print('    empty-l3 events, truth muons pT>2 |eta| bins [0,.83,1.24,2.4,2.5,9]:',np.histogram(te,[0,.83,1.24,2.4,2.5,9])[0])
    te=abs(ak.flatten(b.tp_eta[b.tp_pt>2])).to_numpy(); print('    all events, truth muons pT>2 |eta| bins:',np.histogram(te,[0,.83,1.24,2.4,2.5,9])[0])
    # GT bits mentioning Mu
    names=set(ak.flatten(b.gt_name).tolist()); mu=[n for n in names if 'Mu' in n or 'mu' in n]
    print('    GT algos',len(names),'muon-named',len(mu))
    gp=ak.Array([any(p for n,p in zip(nn,pp) if ('Mu' in n or 'mu' in n)) for nn,pp in zip(b.gt_name.tolist(),b.gt_pass.tolist())])
    print('    events with any muon GT algo passing: empty-l3',int(ak.sum(gp[e])),'/',int(ak.sum(e)),' non-empty',int(ak.sum(gp[~e])),'/',int(ak.sum(~e)))
