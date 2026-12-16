"""Redesigned standalone: build of the candidates with the options of the three steps. NOT CHECKED. One npz per file and half with the candidates of every setup, tracks, truth and L1.
usage: sa.py <even|odd> <processes> <outdir> <setup> ...     setup = name:time:group:form
Pairs, windows, table, k, error: light_sa.py with the stored constants.npz. chi2 cut 20 for pairs below 10 GeV in |eta| cells 0-7, else 10 (A. Yagil 16 Dec).
time   cand = candidate time (median of its segments) inside -6.845 to 6.778 ns, as today. seg = segments outside +-12.5 ns (half a crossing) dropped before pairing, no cut on the candidate, segments without a time kept.
       segv = seg and segments without a time dropped. both = seg and cand. none. Offsets DT, CSC as in ours.py, set on even events.
group  today   = all pairs linked by shared segments are one candidate, pT and direction from the pair with the smallest expected error
       support = same candidates, but the pair confirmed by most other stations sets pT and direction, then the smallest error. A station confirms (a, b) if a segment in it passes as a pair with a and with b
       split   = pairs in the order of support, then error. The best pair makes a candidate with the segments that confirm it. All pairs that use one of these segments are dropped. Repeat
       splitk  = split, but a segment confirms only if its pairs with a and with b also agree with k of (a, b) within 3 expected errors
form   all = every segment. free1 = not claimed by a track that meets the station rule (1 station barrel and overlap, 2 endcap, track eta), new z table, scale 0.95. free2 = same with 2 stations everywhere.
       old2 = the old z table and 2 stations, the form of 15 Dec. freeL = free1 but only tracks matched to the fixed L1 claim (extra)"""
import sys,os,importlib.util,numpy as np,uproot; from multiprocessing import Pool
H=os.path.dirname(os.path.abspath(__file__)); IO=H+'/../../'; sys.path[:0]=[IO+'2026-12-16-standalone-chi2/code']
import chi2_cut as cc; from chi2_cut import m,tc,own,T,reg,nearest,tin,OFF
def mod(n,p): s=importlib.util.spec_from_file_location(n,p); q=importlib.util.module_from_spec(s); s.loader.exec_module(q); return q
mn=mod('m_new',IO+'2026-12-16-z-table/code/match.py'); _z=np.load(IO+'2026-12-16-z-table/out/tables-scale0.95.npz'); TN={k:_z[k] for k in _z.files}
f=m.flat; WT=12.5; BR=sorted(set(cc.BR)|set(mn.BR)|set(m.BR)|set('l1tkfix_pt l1tkfix_eta l1tkfix_phi'.split()))
SID=np.array([0,1,2,3,5,5,6,7,8])
def good_pairs(S,idx):
    i,j=m.same_event_pairs(S,idx); P,e,eta,y,w,D=m.pair_values(S,i,j); h=(np.abs(w)<=T['W'][P,e]).all(1)&np.isfinite(T['A'][P,e,0,0]); i,j,P,e,eta,y,D=[x[h] for x in(i,j,P,e,eta,y,D)]
    k,sk,c=cc.C0(y,D,T,P,e); h=(c<np.where((np.abs(k)>.1)&(e<8),CB,10.))&T['use'][P]; return [x[h] for x in(i,j,eta,k,sk,c)]
CB=20.
def rows(S,i,j,eta,k,sk,c,b,nst,nseg):
    s=S['st'][i[b]]; u=np.abs(k[b]); eb=np.minimum((np.abs(eta[b])/.1).astype(int),m.NETA-1); phi0=m.wrap(S['phi'][i[b]]-np.sign(k[b])*(m.cubic(u)*np.nan_to_num(T['g'][s,eb])).sum(1))
    return np.c_[S['ev'][i[b]],k[b],sk[b],c[b],eta[b],phi0,nst,nseg,s,S['st'][j[b]]]
