import uproot, awkward as ak, glob, numpy as np
for s in ['singlemupt100','singlemupt10','zmm']:
    fs=glob.glob(f'/ceph/users/yagil/muhlt/probe-v10/{s}-pre5-*/probe.root')
    a=ak.concatenate([uproot.open(f)['probe/t'].arrays(['l3_pt','l1tk_pt','l1tk_eta','l1tk_phi','tp_pt','tp_eta','tp_phi'],library='ak') for f in fs])
    e=ak.num(a.l3_pt)==0
    mx=ak.fill_none(ak.max(a.l1tk_pt,axis=1),0)
    print(s,'empty l3: max l1tk pT quantiles',np.round(np.quantile(mx[e],[.1,.5,.9]),1),' nonempty:',np.round(np.quantile(mx[~e],[.1,.5,.9]),1))
    # max |eta| of l1tk
    for lo,hi in [(0,.83),(.83,1.24),(1.24,2.4)]:
        lead=ak.firsts(a.l1tk_eta[ak.argmax(a.l1tk_pt,axis=1,keepdims=True)])
        sel=(abs(lead)>=lo)&(abs(lead)<hi)
        print('   lead l1tk |eta|',lo,hi,'events',int(ak.sum(sel)),'l3 empty',int(ak.sum(sel&e)))
