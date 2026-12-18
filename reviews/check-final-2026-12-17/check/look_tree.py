import uproot, numpy as np
L=[l.split() for l in open('/ceph/users/yagil/muhlt/check-final-2026-12-17/files.txt')]
seen=set()
for s,p in L:
    if s in seen: continue
    seen.add(s)
    t=uproot.open(p)['probe/t']
    print(s,p,t.num_entries)
    print(' ',[ (k,t[k].typename) for k in t.keys() if k.split('_')[0] in ('tp','pumu','l1tkfix','l1sa','l3','lumi','evt','run','event')])
    print('  all keys:',len(t.keys()), [k for k in t.keys()][:80])
