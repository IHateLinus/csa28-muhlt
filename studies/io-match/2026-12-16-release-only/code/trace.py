"""Release against ours, both on the fixed L1, same odd events. Per true muon: who finds it, and where ours loses it (16 Dec 2026). NOT CHECKED.
Selections, matching and 'found' rule are those of 2026-12-15-final-table/code/final.py. usage: trace.py <outdir> [nproc] [even]
even = even events, ours only (the release with the fixed L1 was run on odd events, its columns are 0).
muons.csv: one row per prompt muon (BsToMuMu, ZMM). objects.csv: one row per MinBias object of either chain.
Station counts of the best track within 0.05 of the true muon: reach = own segment (simulation label) anywhere in the matching window, pos = pass position pulls, all = pass position and direction."""
import sys,os,csv; sys.path.insert(0,'/home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-15-two-paths-consistent/code')
from match import *; from multiprocessing import Pool
EVEN=len(sys.argv)>3 and sys.argv[3]=='even'; T=load_tables(); SC,DC=float(T['scale']),T['D']; SN=['MB1','MB2','MB3','MB4','ME1','ME2','ME3','ME4']
EX='run lumi tp_pt tp_eta tp_phi tp_vx tp_vy tp_trk trk_tp l1tkfix_pt l1tkfix_eta l1tkfix_phi pumu_pt pumu_eta pumu_phi pumu_bx l2_pt l2_eta l2_phi'.split()
IO='io_ch_trk io_ch_id io_seg_ch io_seg_dxdz io_seg_dydz io_seg_tp'.split()
wr=wrap; dr=lambda e,p,E,P:np.hypot(E-e,wr(P-p)); REG=lambda e:RG[int(region(np.array([e]))[0])]
def release(path):
    import ROOT; ROOT.gROOT.SetBatch(True); ROOT.gSystem.Load('libFWCoreFWLite'); ROOT.FWLiteEnabler.enable()
    from DataFormats.FWLite import Events,Handle
    h=Handle('vector<reco::io_v1::Muon>'); R_={}
    for e in Events(path):
        i=e.eventAuxiliary().id(); e.getByLabel(('hltPhase2L3Muons','','MURELFIX'),h)
        R_[int(i.run()),int(i.luminosityBlock()),int(i.event())]=[(m.pt(),m.eta(),m.phi(),int(m.isGlobalMuon()),int(m.isTrackerMuon()),m.numberOfMatchedStations()) for m in h.product()]
    return R_
