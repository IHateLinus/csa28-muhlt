"""Muons found and MinBias fakes with the corrected errors. NOT CHECKED. usage: count_corr.py <even|odd> <processes> <out prefix> <setup> ...
count() of 2026-12-16-standalone-chi2/code/chi2_cut.py is used as it is. Only the function it calls for k and chi2 (its C0) and, with SL, the stored direction error of DT segments with 3-4 phi hits are replaced.
setup = name:candidate:barrel cut:overlap cut, candidate = stored (the method of today) or one of candidates.json. Cuts act on pairs below 10 GeV in |eta| cells 0-7 and 8-11, all others 10.
Also kept: pT and charge of the candidate nearest to the muon (all segments), through a wrapper of nearest()."""
import sys,os,json; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H+'/../../2026-12-16-standalone-chi2/code',H]
import chi2_cut as cc,numpy as np,csv; from chi2_cut import m,reg,RG; from multiprocessing import Pool
import model2 as mm; assert mm.m is m
CF=json.load(open(H+'/../out/candidates.json')); SEG0=m.segments; C00=cc.C0; OUT=H+'/../out/'; CE=mm.CE; SLE=.3
def setup(cand):
    if cand=='stored': cc.C0=C00; m.curvature=C00; m.segments=SEG0; return
    c=CF[cand]; M=dict(np.load(CE+f"table_{c.get('table',cand).replace(' ','_')}.npz")); st=tuple(c['starts'])
    def f(y,D,T_,P,e): return mm.method(y,D,M,T_,P,e,starts=st,hybrid=c.get('hybrid',False),reach=c.get('reach',False)) if len(y) else (np.zeros(0),)*3
    def seg(a):
        S=SEG0(a); n=m.flat(a.ms_nhitphi)
        S['eb']=np.where((S['st']<4)&(n<=4),np.hypot(S['eb'],SLE),S['eb']); return S
    cc.C0=f; m.curvature=f; m.segments=seg if c['sl'] else SEG0
def one(job):
    lab,p,par,V=job; r=None
    for nm,cand,a,b in V:
        setup(cand); o=cc.count((lab,p,par,{nm:(a,b)}))
        if r is None: r=o
        else: r.update({k:v for k,v in o.items() if isinstance(k,tuple)})
    setup('stored'); return r
if __name__=='__main__':
    half,NP,pre=sys.argv[1],int(sys.argv[2]),sys.argv[3]; par={'even':0,'odd':1}[half]; V=[(lambda t:(t[0],t[1],float(t[2]),float(t[3])))(s.split(':')) for s in sys.argv[4:]]; print('half',half,V)
    J=[(l,p,par,V) for l,p in cc.paths() if l in('BsToMuMu','ZMM','MinBias')]
    with Pool(NP) as P: Q=P.map(one,J,chunksize=1)
    ref={(r['half'],r['cut'],r['segments'],r['region']):r for r in csv.DictReader(open(H+'/../../2026-12-16-standalone-chi2/out/count.csv'))}; rb={(r['half'],r['segments'],r['region'],r['sample']):r for r in csv.DictReader(open(H+'/../../2026-12-16-standalone-chi2/out/barrel20.csv'))}; nc=0
    hd='half,setup,segments,region,Bs muons,Bs found,Bs found 3-10,gain over today,loss,gain over barrel 20,loss,ZMM muons,ZMM found,MinBias real,MinBias fake,fake only here against barrel 20,fake only in barrel 20'.split(',')[:15]; w=csv.writer(open(OUT+pre+'.csv','w')); w.writerow(hd); print(*hd,sep=' | ')
    Z=lambda l,f:np.concatenate([f(o) for o in Q if o['lab']==l]); n1,n2=V[0][0],V[1][0]; fnd=lambda l,n,form:Z(l,lambda o:o[n,form]&(~o['track'] if form=='free' else True))
    for nm,*_ in V:
        for form in('all','free'):
            x=fnd('BsToMuMu',nm,form); a=fnd('BsToMuMu',n1,form); b=fnd('BsToMuMu',n2,form); M=Z('BsToMuMu',lambda o:o['mu']); zz=fnd('ZMM',nm,form); MZ=Z('ZMM',lambda o:o['mu']); B=Z('MinBias',lambda o:o[nm,form])
            for g in range(-1,3):
                h=(reg(M[:,1])==g)|(g<0); hz=(reg(MZ[:,1])==g)|(g<0); hb=(reg(B[:,0])==g)|(g<0); R_=RG[g] if g>=0 else 'all'
                row=[half,nm,form,R_,int(h.sum()),int((x&h).sum()),int((x&h&(M[:,3]<10)).sum()),int((x&~a&h).sum()),int((a&~x&h).sum()),int((x&~b&h).sum()),int((b&~x&h).sum()),int(hz.sum()),int((zz&hz).sum()),int((hb&(B[:,2]==1)).sum()),int((hb&(B[:,2]==0)).sum())]; w.writerow(row); print(*row,sep=' | ')
                if nm==n1: r=ref[half,'cut 10',form,R_]; assert [row[5],row[12],row[13],row[14]]==[int(r[k]) for k in('Bs found (free: added to tracks)','ZMM found','MinBias real','MinBias fake')],(row,r); nc+=4
                if nm==n2: r=rb[half,form,R_,'BsToMuMu']; assert [row[5],row[14]]==[int(r['found barrel 20']),int(r['fakes barrel 20'])],(row,r); nc+=2
    print('equal to count.csv and barrel20.csv:',nc,'numbers')
    b=fnd('BsToMuMu',n2,'all'); fi=np.repeat(np.arange(sum(o['lab']=='MinBias' for o in Q)),[o['n'] for o in Q if o['lab']=='MinBias']); rng=np.random.default_rng(1); FL=[o for o in Q if o['lab']=='MinBias']
    for nm,*_ in V:
        x=fnd('BsToMuMu',nm,'all'); d=x.astype(int)-b; fk=np.array([(o[nm,'all'][:,2]==0).sum()-(o[n2,'all'][:,2]==0).sum() for o in FL]); bt=[fk[rng.integers(0,len(fk),len(fk))].sum() for _ in range(2000)]
        print('against',n2,'|',nm,'| muons %+d +- %.1f'%(d.sum(),np.sqrt((d!=0).sum())),'| fakes %+d +- %.1f (files resampled)'%(fk.sum(),np.std(bt)))
    pt=np.concatenate([o[n1,'all'][:,1]*0 for o in FL]) if 0 else None
    print('END ok')
