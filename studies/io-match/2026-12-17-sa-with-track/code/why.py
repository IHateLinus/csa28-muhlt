"""Why the track search loses SA-only muons, and the search with the muon segments of the track. usage: why.py <even|odd>
seg = the track must also have at least one station with a segment that passes the in-out cuts, best = most stations, then smallest sum of squares. L1 SA start."""
import sys; from derive import *
half=sys.argv[1]; par={'even':0,'odd':1}[half]; W=np.load(H+'/../out/windows.npz')['W']
def pick(c,seg):
    s=c['sa|free']; p=c['pair|free']; ok=(np.abs(s[:,10])<.3)&(np.abs(s[:,11])<.1); pt=1/np.abs(s[:,1]); r=reg(s[:,4]); b=np.digitize(pt,[5,10]); i=p[:,0].astype(int); q=np.abs(p[:,2:5])/W[r[i],b[i]]; h=(q<1).all(1)&ok[i]&((p[:,8]>=1)|(not seg)); o=np.where(h)[0]; o=o[np.lexsort(((q[o]**2).sum(1),-p[o,8] if seg else np.zeros(len(o)),i[o]))]; u,x=np.unique(i[o],return_index=True); best=np.full(len(s),-1); best[u]=o[x]; return s,p,ok,pt,best,q
C={l:load(l,par) for l in('BsToMuMu','ZMM','MinBias')}
for l in('BsToMuMu','ZMM'):
    c=C[l]; mu=c['mu']; io=near(mu[:,:3],c['io'],.05)[0]>=0
    for seg in(False,True):
        s,p,ok,pt,best,q=pick(c,seg); S=s[:,[0,4,5]].copy(); S[~ok,1]=99; i=near(mu[:,:3],S,.2)[0]; k=(i>=0)&~io; n={}
        rot=mu.copy(); rot[:,2]=wrap(rot[:,2]+np.pi/2); ch=((near(rot[:,:3],S,.2)[0]>=0)&~io).sum()
        for x in np.where(k)[0]:
            b=best[i[x]]; g=np.where(p[:,0]==i[x])[0]; own=g[np.hypot(p[g,6]-mu[x,1],wrap(p[g,7]-mu[x,2]))<.05]; right=b>=0 and np.hypot(p[b,6]-mu[x,1],wrap(p[b,7]-mu[x,2]))<.05
            z='right' if right else 'own track out of window, other taken' if b>=0 and len(own) and not (q[own]<1).all(1).any() else 'wrong track taken' if b>=0 and len(own) else 'other track, no own' if b>=0 else 'own track out of window, none taken' if len(own) and not (q[own]<1).all(1).any() else 'own track has no segment' if len(own) else 'no own track near'; n[z]=n.get(z,0)+1
        print(half,l,'segments asked' if seg else 'window only','SA only',k.sum(),'chance (phi + 90 deg)',ch,n)
M=C['MinBias']; R=M['real']
for seg in(False,True):
    s,p,ok,pt,best,q=pick(M,seg); x=np.where(ok)[0]; j=near(s[x][:,[0,4,5]],R,.2)[0]; b=best[x]; t=b>=0; ti=near(np.c_[s[x[t],0],p[b[t],6],p[b[t],7]],R,.05)[0]; hp=p[b[t],5]>3
    print(half,'MinBias','segments asked' if seg else 'window only','SA',len(x),'real',(j>=0).sum(),'true pT of these below 3:',int((R[j[j>=0],3]<3).sum()),'| track found',t.sum(),'above 3 GeV',hp.sum(),'real',int((hp&(ti>=0)).sum()),'not real',int((hp&(ti<0)).sum()),'of which the SA was real',int((hp&(ti<0)&(j[t]>=0)).sum()))
