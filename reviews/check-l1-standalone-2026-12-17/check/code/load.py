"""Read the lists and ntuples, build objects M1..M4 and truth per event. Own code of the blind check."""
import numpy as np, uproot
from collections import defaultdict
D='/ceph/users/yagil/muhlt/check-l1-standalone-2026-12-17/'
BR=dict(tp=['pt','eta','phi','vx','vy'],pumu=['pt','eta','phi','bx','r','evt'],trk=['pt','eta','phi','q'],
        l1sa=['eta','phi'],l1tkfix=['pt','eta','phi'])
W={(0,0):(0.269376,0.279959,8.51028),(0,1):(0.114823,0.164218,6.00932),(0,2):(0.037880,0.157532,4.30994),
   (1,0):(0.256948,0.340330,7.43827),(1,1):(0.107382,0.141449,5.16460),(1,2):(0.032657,0.041212,4.73395),
   (2,0):(0.167022,0.276298,8.87233),(2,1):(0.077822,0.135253,10.09739),(2,2):(0.034726,0.156388,11.45103)}
REG=['barrel','overlap','endcap']
BINS=[('>3',3,1e9),('3-4',3,4),('4-5',4,5),('5-10',5,10),('>10',10,1e9)]
wrap=lambda x:(x+np.pi)%(2*np.pi)-np.pi
region=lambda e:np.where(np.abs(e)<0.83,0,np.where(np.abs(e)<=1.24,1,2))
def dr(e1,p1,e2,p2): return np.hypot(np.asarray(e1)[:,None]-np.asarray(e2)[None,:],wrap(np.asarray(p1)[:,None]-np.asarray(p2)[None,:]))

def read(sample):
    L=np.load(D+f'lists_{sample}.npz'); files=[l.split()[1] for l in open(D+'files.txt') if l.split()[0]==sample]
    by={k:defaultdict(list) for k in ('M1','M3','S')}
    for k in by:
        for r in L[k]: by[k][(int(r[0]),int(r[1]))].append(r[2:])
    ev={}; ndup=0; ntot=0
    for f in files:
        t=uproot.open(f)['probe/t']
        a=t.arrays(['lumi','evt']+[f'{p}_{v}' for p in BR for v in BR[p]],library='np')
        for i in range(len(a['evt'])):
            ntot+=1
            if int(a['evt'][i])%2!=1: continue
            key=(int(a['lumi'][i]),int(a['evt'][i]))
            if key in ev: ndup+=1; continue
            ev[key]={p:{v:np.asarray(a[f'{p}_{v}'][i],dtype=float) for v in BR[p]} for p in BR}
    miss={k:sum(len(v) for q,v in by[k].items() if q not in ev) for k in by}
    print(f'{sample}: entries {ntot}, odd unique events {len(ev)}, duplicate odd {ndup}, list rows without event {miss}, rows',{k:len(L[k]) for k in by})
    for key,e in ev.items():
        for k in by: e[k]=np.array(by[k].get(key,[]),dtype=float).reshape(-1,3 if k!='S' else 8)
    return ev

def build(e,log,l1=True):
    """objects: arrays eta,phi,pt,radius,(index of S candidate or -1). log is a counter dict."""
    T=e['trk']; used=np.zeros(len(T['pt']),bool)
    for m in e['M3']:
        j=np.argmin(np.abs(T['pt']-m[2])) if len(T['pt']) else -1
        ok=j>=0 and abs(T['pt'][j]-m[2])<1e-3*m[2] and abs(T['eta'][j]-m[0])<1e-2 and abs(wrap(T['phi'][j]-m[1]))<1e-2
        log['M3 track found' if ok else 'M3 track NOT found']+=1
        if ok: used[j]=True
    free=(T['pt']>3)&~used
    cands=[]
    for s in e['S']:
        eta,phi0,ps,k,ek,g1,g2,g3=s; pt=1/abs(k); log['S']+=1
        de=e['l1sa']['eta']-eta; dp=np.abs(wrap(e['l1sa']['phi']-ps)); sel=np.where(np.abs(de)<0.6)[0]; good=False
        if len(sel):
            j=sel[np.argmin(dp[sel])]; good=dp[j]<0.1 and abs(de[j])<0.3
        anyl1=bool(((dp<0.1)&(np.abs(de)<0.3)).any())
        log['S L1 matched']+=good; log['S L1 matched, any-L1 reading']+=anyl1
        r=int(region(eta)); b=0 if pt<5 else 1 if pt<10 else 2; w=W[(r,b)]
        kt=T['q']/T['pt']; u=np.abs(kt); bend=np.sign(kt)*(g1*u+g2*u**2+g3*u**3)
        dphi=wrap(T['phi']-(ps-bend)); deta=T['eta']-eta; dk=(kt-k)/ek
        ok=free&(np.abs(dphi)<min(w[0],.3))&(np.abs(deta)<min(w[1],.3))&(np.abs(dk)<w[2])
        tr=-1
        if ok.any(): tr=int(np.argmin(np.where(ok,(dphi/w[0])**2+(deta/w[1])**2+(dk/w[2])**2,np.inf)))
        cands.append(dict(eta=eta,phi0=phi0,pt=pt,trk=tr,use=good,ntrk=int(ok.sum())))
        if good: log['used with track' if tr>=0 else 'used without track']+=1
    mk=lambda a:dict(eta=a[:,0],phi=a[:,1],pt=a[:,2],rad=np.full(len(a),.05),cand=np.full(len(a),-1))
    M={'M1':mk(e['M1']),'M3':mk(e['M3'])}
    M['M2']=M['M3'] if (e['l1tkfix']['pt']>=3.5).any() else mk(np.zeros((0,3)))
    add=[]
    for i,c in enumerate(cands):
        if not c['use'] and l1: continue
        j=c['trk']; add.append((T['eta'][j],T['phi'][j],T['pt'][j],.05,i) if j>=0 else (c['eta'],c['phi0'],c['pt'],.2,i))
    add=np.array(add).reshape(-1,5); m3=M['M3']
    M['M4']={q:np.concatenate([m3[q],add[:,n]]) for n,q in enumerate(['eta','phi','pt','rad','cand'])}
    return M,cands
