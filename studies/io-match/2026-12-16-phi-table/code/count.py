"""Old and new phi table, with and without a time window on the segments. NOT CHECKED. usage: count.py <processes>
z table = 2026-12-16-z-table, phi table = this study, both scale 0.95. Window: segment time - offset within 12.5 ns (half a crossing, offsets CSC -0.174, DT -0.014 of the time study), segments without a valid time kept. Ntuple v15.
final = rule decided by A. Yagil on 16 Dec: matched to L1 -> 1 station barrel and overlap, 2 endcap. Not matched -> 2 stations.
Rows: trigger = final rule and L1 match. all = final rule with and without L1. all, 1 station = 1, 1, 2 without asking L1. all, 2 stations. Definitions as before (reviews/check-station-rule-2026-12-16/DEFINITIONS.md)."""
import sys,os,csv,importlib.util; from multiprocessing import Pool
H=os.path.dirname(os.path.abspath(__file__))
def mod(n,p): s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
c=mod('cz',H+'/../../2026-12-16-z-table/code/count.py'); m3=mod('m3',H+'/match.py'); import numpy as np,uproot; f,wrap,region,nst=c.f,c.wrap,c.region,c.nst
ST={'z table':c.ST['new 0.95'],'phi table':(m3,c.ld(H+'/../out/tables-scale0.95.npz'))}; NM=[(s,w,r) for s in ST for w in('no window','12.5 ns') for r in('trigger','all','all, 1 station','all, 2 stations')]; RG=c.RG
def one(job):
    lab,path,par=job; a=uproot.open(path.replace('probe-v14-prod-v1','probe-v15-prod-v1'))['probe/t'].arrays(sorted(set(m3.BR+c.EX+['ms_time'])),cut=f'evt%2=={par}'); n=len(a); rp=lambda b:np.repeat(np.arange(n),c.ak.to_numpy(c.ak.num(a[b]))); C=lambda p:np.c_[f(a[p+'_eta']),f(a[p+'_phi']),f(a[p+'_pt'])]
    tk,te=C('trk'),rp('trk_pt'); l1,le=C('l1tkfix'),rp('l1tkfix_pt'); k=l1[:,2]>2; lk=c.near(te,tk,le[k],l1[k],.025); one_=np.where(region(tk[:,0])==2,2,1); mu={}
    g=np.searchsorted(m3.gid,f(a.ms_id,np.int64)); dt=m3.gs[g]<4; tm=f(a.ms_time); bad=dt&((tm==0)|(tm<=-998)); ok=bad|(np.abs(tm+np.where(dt,.014,.174))<=12.5)
    for s,(m,T) in ST.items():
        p=m.pairs(a,T); q=m.passes(p,float(T['scale']),T['D'])
        for w in('no window','12.5 ns'):
            ns=nst(m.mask(p,q&ok[p['m']] if w!='no window' else q)); hi=tk[:,2]>3; U=(ns>=one_)&hi; V=(ns>=2)&hi
            for r,h in(('trigger',U&lk),('all',(U&lk)|V),('all, 1 station',U),('all, 2 stations',V)): mu[s,w,r]=(te[h],tk[h])
    tp,pe=C('tp'),rp('tp_pt')
    if lab!='MinBias': s=(tp[:,2]>3)&(np.abs(tp[:,0])<2.4)&(np.hypot(f(a.tp_vx),f(a.tp_vy))<1); return lab,par,n,np.c_[region(tp[s,0]),tp[s,2],*[c.near(pe[s],tp[s],*mu[x],.05) for x in NM]]
    pu,ue=C('pumu'),rp('pumu_pt'); h=(pu[:,2]>2)&(f(a.pumu_bx)==0); g=tp[:,2]>2; TQ=np.r_[tp[g],pu[h]]; tq=np.r_[pe[g],ue[h]]; out=np.zeros((n,len(NM),3,2),int)
    for i,x in enumerate(NM): np.add.at(out,(mu[x][0],i,region(mu[x][1][:,0]),c.near(*mu[x],tq,TQ,.05).astype(int)),1)
    return lab,par,n,out
if __name__=='__main__':
    with Pool(int(sys.argv[1])) as P: Q=P.map(one,[(l,p,par) for l,p in c.mo.files() if l in('BsToMuMu','ZMM','MinBias') for par in(1,0)],chunksize=1)
    w=csv.writer(open(H+'/../out/count.csv','w')); hd='half sample region table window muons_of muons found gained lost fakes fake_diff err real'.split(); w.writerow(hd); print(*hd,'(gained, lost, fake_diff against z table, no window)',sep=' | ')
    for par,pn in((1,'odd'),(0,'even')):
        B=np.concatenate([q[3] for q in Q if q[0]=='MinBias' and q[1]==par])
        for l in('BsToMuMu','ZMM'):
            M=np.concatenate([q[3] for q in Q if q[0]==l and q[1]==par])
            for g in range(-1,3):
                h=(M[:,0]==g)|(g<0); b=B.sum(2) if g<0 else B[:,:,g]
                for i,x in enumerate(NM):
                    j=NM.index(('z table','no window',x[2])); F=M[h][:,2+i]>0; O=M[h][:,2+j]>0; d=b[:,i,0]-b[:,j,0]; r=[pn,l,RG[g] if g>=0 else 'all',*x,len(F),F.sum(),(F&~O).sum(),(O&~F).sum(),b[:,i,0].sum(),d.sum(),'%.1f'%np.sqrt((d**2).sum()-d.sum()**2/len(d)),b[:,i,1].sum()]; w.writerow(r)
                    if g<0 or l=='BsToMuMu': print(*r,sep=' | ')
    print('END ok')
