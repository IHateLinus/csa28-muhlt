import uproot, awkward as ak, numpy as np, glob
f='/ceph/users/yagil/muhlt/probe-v10/ttbar-pre5-pu200-d128-f2/probe.root'
t=uproot.open(f)['probe/t']
print('NBRANCH',len(t.keys())); print(' '.join(t.keys()))
for d in sorted(glob.glob('/ceph/users/yagil/muhlt/probe-v10/*-pre5-*')):
    print(d.split('/')[-1], uproot.open(d+'/probe.root')['probe/t'].num_entries)