def one(job):
    lab,path=job; a=uproot.open(path)['probe/t'].arrays(BR+EX+IO,cut='evt%2==0' if EVEN else 'evt%2==1'); p=pairs(a,T); pp=passes(p,SC); pa=passes(p,SC,DC)
    M0,M1=mask(p,pp),mask(p,pa); rel=None if EVEN else release(path.replace('probe-v14-prod-v1','release-fixed-l1-v1/prod')); rows=[]; obj=[]
    # own segments of each track, by chamber and direction, as derive.py does
    ev=np.repeat(np.arange(len(a)),ak.to_numpy(ak.num(a.io_seg_dxdz))); c=off(a.io_ch_trk)[ev]+f(a.io_seg_ch,int); to=off(a.trk_pt); t=to[ev]+f(a.io_ch_trk,int)[c]; ttp=f(a.trk_tp,int); k=(ttp[t]>=0)&(f(a.io_seg_tp,int)==ttp[t])
    own=set(zip(t[k],f(a.io_ch_id,np.int64)[c][k],f(a.io_seg_dxdz,np.float32)[k],f(a.io_seg_dydz,np.float32)[k])); mx,my=f(a.ms_dxdz,np.float32),f(a.ms_dydz,np.float32)
    isown=np.array([(x,i,mx[m],my[m]) in own for x,i,m in zip(p['t'],p['id'],p['m'])],bool) if len(p['t']) else np.zeros(0,bool)
    C_=SC*C[p['cb'],p['cr'],p['s']]; D_=DC[p['cb'],p['cr'],p['s']]; MO=mask(p,isown); byt={}
    for i in np.where(isown)[0]: byt.setdefault(p['t'][i],[]).append(i)
    A={b:ak.to_list(a[b]) for b in EX+['evt','trk_pt','trk_eta','trk_phi']}; o=0
    for i in range(len(a)):
        x={b:np.asarray(A[b][i],float) for b in A}; nt=len(x['trk_pt']); s=slice(o,o+nt); oo=o; o+=nt; key=(int(x['run']),int(x['lumi']),int(x['evt']))
        r=np.array([z for z in ([] if EVEN else rel[key]) if z[0]>3]).reshape(-1,6); g=x['l1tkfix_pt']>2; le,lp=x['l1tkfix_eta'][g],x['l1tkfix_phi'][g]
        n0,n1,no=nst(M0[s]),nst(M1[s]),nst(MO[s]); te,tp_,tpt=x['trk_eta'],x['trk_phi'],x['trk_pt']
        l1=np.array([dr(e,q,le,lp).min() if len(le) else 9 for e,q in zip(te,tp_)]) if nt else np.zeros(0)
        if lab=='MinBias':
            t1=x['tp_pt']>2; t2=(x['pumu_pt']>2)&(x['pumu_bx']==0); TE=np.r_[x['tp_eta'][t1],x['pumu_eta'][t2]]; TP=np.r_[x['tp_phi'][t1],x['pumu_phi'][t2]]
            real=lambda e,q:int(len(TE)>0 and dr(e,q,TE,TP).min()<.05)
            for z in r: obj.append([*key,'release',REG(z[1]),round(z[0],3),round(z[1],4),round(z[2],4),real(z[1],z[2]),int(z[3]),int(z[5]),'',''])
            for j in np.where((tpt>3)&(n1>=1)&(l1<.025))[0]: obj.append([*key,'ours',REG(te[j]),round(tpt[j],3),round(te[j],4),round(tp_[j],4),real(te[j],tp_[j]),'',int(n1[j]),int(n0[j]),int(M1[oo+j])])
            continue
        for j in np.where((x['tp_pt']>3)&(np.abs(x['tp_eta'])<2.4)&(np.hypot(x['tp_vx'],x['tp_vy'])<1))[0]:
            e,q=x['tp_eta'][j],x['tp_phi'][j]; rd=dr(e,q,r[:,1],r[:,2]) if len(r) else np.array([9.]); rf=int(rd.min()<.05); z=r[rd.argmin()] if rf else [0]*6
            d=dr(e,q,te,tp_); nr=np.where((d<.05)&(tpt>3))[0]; anyt=int(x['tp_trk'][j]); all_=int(any((n1[nr]>=2))); ours=int(any((n1[nr]>=2)&(l1[nr]<.025)))
            b=-1; tags=['']*4
            if len(nr):
                b=nr[np.lexsort((d[nr],-(np.asarray(x['trk_tp'])[nr]==j).astype(int),-n1[nr]))[0]]
                fail=[]
                for q_ in byt.get(oo+b,[]):
                    if pa[q_]: continue
                    if (M1[oo+b]>>p['s'][q_])&1: continue
                    w=[n for n,v in (('x',p['px'][q_]>=C_[q_,0]),('y',p['py'][q_]>=C_[q_,1]),('dx',p['ax'][q_]>=D_[q_,0]),('dy',p['ay'][q_]>=D_[q_,1])) if v]; fail.append(SN[p['s'][q_]]+':'+'+'.join(w))
                tags=['|'.join(SN[v] for v in range(8) if (m>>v)&1) for m in (MO[oo+b],M0[oo+b],M1[oo+b])]+['|'.join(sorted(set(fail)))]
            n_=n1[b] if b>=0 else 0
            lk=l1[b] if b>=0 else (dr(e,q,le,lp).min() if len(le) else 9)
            if ours: why='found'
            elif not len(nr): why='no track above 3 GeV'+(' (track exists below 3 or away)' if anyt>=0 else ' (no track)')
            elif all_: why='L1 link'
            elif n0[b]>=2: why='direction cut'
            elif no[b]>=2: why='position cut'
            elif no[b]==1: why='one station with own segment'
            else: why='no own segment in window'
            rows.append([lab,*key,round(x['tp_pt'][j],3),round(e,4),round(q,4),REG(e),PN[np.searchsorted(PB,x['tp_pt'][j],'right')-1],rf,ours,all_,why,int(z[3]),int(z[5]),round(float(z[0]),3),len(nr),round(tpt[b],3) if b>=0 else '',int(n_),round(float(lk),4),round(float(x['tp_trk'][j]),0),*tags])
    return rows,obj,(lab,len(a))
PB=[3,4,5,10,1e9]; PN=['3-4','4-5','5-10','>10']
if __name__=='__main__':
    O=sys.argv[1]; os.makedirs(O,exist_ok=True); J=[(l,p) for l,p in files() if l in('BsToMuMu','ZMM','MinBias')]
    with Pool(int(sys.argv[2]) if len(sys.argv)>2 else 8) as P_: res=P_.map(one,J,chunksize=1)
    w=csv.writer(open(O+'/muons.csv','w')); w.writerow('sample run lumi evt pt eta phi region ptbin release ours ours_noL1 why rel_global rel_nst rel_pt ntrk trk_pt ours_nst l1_dr tp_trk own_st pos_st all_st own_failed'.split()); w.writerows(r for x in res for r in x[0])
    w=csv.writer(open(O+'/objects.csv','w')); w.writerow('run lumi evt chain region pt eta phi real rel_global nst nst_pos mask'.split()); w.writerows(r for x in res for r in x[1])
    n={}
    for x in res: n[x[2][0]]=n.get(x[2][0],0)+x[2][1]
    print('even events' if EVEN else 'odd events',n); print('END ok')
