"""1. build form 0 from the ms_ branches and evt alone (every truth, track and io_ branch absent) and compare with the stored form-0 candidates.
2. refit the constants with all odd events removed from the input, compare with the stored constants."""
import sys, numpy as np, uproot, awkward as ak
B='/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-15-light-standalone-build/'; sys.path.insert(0,B+'code'); sys.dont_write_bytecode=True
import light_sa as ls
T=dict(np.load(B+'out/constants.npz')); S0=np.load('/ceph/users/yagil/muhlt/light-standalone-build/cands-v1.npz'); C=S0['cand']; F=S0['files']; off=np.r_[0,np.cumsum(F[:,1]+F[:,2])].astype(int)
lines=open(B+'out/full-list.txt').read().split('\n'); idx=[int(x)-1 for x in open('out/sub-idx.txt').read().replace(':',' ').split()[0::3]]; same=0; tot=0
MS=[b for b in ls.BR if b.startswith('ms_')]+['evt']
for i in idx:
    a=uproot.open(lines[i].split()[1])['probe/t'].arrays(MS); S=ls.segments(a); c,_=ls.build(S,np.where(S['ok'])[0],T); c[:,0]+=off[i]
    ref=C[(C[:,12]==0)&(C[:,0]>=off[i])&(C[:,0]<off[i+1])][:,:10]; tot+=1; same+=ref.shape==c.shape and np.array_equal(ref,c,equal_nan=True)
print('form 0 from ms_ branches alone: identical to stored in %d of %d files'%(same,tot))
if len(sys.argv)>1:
    rd=ls.read
    def even_only(p):
        a=rd(p); return a[ak.to_numpy(a.evt)%2==0]
    ls.read=even_only; ls.fit(B+'out/full-list.txt','/ceph/users/yagil/muhlt/check-standalone/refit-evenonly.npz')
    d=np.load('/ceph/users/yagil/muhlt/check-standalone/refit-evenonly.npz')
    print('constants with odd events removed from the input identical to stored:',all(np.array_equal(T[k],d[k],equal_nan=True) for k in T))
