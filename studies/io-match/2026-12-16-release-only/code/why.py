"""Second step for the muons only the release finds, BsToMuMu and ZMM (16 Dec 2026). NOT CHECKED. usage: why.py
reach: DT/CSC stations with simulated hits of the muon (tp_nst_dt + tp_nst_csc). For lost own segments: largest value over cut with our formula, and the same segment with the release propagation (io_seg_pull*, checked cuts f = 0.99, scale 1)."""
import sys,os; sys.path.insert(0,'/home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-15-two-paths-consistent/code')
from match import *; import pandas as pd; from multiprocessing import Pool
O=os.path.dirname(os.path.abspath(__file__))+'/../out/'; T=load_tables(); SC,DC=float(T['scale']),T['D']; SN=['MB1','MB2','MB3','MB4','ME1','ME2','ME3','ME4']
M=pd.read_csv(O+'muons.csv',keep_default_na=False)
X='run lumi tp_pt tp_eta tp_phi tp_nst_dt tp_nst_csc tp_nst_rpc tp_nst_gem trk_tp io_ch_trk io_ch_id io_seg_ch io_seg_dxdz io_seg_dydz io_seg_tp io_seg_dx io_seg_pullx io_seg_pully io_seg_haszed'.split()
def one(job):
    lab,path=job; a=uproot.open(path)['probe/t'].arrays(BR+X,cut='evt%2==1'); p=pairs(a,T); to=off(a.trk_pt); ix={(int(r),int(l),int(e)):i for i,(r,l,e) in enumerate(zip(a.run,a.lumi,a.evt))}
    ev=np.repeat(np.arange(len(a)),ak.to_numpy(ak.num(a.io_seg_dxdz))); c=off(a.io_ch_trk)[ev]+f(a.io_seg_ch,int); t=to[ev]+f(a.io_ch_trk,int)[c]; ttp=f(a.trk_tp,int); kk=(ttp[t]>=0)&(f(a.io_seg_tp,int)==ttp[t]); idd=f(a.io_ch_id,np.int64)[c]
    rel={(t[i],idd[i],np.float32(sx),np.float32(sy)):(px,py) for i,sx,sy,px,py in zip(np.where(kk)[0],f(a.io_seg_dxdz,np.float32)[kk],f(a.io_seg_dydz,np.float32)[kk],f(a.io_seg_pullx)[kk],f(a.io_seg_pully)[kk])}
    mx,my=f(a.ms_dxdz,np.float32),f(a.ms_dydz,np.float32); C1=C[p['cb'],p['cr'],p['s']]; D1=DC[p['cb'],p['cr'],p['s']]; pa=passes(p,SC,DC); m1=mask(p,pa); rows=[]; seg=[]
    m=M[M['sample']==lab]
    for r in m.itertuples():
        i=ix.get((r.run,r.lumi,r.evt)); 
        if i is None: continue
        j=int(np.argmin(np.hypot(np.asarray(a.tp_eta[i])-r.eta,wrap(np.asarray(a.tp_phi[i])-r.phi)))); g=lambda b:int(a[b][i][j]); rows.append([r.Index,g('tp_nst_dt'),g('tp_nst_csc'),g('tp_nst_rpc'),g('tp_nst_gem')])
        if r.release==1 and r.ours==0 and r.ntrk>0:
            w=np.where((ttp[to[i]:to[i]+len(a.trk_pt[i])]==j)&(np.asarray(a.trk_pt[i])>3))[0]
            for b in w:
                b=to[i]+b
                for q in np.where(p['t']==b)[0]:
                    s=p['s'][q]; k=(p['t'][q],p['id'][q],mx[p['m'][q]],my[p['m'][q]])
                    if k not in rel or pa[q] or (m1[b]>>s)&1: continue
                    px,py=rel[k]; ry=abs(py)<C1[q,1] if p['my'][q] else True
                    seg.append([r.Index,SN[s],*[round(v,2) for v in (p['px'][q]/(SC*C1[q,0]),p['py'][q]/(SC*C1[q,1]) if C1[q,1]<1e8 else 0,p['ax'][q]/D1[q,0],p['ay'][q]/D1[q,1])],int(abs(px)<C1[q,0] and ry)])
    return rows,seg
if __name__=='__main__':
    J=[(l,p) for l,p in files() if l in('BsToMuMu','ZMM')]
    with Pool(8) as P_: res=P_.map(one,J,chunksize=1)
    n=pd.DataFrame([r for x in res for r in x[0]],columns='i dt csc rpc gem'.split()).set_index('i'); assert len(n)==len(M) and n.index.is_unique; M=M.join(n); M['reach']=M.dt+M.csc; M.to_csv(O+'muons_reach.csv',index_label='i')
    s=pd.DataFrame([r for x in res for r in x[1]],columns='i st x y dx dy release_passes'.split()).join(M[['sample','region','ptbin','why']],on='i'); s.to_csv(O+'lost_segments.csv',index=False)
    pd.set_option('display.width',220,'display.max_rows',300)
    b=M[(M['sample']=='BsToMuMu')&(M.release==1)&(M.ours==0)]
    print('simulated DT+CSC stations against cause'); print(pd.crosstab(b.why,b.reach,margins=True)); print(pd.crosstab([b.region,b.ptbin],b.reach.clip(upper=3)))
    z=b[b.why.str.contains('station|no own')]; print('|eta| of these'); print(pd.cut(z.eta.abs(),[0,.1,.2,.3,.4,.6,.8,.9,1,1.1,1.24,2.4]).value_counts(sort=False)); print(pd.crosstab(z.rpc,z.reach))
    q=s[s['sample']=='BsToMuMu']; print('lost own segments, would pass position cuts with the release propagation'); print(pd.crosstab([q.why,q.region],q.release_passes)); per=q.groupby(['i','why']).release_passes.sum().reset_index(); per['tot']=per.i.map(M.ours_nst)+q[q.release_passes==1].groupby('i').st.nunique().reindex(per.i).fillna(0).values
    print('muons that reach 2 stations (all cuts as ours, position from release propagation)'); print(pd.crosstab(per.why,per.tot>=2)); w=q[['x','y']].max(axis=1); print('worst position value over cut, quantiles',w[q.why=='position cut'].quantile([.1,.25,.5,.75,.9]).to_dict()); d=q[['dx','dy']].max(axis=1); print('direction over cut',d[q.why=='direction cut'].quantile([.1,.25,.5,.75,.9]).to_dict())
    # diagnostic, same events: what one station would give
    ob=pd.read_csv(O+'objects.csv',keep_default_na=False); print('\nDIAGNOSTIC, odd events. Ours with fixed L1, two stations against one station. fakes in 2750 MinBias events')
    M['one']=((M.ours==1)|((M.ours_nst>=1)&(M.l1_dr<.025)&(M.ntrk>0))).astype(int); R=ob[(ob.chain=='release')&(ob.real==0)].groupby('region').size(); o2=ob[(ob.chain=='ours')&(ob.real==0)]
    for g in RG:
        v=M[(M['sample']=='BsToMuMu')&(M.region==g)]; y=o2[o2.region==g]; print(g,'n',len(v),'| release',v.release.sum(),R[g],'| two stations',v.ours.sum(),(y.nst>=2).sum(),'| one station',v.one.sum(),len(y),'| still release only',((v.release==1)&(v.one==0)).sum(),'ours only',((v.release==0)&(v.one==1)).sum())
    v=M[M['sample']=='ZMM']; print('ZMM',len(v),v.release.sum(),v.ours.sum(),v.one.sum())
    print('END ok')
