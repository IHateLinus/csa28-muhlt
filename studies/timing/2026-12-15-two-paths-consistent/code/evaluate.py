"""Muons found, real and fake objects, and MinBias event fractions of the two paths. ODD events only (15 Dec 2026). NOT CHECKED. usage: evaluate.py
Rules of studies/io-match/2026-12-15-proper-comparison/code/compare.py, unchanged: object pT > 3. Muon = prompt, tp_pt > 3, |eta| < 2.4, r < 1 cm. Found = object within dR 0.05 of it.
MinBias object is real within dR 0.05 of any true muon (pT > 2, signal or in-time pileup, decays in flight included), else fake.
R = l3_* (hltPhase2L3Muons of the release, L1 as released). N all = global tracks > 3 GeV with >= 2 DT/CSC stations of our own matching, pull and direction cuts.
N trigger = N all within dR 0.025 of an L1 tracker muon as released, pt > 2. 'N all, no dir' only shows what the direction cut does."""
from match import *; from collections import Counter,defaultdict
T=load_tables(); SC,DC=float(T['scale']),T['D']; NM=['R','N all','N trigger','N all, no dir']; TH=[3,5,10,20]
X=BR+'run lumi tp_pt tp_eta tp_phi tp_vx tp_vy l3_pt l3_eta l3_phi l1tk_pt l1tk_eta l1tk_phi pumu_pt pumu_eta pumu_phi pumu_bx'.split()
dR=lambda e1,p1,e2,p2:np.hypot(np.subtract.outer(e1,e2),wrap(np.subtract.outer(p1,p2)))
near=lambda e1,p1,e2,p2,c:(dR(e1,p1,e2,p2)<c).any(1) if len(e2) and len(e1) else np.zeros(len(e1),bool)
PB=[3,4,5,10,1e9]; PN=['3-4','4-5','5-10','>10']
N=Counter(); K=Counter(); per=defaultdict(list); ME=defaultdict(list); fr=Counter(); seen=Counter(); fp=Counter()
for lab,path in files():
    a=uproot.open(path)['probe/t'].arrays(X,cut='evt%2==1'); p=pairs(a,T); FD=nst(mask(p,passes(p,SC,DC)))>=2; FN=nst(mask(p,passes(p,SC)))>=2; o=0
    A={b:ak.to_list(a[b]) for b in X if not b.startswith('ms_')}
    for i in range(len(a)):
        x={b:np.asarray(A[b][i],float) for b in A}; nt=len(x['trk_pt']); d,n=FD[o:o+nt],FN[o:o+nt]; o+=nt; seen[lab,int(x['run']),int(x['lumi']),int(x['evt'])]+=1
        q=x['l3_pt']>3; z=x['l1tk_pt']>2; m=near(x['trk_eta'],x['trk_phi'],x['l1tk_eta'][z],x['l1tk_phi'][z],.025)
        S={'R':(x['l3_pt'][q],x['l3_eta'][q],x['l3_phi'][q])}
        for nm,k in (('N all',d),('N trigger',d&m),('N all, no dir',n)): S[nm]=(x['trk_pt'][k],x['trk_eta'][k],x['trk_phi'][k])
        if lab=='MinBias':
            t1=x['tp_pt']>2; t2=(x['pumu_pt']>2)&(x['pumu_bx']==0); te=np.r_[x['tp_eta'][t1],x['pumu_eta'][t2]]; tp=np.r_[x['tp_phi'][t1],x['pumu_phi'][t2]]
            for nm,(pt,e,ph) in S.items():
                r=near(e,ph,te,tp,.05); u=len(np.unique(dR(e[r],ph[r],te,tp).argmin(1))) if r.any() else 0; ME[nm].append([r.sum(),(~r).sum(),u])
                for j in range(len(pt)): fp[nm,'real' if r[j] else 'fake',RG[region(e[j])],PN[np.searchsorted(PB,pt[j],'right')-1]]+=1
                for h in TH: fr[nm,h]+=int((pt>h).any()); fr[nm,h,'real']+=int((pt[r]>h).any())
            continue
        t=(x['tp_pt']>3)&(np.abs(x['tp_eta'])<2.4)&(np.hypot(x['tp_vx'],x['tp_vy'])<1); e0,p0=x['tp_eta'][t],x['tp_phi'][t]; b=np.searchsorted(PB,x['tp_pt'][t],'right')-1; g=region(e0)
        for j in range(len(e0)): N[lab,RG[g[j]],PN[b[j]]]+=1
        H_={nm:near(e0,p0,e,ph,.05) for nm,(pt,e,ph) in S.items()}
        for nm,h in H_.items():
            for j in np.where(h)[0]: K[nm,lab,RG[g[j]],PN[b[j]]]+=1
        for j in range(len(e0)): K['both R and N all',lab,RG[g[j]],PN[b[j]]]+=int(H_['R'][j]&H_['N all'][j]); K['both R and N trigger',lab,RG[g[j]],PN[b[j]]]+=int(H_['R'][j]&H_['N trigger'][j])
print('events seen twice',sum(v>1 for v in seen.values())); labs=sorted({k[0] for k in N}); bino=lambda k,n:(k/n*(1-k/n)/n)**.5
def wilson(k,n): z=1.; c=(k/n+z*z/2/n)/(1+z*z/n); h=z/(1+z*z/n)*np.sqrt(k/n*(1-k/n)/n+z*z/4/n/n); return c-h,c+h
w=csv.writer(open(OUT+'found.csv','w')); w.writerow(['path','sample','region','pt','found','muons'])
for nm in NM+['both R and N all','both R and N trigger']:
    for l in labs:
        for g in RG+['all']:
            for b in PN+['all']: w.writerow([nm,l,g,b,sum(K[nm,l,g_,b_] for g_ in(RG if g=='all' else [g]) for b_ in(PN if b=='all' else [b])),sum(N[l,g_,b_] for g_ in(RG if g=='all' else [g]) for b_ in(PN if b=='all' else [b]))])
for r in csv.DictReader(open(OUT+'found.csv')):
    if r['sample'] in('BsToMuMu','ZMM') and (r['pt']=='all' or not r['path'].startswith('both')): k,n=int(r['found']),max(int(r['muons']),1); print(r['path'],r['sample'],r['region'],r['pt'],f'{k}/{n} = {k/n:.3f} +- {bino(k,n):.3f}')
    elif r['region']=='all' and r['pt']=='all': print(r['path'],r['sample'],r['found'],r['muons'])
w=csv.writer(open(OUT+'minbias.csv','w')); w.writerow(['path','events','quantity','count','per_event','error'])
for nm in NM:
    z=np.array(ME[nm],float)
    for i,q in enumerate(('real objects','fake objects','distinct true muons')): r=[nm,len(z),q,int(z[:,i].sum()),round(z[:,i].mean(),4),round(z[:,i].std()/len(z)**.5,4)]; w.writerow(r); print(*r)
w=csv.writer(open(OUT+'minbias_cells.csv','w')); w.writerow(['path','kind','region','pt','objects']); w.writerows([[*k,v] for k,v in sorted(fp.items())])
w=csv.writer(open(OUT+'event_fractions.csv','w')); w.writerow(['path','pt_above','events_with_muon','of_them_with_real_muon_above','events','fraction','lo68','hi68'])
for nm in NM:
    n=len(ME[nm])
    for h in TH: k=fr[nm,h]; r=[nm,h,k,fr[nm,h,'real'],n,round(k/n,5),*[round(x,5) for x in wilson(k,n)]]; w.writerow(r); print(*r)
print('END ok')
