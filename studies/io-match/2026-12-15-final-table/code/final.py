"""The one table of the results slides (15 Dec 2026). NOT CHECKED. Odd events, BsToMuMu, ZMM, MinBias. usage: final.py
Same rules and matching as studies/timing/2026-12-15-two-paths-consistent/code/evaluate.py. Adds the fixed L1 to both chains.
R = stored release muons (L1 as released). R fix = release chain rerun with the fixed L1 (release-fixed-l1-v1). N all = our muons, no L1.
N trigger, N trigger fix = N all within dR 0.025 of an L1 tracker muon above 2 GeV, as released and fixed."""
import sys,os,csv; sys.path.insert(0,'/home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-15-two-paths-consistent/code'); O=os.path.dirname(os.path.abspath(__file__))+'/../out/'
from match import *; from collections import Counter,defaultdict
T=load_tables(); SC,DC=float(T['scale']),T['D']; NM=['R','R fix','N all','N trigger','N trigger fix']
X=BR+'run lumi tp_pt tp_eta tp_phi tp_vx tp_vy l3_pt l3_eta l3_phi l1tk_pt l1tk_eta l1tk_phi l1tkfix_pt l1tkfix_eta l1tkfix_phi pumu_pt pumu_eta pumu_phi pumu_bx'.split()
dR=lambda e1,p1,e2,p2:np.hypot(np.subtract.outer(e1,e2),wrap(np.subtract.outer(p1,p2)))
near=lambda e1,p1,e2,p2,c:(dR(e1,p1,e2,p2)<c).any(1) if len(e2) and len(e1) else np.zeros(len(e1),bool)
PB=[3,4,5,10,1e9]; PN=['3-4','4-5','5-10','>10']; N=Counter(); K=Counter(); Q=Counter(); fp=Counter(); per=defaultdict(list)
for lab,path in files():
    if lab not in('BsToMuMu','ZMM','MinBias'): continue
    a=uproot.open(path)['probe/t'].arrays(X,cut='evt%2==1'); p=pairs(a,T); F=nst(mask(p,passes(p,SC,DC)))>=2; o=0; A={b:ak.to_list(a[b]) for b in X if not b.startswith('ms_')}
    z=np.load(path.replace('probe-v14-prod-v1','release-fixed-l1-v1/prod')[:-5]+'.npz'); ix={tuple(e):n for n,e in enumerate(z['ev'])}; assert len(ix)==len(a); l3=z['l3']
    for i in range(len(a)):
        x={b:np.asarray(A[b][i],float) for b in A}; nt=len(x['trk_pt']); k=F[o:o+nt]; o+=nt; r=l3[l3[:,0]==ix[int(x['run']),int(x['lumi']),int(x['evt'])]]; r=r[r[:,1]>3]; q=x['l3_pt']>3
        S={'R':[x['l3_'+c][q] for c in('pt','eta','phi')],'R fix':[r[:,1],r[:,2],r[:,3]],'N all':[x['trk_'+c][k] for c in('pt','eta','phi')]}
        for nm,L in(('N trigger','l1tk'),('N trigger fix','l1tkfix')): g=x[L+'_pt']>2; m=k&near(x['trk_eta'],x['trk_phi'],x[L+'_eta'][g],x[L+'_phi'][g],.025); S[nm]=[x['trk_'+c][m] for c in('pt','eta','phi')]
        if lab=='MinBias':
            t1=x['tp_pt']>2; t2=(x['pumu_pt']>2)&(x['pumu_bx']==0); te=np.r_[x['tp_eta'][t1],x['pumu_eta'][t2]]; tp=np.r_[x['tp_phi'][t1],x['pumu_phi'][t2]]
            for nm,(pt,e,ph) in S.items():
                h=near(e,ph,te,tp,.05); per[nm].append([h.sum(),(~h).sum()])
                for j in range(len(pt)): fp[nm,'real' if h[j] else 'fake',RG[region(e[j])],PN[np.searchsorted(PB,pt[j],'right')-1]]+=1
            continue
        t=(x['tp_pt']>3)&(np.abs(x['tp_eta'])<2.4)&(np.hypot(x['tp_vx'],x['tp_vy'])<1); e0,p0=x['tp_eta'][t],x['tp_phi'][t]; b=np.searchsorted(PB,x['tp_pt'][t],'right')-1; g=region(e0); H_={nm:near(e0,p0,e,ph,.05) for nm,(pt,e,ph) in S.items()}
        for j in range(len(e0)):
            c=(lab,RG[g[j]],PN[b[j]]); N[c]+=1
            for nm in NM: K[(nm,)+c]+=int(H_[nm][j])
            for u,v in(('R fix','N all'),('R fix','N trigger fix')): Q[u,v,lab,RG[g[j]],(int(H_[u][j]),int(H_[v][j]))]+=1
w=csv.writer(open(O+'found.csv','w')); w.writerow(['path','sample','region','pt','found','muons'])
for nm in NM:
    for l in('BsToMuMu','ZMM'):
        for g in RG+['all']:
            for b in PN+['all']: c=[(l,x,y) for x in RG for y in PN if g in(x,'all') and b in(y,'all')]; w.writerow([nm,l,g,b,sum(K[(nm,)+q] for q in c),sum(N[q] for q in c)])
w=csv.writer(open(O+'minbias.csv','w')); w.writerow(['path','events','quantity','count','per_event','error'])
for nm in NM:
    z=np.array(per[nm],float)
    for i,q in enumerate(('real objects','fake objects')): w.writerow([nm,len(z),q,int(z[:,i].sum()),round(z[:,i].mean(),4),round(z[:,i].std()/len(z)**.5,4)])
w=csv.writer(open(O+'minbias_cells.csv','w')); w.writerow(['path','kind','region','pt','objects']); w.writerows([[*k,v] for k,v in sorted(fp.items())])
w=csv.writer(open(O+'paired.csv','w')); w.writerow(['first','second','sample','region','only_first','only_second','both','none'])
for u,v in(('R fix','N all'),('R fix','N trigger fix')):
    for l in('BsToMuMu','ZMM'):
        for g in RG: w.writerow([u,v,l,g]+[Q[u,v,l,g,c] for c in((1,0),(0,1),(1,1),(0,0))])
d=np.array(per['R fix'])[:,1]-np.array(per['N trigger fix'])[:,1]; e=np.array(per['R fix'])[:,1]-np.array(per['N all'])[:,1]; print('fakes per event, R fix - N trigger fix %.4f +- %.4f | R fix - N all %.4f +- %.4f'%(d.mean(),d.std()/len(d)**.5,e.mean(),e.std()/len(e)**.5)); print('END ok')
