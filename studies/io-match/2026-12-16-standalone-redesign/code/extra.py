"""After the freeze. 1. step 2 against step 1, paired. 2. the 41 muons of the pilot that only the release standalone found (odd), and the 8 whose own pair was right. NOT CHECKED."""
from ana import *
for d,n,a,b in(('even2','even','time_all','sup_all'),('odd','odd','time_all','sup_all')):
    B,M=load(d,'BsToMuMu'),load(d,'MinBias')
    for pt in(3,5):
        f=[hit(B['mu'],cand(B,s,pt),.2) for s in(a,b)]; x=[cand(M,s,pt) for s in(a,b)]; k=[y[~hit(y,M['real'],.2),0] for y in x]; r=reg(B['mu'][:,1]); print(n,'pT >',pt,'step 2 against step 1: gained',(f[1]&~f[0]).sum(),'lost',(f[0]&~f[1]).sum(),'by region gained',[int((f[1]&~f[0]&(r==g)).sum()) for g in range(3)],'lost',[int((f[0]&~f[1]&(r==g)).sum()) for g in range(3)],'fakes %+d +- %.1f'%(len(k[1])-len(k[0]),err(M,k[1],k[0])))
V='/../../2026-12-16-standalone-vs-release/out/'; L=list(csv.DictReader(open(H+V+'L2_only_muons_pilot.csv'))); U={(r['true pt'],r['true eta']):r['own pair right'] for r in csv.DictReader(open(H+V+'pulled_pilot.csv'))}; mu=B['mu']; F={s:hit(mu,cand(B,s,3),.2) for s in('base_all','time_all','sup_all')}; G=[]
for x in L:
    k=np.where((np.abs(mu[:,3]-float(x['true pt']))<.0051)&(np.abs(mu[:,1]-float(x['true eta']))<.0051))[0]; assert len(k)>=1; k=k[:1] if len(k)==1 else k[np.argsort(mu[k,0])[:1]]; G.append((U.get((x['true pt'],x['true eta']))=='1',*[bool(F[s][k[0]]) for s in F]))
G=np.array(G); print('pilot, L2 only',len(G),'found with baseline, step 1, step 2:',G[:,1:].sum(0).tolist(),'| the',G[:,0].sum(),'with a right own pair:',G[G[:,0]][:,1:].sum(0).tolist())
