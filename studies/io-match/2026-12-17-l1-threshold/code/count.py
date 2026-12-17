"""Release against ours with the L1 threshold of the release. usage: count.py <processes>
A. Yagil, 17 Dec, "do 1 & 2", item 1 = 3.5 GeV for the comparison, 2 GeV shown separately.
Release (fixed L1). Its L2 seeds need an L1 tracker muon of 3.5 GeV (hltL2MuonSeedsFromL1TkMuon, minPL1Tk, cut on phPt, Phase2L2MuonSeedCreator.cc). Seen in its output, an event without one gives no muon, and in an event with one the muons near L1 muons of 2 to 3.5 GeV are kept too.
Ours. New z table, scale 0.95, 12.5 ns window, one station in barrel and overlap, two in the endcap, pT > 3, L1 match within 0.025 of a fixed L1 muon:
  same start  the event has a fixed L1 muon >= 3.5 GeV, the track matches one above 2 GeV. This is the condition of the release.
  each 3.5    the track matches one >= 3.5 GeV
  2 GeV       the track matches one above 2 GeV, no event condition. The design.
Found dR < 0.05, fake = MinBias muon with no true muon of crossing 0 above 2 GeV within 0.05, as in reviews/check-timecut-pairs-2026-12-17/DEFINITIONS.md. Denominators are all odd events for every column. Paired errors."""
import sys,os,csv,importlib.util; from multiprocessing import Pool
H=os.path.dirname(os.path.abspath(__file__))
def mod(n,p): s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
c=mod('cz',H+'/../../2026-12-16-z-table/code/count.py'); import numpy as np,uproot; f,region,near=c.f,c.region,c.near; m,T=c.ST['new 0.95']; NM=['release','same start','each 3.5','2 GeV']; RG=c.RG; PB=[(3,4),(4,5),(5,10),(10,1e9)]
def one(job):
    lab,path,par=job; a=uproot.open(path.replace('probe-v14-prod-v1','probe-v15-prod-v1'))['probe/t'].arrays(sorted(set(m.BR+c.EX+['ms_time'])),cut=f'evt%2=={par}'); n=len(a); rp=lambda b:np.repeat(np.arange(n),c.ak.to_numpy(c.ak.num(a[b]))); C=lambda p:np.c_[f(a[p+'_eta']),f(a[p+'_phi']),f(a[p+'_pt'])]
    tk,te=C('trk'),rp('trk_pt'); l1,le=C('l1tkfix'),rp('l1tkfix_pt'); lead=np.zeros(n); np.maximum.at(lead,le,l1[:,2]); k=l1[:,2]>2; h=l1[:,2]>=3.5; L2=near(te,tk,le[k],l1[k],.025); L35=near(te,tk,le[h],l1[h],.025)
    g=np.searchsorted(m.gid,f(a.ms_id,np.int64)); dt=m.gs[g]<4; tm=f(a.ms_time); ok=(dt&((tm==0)|(tm<=-998)))|(np.abs(tm+np.where(dt,.014,.174))<=12.5); p=m.pairs(a,T); ns=c.nst(m.mask(p,m.passes(p,float(T['scale']),T['D'])&ok[p['m']])); U=(ns>=np.where(region(tk[:,0])==2,2,1))&(tk[:,2]>3); mu={}
    for x,s in(('same start',U&L2&(lead[te]>=3.5)),('each 3.5',U&L35),('2 GeV',U&L2)): mu[x]=(te[s],tk[s])
    if par: R=c.release(path.replace('probe-v14-prod-v1','release-fixed-l1-v1/prod')); L=np.array([(i,*z) for i,q in enumerate(zip(a.run,a.lumi,a.evt)) for z in R[tuple(int(x) for x in q)]]).reshape(-1,4); mu['release']=(L[:,0].astype(int),L[:,1:])
    else: mu['release']=(np.zeros(0,int),np.zeros((0,3)))
    tp,pe=C('tp'),rp('tp_pt')
    if lab!='MinBias': s=(tp[:,2]>3)&(np.abs(tp[:,0])<2.4)&(np.hypot(f(a.tp_vx),f(a.tp_vy))<1); return lab,par,n,np.c_[region(tp[s,0]),tp[s,2],*[near(pe[s],tp[s],*mu[x],.05) for x in NM]],int((lead>=3.5).sum())
    pu,ue=C('pumu'),rp('pumu_pt'); h=(pu[:,2]>2)&(f(a.pumu_bx)==0); g=tp[:,2]>2; TQ=np.r_[tp[g],pu[h]]; tq=np.r_[pe[g],ue[h]]; out=np.zeros((n,len(NM),3,4,2),int)   # event, method, region, pT bin of the muon, fake or real
    for i,x in enumerate(NM): pb=np.select([mu[x][1][:,2]<4,mu[x][1][:,2]<5,mu[x][1][:,2]<10],[0,1,2],3); np.add.at(out,(mu[x][0],i,region(mu[x][1][:,0]),pb,near(*mu[x],tq,TQ,.05).astype(int)),1)
    return lab,par,n,out,int((lead>=3.5).sum())
if __name__=='__main__':
    with Pool(int(sys.argv[1])) as P: Q=P.map(one,[(l,p,par) for l,p in c.mo.files() if l in('BsToMuMu','ZMM','MinBias') for par in(1,0)],chunksize=1)
    w=csv.writer(open(H+'/../out/count.csv','w')); hd='half sample region pT method total found_or_fakes diff_to_release err real'.split(); w.writerow(hd); print(*hd,sep=' | ')
    for par,pn in((1,'odd'),(0,'even')):
        for l in('BsToMuMu','ZMM','MinBias'):
            M=np.concatenate([q[3] for q in Q if q[0]==l and q[1]==par]); print(pn,l,'events',sum(q[2] for q in Q if q[0]==l and q[1]==par),'with L1 >= 3.5',sum(q[4] for q in Q if q[0]==l and q[1]==par))
            for g in range(-1,3):
                for b in range(-1,4):
                    lab='all' if b<0 else f'{PB[b][0]}-{PB[b][1]:g}'
                    for i,x in enumerate(NM):
                        if x=='release' and not par: continue
                        if l=='MinBias': Z=M if g<0 else M[:,:,g:g+1]; Z=Z if b<0 else Z[:,:,:,b:b+1]; Z=Z.sum((2,3)); y=Z[:,i,0]; d=y-Z[:,0,0]; r=[len(M),y.sum(),d.sum(),np.sqrt((d**2).sum()),Z[:,i,1].sum()]
                        else: h=((M[:,0]==g)|(g<0))&((b<0)|((M[:,1]>=PB[b][0])&(M[:,1]<PB[b][1]))); y=M[h][:,2+i]>0; o=M[h][:,2]>0; r=[h.sum(),y.sum(),int(y.sum())-int(o.sum()),np.sqrt((y!=o).sum()),'']
                        if not par: r[2]=r[3]=''
                        r=[pn,l,RG[g] if g>=0 else 'all',lab,x,*[int(v) if v!='' and q!=3 else v if v=='' else '%.1f'%v for q,v in enumerate(r)]]; w.writerow(r)
                        if g<0 or b<0: print(*r,sep=' | ')
    print('END ok')
