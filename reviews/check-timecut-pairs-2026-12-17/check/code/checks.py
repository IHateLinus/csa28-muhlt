"""critical looks at data and definitions, and alternative readings"""
import uproot,sys
from lib2 import *
EV={s:load(s)[0] for s in SAMP}
def near(a,b,c=0.05): return (dR(a[:,1],a[:,2],b[:,1],b[:,2])<c).any(1) if len(a) and len(b) else np.zeros(len(a),bool)
def real(e,x,rot=0):
    t=e['tp'];t=t[t[:,0]>2][:,:3].copy();p=e['pu'];p=p[(p[:,0]>2)&(p[:,3]==0)][:,:3].copy();t[:,2]+=rot;p[:,2]+=rot; return near(x,t)|near(x,p)
L1={}
for s in SAMP:
    for f in sorted({e['file'] for e in EV[s]}):
        src=[l.split()[1] for l in open(W+'inputs/files.txt') if l.startswith(s) and l.split()[1].split('/')[-1][:-5] in f][0]
        a=uproot.open(src)['probe/t'].arrays(['run','lumi','evt']+[p+'_'+v for p in('l1tk','l1tkfix') for v in('pt','eta','phi')],library='np')
        for i in range(len(a['evt'])): L1[s,int(a['run'][i]),int(a['lumi'][i]),int(a['evt'][i])]={p:np.stack([np.asarray(a[p+'_'+v][i],float) for v in('pt','eta','phi')],1) for p in('l1tk','l1tkfix')}
print('-- 1. method A muons with an L1 muon pt>2 within dR, odd')
for s in SAMP:
    n=0;c={}
    for e in EV[s]:
        if not e['odd'] or not len(e['A']): continue
        l=L1[(s,)+e['key']]; x=e['A']; n+=len(x); rl=real(e,x) if s=='MinBias' else np.ones(len(x),bool)
        for p in('l1tk','l1tkfix'):
            q=l[p][l[p][:,0]>2]
            for w in(0.025,0.05,0.1,0.3):
                m=near(x,q,w); c[p,w]=c.get((p,w),0)+m.sum(); c[p,w,'fake']=c.get((p,w,'fake'),0)+(m&~rl).sum()
    print(s,n,{str(k):int(v) for k,v in c.items()})
print('-- 2. number of L1 muons per event',{s:{p:round(np.mean([(L1[(s,)+e['key']][p][:,0]>2).sum() for e in EV[s]]),3) for p in('l1tk','l1tkfix')} for s in SAMP})
print('-- 3. MinBias odd: muons at |eta|>2.4 (fakes), and real by accident (truth rotated by 0.5,1,..3)')
for m in['A','M1','M1W','M2','M2W','M3','M3W','M4','M4W']:
    hi=f=ac=k=0
    for e in EV['MinBias']:
        if e['odd'] and len(e[m]):
            r=real(e,e[m]); f+=(~r).sum(); hi+=((~r)&(abs(e[m][:,1])>2.4)).sum(); ac+=sum(real(e,e[m],q).sum() for q in(.5,1,1.5,2,2.5,3))/6; k+=len(e[m])
    print(m,'fakes',f,'with |eta|>2.4',hi,'accidental real',round(ac,1),'of',k)
print('-- 4. fakes with a pileup muon pt>2 of another bx within 0.05; with bx0 muon 0.5-2 GeV, odd')
for m in['A','M1','M1W','M3','M3W']:
    o=z=f=0
    for e in EV['MinBias']:
        if e['odd'] and len(e[m]):
            x=e[m][~real(e,e[m])]; p=e['pu']; f+=len(x); o+=near(x,p[(p[:,0]>2)&(p[:,3]!=0)]).sum(); z+=near(x,p[(p[:,0]<=2)&(p[:,0]>1)&(p[:,3]==0)]).sum()
    print(m,'fakes',f,'other bx',o,'bx0 1-2 GeV',z)
print('-- 5. overlap of A and B muons, MinBias odd fakes: A fakes also in M1/M3 (same track dR<0.01)')
n=0;c={'M1':0,'M3':0,'M1W':0,'M3W':0}
for e in EV['MinBias']:
    if e['odd'] and len(e['A']):
        x=e['A'][~real(e,e['A'])]; n+=len(x)
        for k in c: c[k]+=near(x,e[k],0.01).sum()
print(n,{k:int(v) for k,v in c.items()})
print('-- 6. ok table false bins', [(int(i),np.where(~np.load(W+'inputs/tables.npz')['ok'][i])[0].tolist()) for i in range(9)])
print('-- 7. tracks with |eta|>2.6 in M3 (bin clipped to 51):',{s:int(sum((abs(e['M3'][:,1])>=2.6).sum() for e in EV[s])) for s in SAMP})
print('-- 8. MinBias odd fakes A events with many muons',np.bincount([len(e['A']) for e in EV['MinBias'] if e['odd']]),'M1',np.bincount([len(e['M1']) for e in EV['MinBias'] if e['odd']]),'M3W',np.bincount([len(e['M3W']) for e in EV['MinBias'] if e['odd']]))
