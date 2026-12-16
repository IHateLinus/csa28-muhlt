"""chi2 cut of our standalone for 99.5% of the muons, barrel and overlap, pT 3-10 GeV (16 Dec 2026). NOT CHECKED. usage: chi2_cut.py <processes>
DERIVE, even events, all 7 signal samples. Muon = prompt, pT 3-10, |eta| < 2.4. Its pairs = own segments (simulation label) in two different stations, inside the windows, pair type in use.
  The muon's value = the smallest chi2 of its pairs, because one passing pair is enough. Cut = 99.5% quantile of it, per region. Error = bootstrap.
APPLY. Pair in |eta| cell 0-0.8 barrel, 0.8-1.2 overlap (table cells are 0.1 wide), pair pT < 10 GeV gets the new cut, all others keep 10. Nothing else changes.
COUNT, candidates with the time window -6.845 to 6.778 ns. 'all' = all segments, pT > 3. 'free' = unclaimed segments, pT > 5, as designed. Found dR < 0.2. Fake = no true muon of crossing 0 above 2 GeV within 0.2."""
import sys,os,csv,numpy as np,uproot; from multiprocessing import Pool
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H+'/../../2026-12-16-standalone-vs-release/code',H+'/../../2026-12-15-standalone-time-cut/code']
import time_cut as tc; from time_cut import m,own,T,TO,SC,DC; from lib import nearest,tin,reg,RG,pbin,PN,CONE; from ours import OFF,BR
O=H+'/../out/'; f=m.flat; C0=m.curvature
def paths(): return [(l,p.replace('probe-v14-prod-v1','probe-v15-prod-v1')) for l,p in own.files()]
def truth(a):
    rep=np.repeat(np.arange(len(a)),m.num(a.tp_pt)); t=np.c_[rep,f(a.tp_eta),f(a.tp_phi),f(a.tp_pt)]; return t,(t[:,3]>3)&(np.abs(t[:,1])<2.4)&(np.hypot(f(a.tp_vx),f(a.tp_vy))<1)
def derive(job):
    lab,p=job; a=uproot.open(p)['probe/t'].arrays(BR,cut='evt%2==0'); S=m.segments(a); _,tp,_,_=m.track_segments(a); t,pr=truth(a); k=np.where(S['ok']&(tp>=0))[0]; k=k[pr[tp[k]]]
    i,j=m.same_event_pairs(S,k); s=tp[i]==tp[j]; i,j=i[s],j[s]; P,e,eta,y,w,D=m.pair_values(S,i,j); h=np.isfinite(T['A'][P,e,0,0])&T['use'][P]; h[h]&=(np.abs(w[h])<=T['W'][P[h],e[h]]).all(1); i,P,e,y,D=[x[h] for x in(i,P,e,y,D)]
    if not len(i): return np.zeros((0,5))
    c=C0(y,D,T,P,e)[2]; q=tp[i]; o=np.lexsort((c,q)); u,x=np.unique(q[o],return_index=True); b=o[x]; return np.c_[t[u,3],t[u,1],c[b],np.full(len(u),m.LAB.index(lab)),e[b]]
def count(job):
    lab,p,par,var=job; a=uproot.open(p)['probe/t'].arrays(BR,cut=f'evt%2=={par}'); n=len(a); S=m.segments(a); q=own.pairs(a,TO); kk=own.passes(q,SC,DC); mt=own.nst(own.mask(q,kk))>=2; used=np.zeros(len(S['ev']),bool); used[q['m'][kk&mt[q['t']]]]=True
    tm=f(a.ms_time); dt=S['st']<4; good=~dt|((tm>-998)&(tm!=0)); t=tm-np.where(dt,OFF[1],OFF[0]); tt,pr=truth(a); pu=np.c_[np.repeat(np.arange(n),m.num(a.pumu_pt)),f(a.pumu_eta),f(a.pumu_phi),f(a.pumu_pt),f(a.pumu_bx)]; real=np.r_[tt[tt[:,3]>2][:,:3],pu[(pu[:,3]>2)&(pu[:,4]==0)][:,:3]]
    out={'lab':lab,'par':par,'n':n,'mu':tt[pr],'file':os.path.basename(p)[:-5]}
    for nm,cut in var.items():
        def curv(y,D,T_,P,e,cut=cut):  # chi2 scaled so that the fixed comparison with m.CHI2 = 10 applies the cut of the region
            k,sk,c=C0(y,D,T_,P,e); lo=np.abs(k)>.1; return k,sk,c*10/np.where(lo&(e<8),cut[0],np.where(lo&(e<12),cut[1],10.))
        m.curvature=curv
        for form in('all','free'):
            c,seg,ci=tc.candidates(S,np.where(S['ok']&~(used&(form=='free')))[0]); g=good[seg]; ct=tc.ctime(dict(x=np.zeros(len(c)),seg=np.c_[ci,dt[seg],t[seg]][g]),(0.,0.)); x=c[(np.abs(c[:,1])<(1/3 if form=='all' else 1/5))&tin(ct)][:,[0,4,5,1]]
            if lab=='MinBias': r=nearest(x[:,:3],real)[1]<CONE; out[nm,form]=np.c_[x[:,1],1/np.abs(x[:,3]),r]
            else: out[nm,form]=nearest(tt[pr][:,:3],x[:,:3])[1]<CONE
        m.curvature=C0
    if lab!='MinBias': trk=np.c_[np.repeat(np.arange(n),m.num(a.trk_pt)),f(a.trk_eta),f(a.trk_phi)][mt]; out['track']=nearest(tt[pr][:,:3],trk)[1]<.05
    return out
