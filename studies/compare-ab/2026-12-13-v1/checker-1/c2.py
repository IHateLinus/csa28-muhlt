import uproot, awkward as ak, numpy as np, glob
def load(s, br):
    return ak.concatenate([uproot.open(f)['probe/t'].arrays(br,library='ak') for f in sorted(glob.glob(f'/ceph/users/yagil/muhlt/probe-v10/{s}-pre5-*/probe.root'))])
def dphi(a,b): return (a-b+np.pi)%(2*np.pi)-np.pi
# 1. ttbar: denominator composition by motherId
a=load('ttbar',['tp_pt','tp_eta','tp_vx','tp_vy','tp_motherId','tp_trk','l3_pt','l3_eta','l3_phi','l3_type','trk_tp','trk_pt'])
r=np.hypot(a.tp_vx,a.tp_vy); den=(r<1)&(a.tp_pt>2)&(abs(a.tp_eta)<2.4)
mid=abs(ak.flatten(a.tp_motherId[den])).to_numpy()
cat=np.where((mid==24)|(mid==23)|(mid==15),'W/Z/tau',np.where(((mid>=400)&(mid<600))|((mid>=4000)&(mid<6000)),'b/c hadron',np.where(mid==0,'no gen mother','other')))
u,c=np.unique(cat,return_counts=True); print('TTBAR denominator (r<1cm,pT>2,|eta|<2.4) by mother:',dict(zip(u,c)))
u,c=np.unique(mid,return_counts=True); o=np.argsort(-c); print('  top |motherId|:',list(zip(u[o][:12],c[o][:12])))
nd=(~den)&(a.tp_pt>2)&(abs(a.tp_eta)<2.4); print('TTBAR non-prompt (r>=1cm) truth muons pT>2 |eta|<2.4:',int(ak.sum(nd)))
# l3 multiplicity, pT min, duplicates
l3pt=ak.flatten(a.l3_pt).to_numpy(); print('TTBAR l3 objects',len(l3pt),'pT<2:',int((l3pt<2).sum()),'min pT',l3pt.min() if len(l3pt) else None)
for s in ['singlemupt10','singlemupt100','zmm','bstomumu','ttbar']:
    b=load(s,['l3_pt','l3_eta','l3_phi','l3_type','tp_pt','tp_eta','tp_phi','tp_vx','tp_vy','gt_name','gt_pass'])
    p=ak.combinations(ak.zip({'e':b.l3_eta,'p':b.l3_phi,'t':b.l3_pt}),2)
    dr=np.hypot(p['0'].e-p['1'].e,dphi(p['0'].p,p['1'].p))
    l3=ak.flatten(b.l3_pt).to_numpy()
    print(s,'events',len(b),'l3 objects',len(l3),'l3 pT<2',int((l3<2).sum()),'l3 pairs dR<0.05',int(ak.sum(dr<0.05)),'dR<0.1',int(ak.sum(dr<0.1)),'empty-l3 events',int(ak.sum(ak.num(b.l3_pt)==0)))
    # truth muons in denominator matched by >1 l3 within 0.05
    r=np.hypot(b.tp_vx,b.tp_vy); m=(r<1)&(b.tp_pt>2)&(abs(b.tp_eta)<2.4)
    tp=ak.zip({'e':b.tp_eta[m],'p':b.tp_phi[m]}); l=ak.zip({'e':b.l3_eta,'p':b.l3_phi})
    cp=ak.cartesian([tp,l],nested=True)
    d=np.hypot(cp['0'].e-cp['1'].e,dphi(cp['0'].p,cp['1'].p))
    nm=ak.sum(d<0.05,axis=2); print('   denominator muons',int(ak.sum(m)),'with 0/1/>=2 l3 in dR<0.05:',int(ak.sum(nm==0)),int(ak.sum(nm==1)),int(ak.sum(nm>=2)))
    ty=ak.flatten(b.l3_type).to_numpy(); u,c=np.unique(ty,return_counts=True); print('   l3_type counts',dict(zip(u,c)))