def build(S,idx,group):
    """candidates (columns of light_sa.build) and their segments: segment row, candidate"""
    i,j,eta,k,sk,c=good_pairs(S,idx); n=len(S['ev']); sid=SID[S['st']]
    if not len(i): return np.zeros((0,10)),np.zeros(0,int),np.zeros(0,int)
    if group!='today':
        N={}
        for q,(a,b) in enumerate(zip(i.tolist(),j.tolist())): N.setdefault(a,{})[b]=q; N.setdefault(b,{})[a]=q
        conf=[]
        for q,(a,b) in enumerate(zip(i.tolist(),j.tolist())):
            x=[l for l in N[a].keys()&N[b].keys() if sid[l]!=sid[a] and sid[l]!=sid[b]]
            if group=='splitk': x=[l for l in x if all(abs(k[r]-k[q])<3*np.hypot(sk[r],sk[q]) for r in(N[a][l],N[b][l]))]
            conf.append(x)
        sup=np.array([len({sid[l] for l in x}) for x in conf])
    if group in('today','support'):
        lab=m.connected_components(m.coo_matrix((np.ones(len(i)),(i,j)),shape=(n,n)),directed=False)[1]; l=lab[i]; o=np.lexsort((sk,l) if group=='today' else (sk,-sup,l)); u,x=np.unique(l[o],return_index=True); b=o[x]
        seg=np.unique(np.r_[i,j]); ci=np.searchsorted(u,lab[seg]); nseg=np.bincount(ci,minlength=len(u)); nst=np.bincount(np.unique(ci*9+sid[seg])//9,minlength=len(u)); return rows(S,i,j,eta,k,sk,c,b,nst,nseg),seg,ci
    used=set(); B=[]; sg=[]; ci=[]
    for q in np.lexsort((sk,-sup)):
        a,b=int(i[q]),int(j[q])
        if a in used or b in used: continue
        x=[a,b]+[l for l in conf[q] if l not in used]; used.update(x); ci+=[len(B)]*len(x); sg+=x; B.append(q)
    sg,ci,B=np.array(sg),np.array(ci),np.array(B); nseg=np.bincount(ci); nst=np.bincount(np.unique(ci*9+sid[sg])//9,minlength=len(B)); return rows(S,i,j,eta,k,sk,c,B,nst,nseg),sg,ci
def one(job):
    lab,p,par,out,V=job; a=uproot.open(p)['probe/t'].arrays(BR,cut=f'evt%2=={par}'); n=len(a); S=m.segments(a); dt=S['st']<4; tm=f(a.ms_time); good=~dt|((tm>-998)&(tm!=0)); t=tm-np.where(dt,OFF[1],OFF[0]); rp=lambda b:np.repeat(np.arange(n),m.num(a[b]))
    C=lambda q:np.c_[rp(q+'_pt'),f(a[q+'_eta']),f(a[q+'_phi']),f(a[q+'_pt'])]; trk=C('trk'); l1=C('l1tkfix'); l1=l1[l1[:,3]>2]; L=nearest(trk[:,:3],l1[:,:3])[1]<.025
    q=mn.pairs(a,TN); k=mn.passes(q,float(TN['scale']),TN['D']); ns=mn.nst(mn.mask(q,k)); r1=ns>=np.where(reg(trk[:,1])==2,2,1); qo=own.pairs(a,cc.TO); ko=own.passes(qo,cc.SC,cc.DC); no=own.nst(own.mask(qo,ko)); nm_=len(S['ev'])
    def claim(q,k,ok): u=np.zeros(nm_,bool); u[q['m'][k&ok[q['t']]]]=True; return u
    U={'all':np.zeros(nm_,bool),'free1':claim(q,k,r1),'free2':claim(q,k,ns>=2),'old2':claim(qo,ko,no>=2),'freeL':claim(q,k,r1&L)}
    base={'seg':S['ok']&(~good|(np.abs(t)<WT)),'segv':S['ok']&good&(np.abs(t)<WT)}; base['both']=base['seg']; base['cand']=base['none']=S['ok']; r={}
    for nm,tim,grp,form in V:
        c,sg,ci=build(S,np.where(base[tim]&~U[form])[0],grp); g=good[sg]; ct=tc.ctime(dict(x=np.zeros(len(c)),seg=np.c_[ci,dt[sg],t[sg]][g]),(0.,0.)); h=tin(ct) if tim in('cand','both') else np.ones(len(c),bool); r['c|'+nm]=np.c_[c,ct][h]
    # truth, and what happened to the track of each muon
    tp=C('tp'); pu=C('pumu'); bx=f(a.pumu_bx); mu=(tp[:,3]>3)&(np.abs(tp[:,1])<2.4)&(np.hypot(f(a.tp_vx),f(a.tp_vy))<1); r['real']=np.r_[tp[tp[:,3]>2],pu[(pu[:,3]>2)&(bx==0)]]; r['other']=pu[(pu[:,3]>2)&(bx!=0)]
    _,own_,_,_=m.track_segments(a); tid=np.where(mu)[0]; near,dr=nearest(tp[mu][:,:3],trk[:,:3],trk[:,3]>3); has=dr<.05; same=np.zeros(len(tid)); anyp=np.zeros(len(tid)); nfree=np.zeros((len(tid),2)); st_=SID[S['st']]
    for x in np.where(has)[0]: s=q['t']==near[x]; anyp[x]=s.sum(); same[x]=(own_[q['m'][s]]==tid[x]).sum()
    for x,u in enumerate(tid): s=(own_==u)&S['ok']; nfree[x]=len(set(st_[s])),len(set(st_[s&~U['free1']]))
    r['mu']=np.c_[tp[mu],has,np.where(has,ns[near],-1),np.where(has,r1[near],0),np.where(has,L[near],0),anyp,same,nfree,nearest(tp[mu][:,:3],l1[:,:3])[1]<.025]  # ev eta phi pt | track, stations, rule ok, linked, pairs near, own pairs near, own stations, own free stations, muon linked
    r['trk']=np.c_[trk,ns,r1,no,L]; r['l1']=l1; tt=np.abs(t[(own_>=0)&S['ok']&good]); r['tseg']=np.r_[len(tt),(tt<WT).sum(),((own_>=0)&S['ok']&~good).sum(),(S['ok']).sum(),(S['ok']&~good).sum(),base['seg'].sum()]; r['n']=n
    np.savez_compressed(f'{out}/{lab}__{os.path.basename(p)[:-5]}.npz',**r); return lab,n
if __name__=='__main__':
    half,NP,out=sys.argv[1],int(sys.argv[2]),sys.argv[3]; os.makedirs(out,exist_ok=True); V=[s.split(':') for s in sys.argv[4:]]; par={'even':0,'odd':1}[half]; print(half,V)
    with Pool(NP) as P: Q=P.map(one,[(l,p,par,out,V) for l,p in cc.paths() if l in('BsToMuMu','ZMM','MinBias')],chunksize=1)
    print('files',len(Q),'events',sum(n for _,n in Q)); print('END ok')
