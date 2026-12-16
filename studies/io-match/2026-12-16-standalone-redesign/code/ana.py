"""Loading and counting for the files of sa.py. NOT CHECKED. Standalone: found dR < 0.2, fake = no crossing-0 true muon above 2 GeV within 0.2. Track: both 0.05. L1 match: track 0.025, standalone 0.2, fixed L1 above 2 GeV (compare.py)."""
import glob,os,numpy as np,csv,sys; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../../2026-12-16-standalone-vs-release/code'); OUT=H+'/../out/'; CE='/ceph/users/yagil/muhlt/standalone-redesign-v1/'
from lib import nearest,reg,RG
def load(d,s):
    C={}; n=0
    for fi,p in enumerate(sorted(glob.glob(f'{CE}{d}/{s}__*.npz'))):
        z=dict(np.load(p)); ne=int(z.pop('n')); z['evf']=np.full(ne,fi)
        for k,v in z.items():
            if k not in('tseg','evf') : v=v.copy(); v[:,0]+=n
            C.setdefault(k,[]).append(v)
        n+=ne
    C={k:(np.sum(v,0) if k=='tseg' else np.concatenate(v)) for k,v in C.items()}; C['n']=n; return C
cand=lambda C,nm,pt=3.:(lambda x:np.c_[x[:,[0,4,5]],1/np.abs(x[:,1]),x])(C['c|'+nm][1/np.abs(C['c|'+nm][:,1])>pt])
hit=lambda a,b,d:nearest(a[:,:3],b[:,:3])[1]<d
def err(C,fa,fb):
    """error of the difference of two fake counts, events resampled = sqrt(sum d^2 - mean)"""
    d=np.bincount(fa.astype(int),minlength=C['n'])-np.bincount(fb.astype(int),minlength=C['n']); return np.sqrt((d**2).sum()-d.sum()**2/len(d))
