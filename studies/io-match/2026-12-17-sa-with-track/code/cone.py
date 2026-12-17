"""Size of the search region and the track fit chi2, L1 SA start. usage: cone.py <even|odd>
Region 'box f' = windows of derive.py times f in dphi, deta and dk. 'cone R' = sqrt(dphi^2 + deta^2) < R with the dk window (f=1), nearest by dR. Best track by smallest sum of squares (box).
Signal (Bs, ZMM): SA-only true muons, own = track within 0.05 of the muon. MinBias: SA-only candidates, the track taken by its kind. Track pT > 3 except where said."""
import sys; from derive import *
half=sys.argv[1] if len(sys.argv)>1 else "even"; par={"even":0,"odd":1}[half]; W=np.load(H+"/../out/windows.npz")["W"]; LD=lambda par:{l:dict(np.load(f"{D}aug/{l}__{par}.npz")) for l in("BsToMuMu","ZMM","MinBias")}; C=LD(par); KN=["no truth","muon","decays to muon","other"]
def pick(c,kind,f):
    s,p=c['sa'],c['pair']; ok=(np.abs(s[:,10])<.3)&(np.abs(s[:,11])<.1); r=reg(s[:,4]); b=np.digitize(1/np.abs(s[:,1]),[5,10]); i=p[:,0].astype(int); q=np.abs(p[:,2:5])/W[r[i],b[i]]
    if kind=='box': h=(q<f).all(1); d=(q**2).sum(1)
    else: d=np.hypot(p[:,2],p[:,3]); h=(d<f)&(q[:,2]<1)
    o=np.where(h&ok[i]&(p[:,5]>3))[0]; o=o[np.lexsort((d[o],i[o]))]; u,x=np.unique(i[o],return_index=True); best=np.full(len(s),-1); best[u]=o[x]; return ok,best
def sig(c,ok,best):
    mu,s,p=c['mu'],c['sa'],c['pair']; S=s[:,[0,4,5]].copy(); S[~ok,1]=99; k=np.where((near(mu[:,:3],S,.2)[0]>=0)&(mu[:,4]==0))[0]; i=near(mu[k][:,:3],S,.2)[0]; b=best[i]; dr=np.where(b>=0,np.hypot(p[b,6]-mu[k,1],wrap(p[b,7]-mu[k,2])),9); return len(k),int((dr<.05).sum()),int(((b>=0)&(dr>=.05)).sum()),k,b,dr
if __name__=='__main__':
    print(half,'region | Bs SA-only, own track, wrong track | ZMM the same | MinBias SA, tracks by kind:',KN,'| tracks > 0.05 from a true muon')
    for kind,f in [('box',x) for x in(.5,.75,1,1.5,2,3,5)]+[('cone',x) for x in(.02,.03,.05,.07,.1,.15,.2,.3)]:
        R=[]
        for l in('BsToMuMu','ZMM'): ok,b=pick(C[l],kind,f); R+=list(sig(C[l],ok,b)[:3])
        c=C['MinBias']; ok,b=pick(c,kind,f); g=b[ok]; t=c['pair'][g[g>=0]]; e=c['sa'][np.where(ok)[0][g>=0],0]; fk=near(np.c_[e,t[:,6:8]],c['real'],.05)[0]<0; print(kind,f,'|',*R[:3],'|',*R[3:],'|',ok.sum(),len(t),np.bincount(t[:,10].astype(int),minlength=4).tolist(),'|',fk.sum())
    c=C['BsToMuMu']; ok,b=pick(c,'box',1); n,_,_,k,b,dr=sig(c,ok,b); mu,s,p=c['mu'],c['sa'],c['pair']; S=s[:,[0,4,5]].copy(); S[~ok,1]=99; i=near(mu[k][:,:3],S,.2)[0]; r=reg(s[:,4]); bb=np.digitize(1/np.abs(s[:,1]),[5,10]); print('Bs muons lost by box 1, own track, |dphi| |deta| |dk| in units of the window:')
    for x in range(len(k)):
        if dr[x]<.05: continue
        g=np.where(p[:,0]==i[x])[0]; g=g[np.hypot(p[g,6]-mu[k[x],1],wrap(p[g,7]-mu[k[x],2]))<.05]; print('  true pt %.1f eta %.2f'%(mu[k[x],3],mu[k[x],1]),'SA pt %.1f'%(1/abs(s[i[x],1])),'none' if not len(g) else (np.abs(p[g[0],2:5])/W[r[i[x]],bb[i[x]]]).round(1).tolist()+['track pt %.1f'%p[g[0],5]])