if __name__=='__main__':
    NP=int(sys.argv[1]); P_=paths(); rng=np.random.default_rng(1)
    with Pool(NP) as P: Z=np.concatenate(P.map(derive,[x for x in P_ if x[0]!='MinBias'],chunksize=1))
    r=reg(Z[:,1]); b=pbin(Z[:,0]); CUT={}; rows=[]
    for g in range(3):
        for q,nm in((0,'3-4'),(1,'4-5'),(2,'5-10'),(-1,'3-10')):
            h=(r==g)&((b==q) if q>=0 else (b<3)); c=Z[h,2]; bt=[np.percentile(c[rng.integers(0,len(c),len(c))],99.5) for _ in range(300)]; pq=np.percentile(c,[90,95,98,99,99.5]); rows.append([RG[g],nm,len(c),'%.2f'%(100*(c<10).mean()),*['%.1f'%v for v in pq],'%.1f-%.1f'%tuple(np.percentile(bt,[16,84]))])
            if q<0: CUT[g]=(pq[3],pq[4])
    w=csv.writer(open(O+'derive.csv','w')); hd=['region','true pT','muons with a pair in the windows','% below 10','q90','q95','q98','q99','q99.5','q99.5 68% range']; w.writerow(hd); w.writerows(rows); print('EVEN, smallest chi2 of the muon'); print(*hd,sep=' | '); [print(*x,sep=' | ') for x in rows]
    np.save(O+'minchi2_even.npy',Z)
    V={'cut 10':(10,10),'flat 15':(15,15),'flat 20':(20,20),'99%':(CUT[0][0],CUT[1][0]),'99.5%':(CUT[0][1],CUT[1][1])}; print('cuts barrel, overlap',{k:tuple(round(float(x),1) for x in v) for k,v in V.items()})
    J=[(l,p,par,V) for l,p in P_ if l in('BsToMuMu','ZMM','MinBias') for par in(0,1)]
    with Pool(NP) as P: Q=P.map(count,J,chunksize=1)
    rows=[]
    for par,pn in((1,'odd'),(0,'even')):
        for nm in V:
            for form in('all','free'):
                for g in range(-1,3):
                    row=[pn,nm,form,RG[g] if g>=0 else 'all']
                    for l in('BsToMuMu','ZMM'):
                        R=[o for o in Q if o['lab']==l and o['par']==par]; M=np.concatenate([o['mu'] for o in R]); F=np.concatenate([o[nm,form] if form=='all' else o[nm,form]&~o['track'] for o in R]); h=(reg(M[:,1])==g)|(g<0); lo=h&(M[:,3]<10); row+=[int(F[h].sum()),int(h.sum())]+([int(F[lo].sum()),int(lo.sum())] if l=='BsToMuMu' else [])
                    B=np.concatenate([o[nm,form] for o in Q if o['lab']=='MinBias' and o['par']==par]); h=(reg(B[:,0])==g)|(g<0); row+=[int((h&(B[:,2]==1)).sum()),int((h&(B[:,2]==0)).sum())]; rows.append(row)
    hd='half,cut,segments,region,Bs found (free: added to tracks),Bs muons,Bs found 3-10,Bs muons 3-10,ZMM found,ZMM muons,MinBias real,MinBias fake'.split(','); w=csv.writer(open(O+'count.csv','w')); w.writerow(hd); w.writerows(rows); print(*hd,sep=' | '); [print(*x,sep=' | ') for x in rows]
    # the muons only the release L2 finds, pilot
    L=list(csv.DictReader(open(H+'/../../2026-12-16-standalone-vs-release/out/L2_only_muons_pilot.csv'))); R=sorted([o for o in Q if o['lab']=='BsToMuMu' and o['par']==1],key=lambda o:o['file'])[:9]; M=np.concatenate([o['mu'] for o in R])
    for nm in V:
        F=np.concatenate([o[nm,'all'] for o in R]); z=[]
        for x in L:
            k=np.where((np.abs(M[:,3]-float(x['true pt']))<.0051)&(np.abs(M[:,1]-float(x['true eta']))<.0051))[0]; assert len(k)==1,x; z.append((x['step'],F[k[0]]))
        print('pilot, L2 only',len(z),nm,'found by ours now',sum(v for _,v in z),'of these chi2 losses',sum(v for s,v in z if s=='chi2'),'of',sum(s=='chi2' for s,_ in z))
    print('END ok')
