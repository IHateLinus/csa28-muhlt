import uproot, awkward as ak, glob, numpy as np
for d in sorted(glob.glob('/ceph/users/yagil/muhlt/probe-v10/*-pre5-*')):
    fs=glob.glob(d+'/*.root')
    a=ak.concatenate([uproot.open(f)['probe/t'].arrays(['l3_pt','l1tk_pt','tp_pt','tp_eta'],library='ak') for f in fs])
    n=len(a); nl3=ak.num(a.l3_pt); ntk=ak.num(a.l1tk_pt)
    print(d.split('/')[-1], 'events',n,'l3 empty',int(ak.sum(nl3==0)),'l1tk empty',int(ak.sum(ntk==0)),'l3 empty & l1tk>0',int(ak.sum((nl3==0)&(ntk>0))),'l3>0 & l1tk empty',int(ak.sum((nl3>0)&(ntk==0))))
