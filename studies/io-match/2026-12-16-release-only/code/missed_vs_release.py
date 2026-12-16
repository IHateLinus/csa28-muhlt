"""The muons our tracks + standalone (pT > 5) miss, class by class: does the release find them, and how? Odd BsToMuMu, fixed L1, new z table, station rule. NOT CHECKED.
Classes of 2026-12-16-standalone-redesign/code/step3.py. Release columns of out/muons.csv: rel_global, rel_nst (matched stations of the release object). l1_dr of muons.csv = nearest fixed L1 muon above 2 GeV, from the track if there is one, else from the true muon. usage: missed_vs_release.py"""
import sys,os,pandas as pd; RO=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,RO+'/../../2026-12-16-standalone-redesign/code')
from ana import *
B=load('odd','BsToMuMu'); mu=B['mu']; t=B['trk']; CL=['no global track','no segment in path','segments near, none own','own segment fails a cut','endcap, one station','track passes, no L1 match']
tr=t[(t[:,5]>0)&(t[:,3]>3)&(t[:,7]>0)]; F=hit(mu,tr,.05); x=cand(B,'sup_free1',5); x=x[hit(x,B['l1'],.2)]; A=hit(mu,x,.2)&~F; assert (F.sum(),A.sum())==(2981,21)
has,ns,anyp,same=mu[:,4]>0,mu[:,5],mu[:,8],mu[:,9]; c=np.select([~has,mu[:,6]>0,ns>=1,anyp==0,same==0],[0,5,4,1,2],3)
D=pd.DataFrame(dict(pt=mu[:,3],eta=mu[:,1],phi=mu[:,2],cl=c,miss=~F&~A)); D['reg']=reg(D.eta)
m=pd.read_csv(RO+'/../out/muons_reach.csv',keep_default_na=False); m=m[m['sample']=='BsToMuMu']; print(m.columns.tolist())
key=lambda d:[f'{a:.2f} {b:.3f} {e:.3f}' for a,b,e in zip(d.pt.round(3)*1,d.eta.round(4),d.phi.round(4))]
from scipy.spatial import cKDTree; d,i=cKDTree(m[['pt','eta','phi']].to_numpy(float)).query(D[['pt','eta','phi']].to_numpy(float)); print('join, largest distance',d.max(),'unique',len(set(i))==len(D)); assert d.max()<2e-3 and len(set(i))==len(D)
for k in ('release','rel_global','rel_nst','rel_pt','l1_dr','reach'): D[k]=m[k].to_numpy()[i]
assert D.release.sum()==2927; M=D[D.miss]; print('missed by ours',len(M),'found by the release',M.release.sum(),'| found by the release, all',D.release.sum())
for v,n in enumerate(CL):
    q=M[M.cl==v]; R=q[q.release==1]; print(f'\n{n}: missed {len(q)}, release finds {len(R)} (barrel, overlap, endcap {[int((R.reg==g).sum()) for g in range(3)]} of {[int((q.reg==g).sum()) for g in range(3)]})')
    print('  true pT 3-4 4-5 5-10 >10, missed',[int(((q.pt>=a)&(q.pt<b)).sum()) for a,b in((3,4),(4,5),(5,10),(10,1e9))],'release',[int(((R.pt>=a)&(R.pt<b)).sum()) for a,b in((3,4),(4,5),(5,10),(10,1e9))])
    print('  release objects by (global fit, matched stations)',R.groupby(['rel_global','rel_nst']).size().to_dict())
    print('  nearest fixed L1 dR, <0.025, 0.025-0.05, 0.05-0.2, beyond: missed',np.histogram(q.l1_dr.astype(float),[0,.025,.05,.2,99])[0].tolist(),'release found',np.histogram(R.l1_dr.astype(float),[0,.025,.05,.2,99])[0].tolist())
    print('  DT/CSC stations crossed in simulation: missed',q.groupby('reach').size().to_dict(),'release found',R.groupby('reach').size().to_dict())
print('END ok')
