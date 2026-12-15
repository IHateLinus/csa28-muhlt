"""probe-v14 pilot checks (15 Dec 2026). usage: check_v14.py <v14 production-setting file> <v13 file>
1. v14 rows with |dx| < 50 cm equal the v13 segment rows. 2. every io_seg row is found in ms_* at the same chamber, x, y, dxdz.
3. what truth exists for the general tracks and for pileup muons. 4. direction residual of true muons."""
import sys, uproot, numpy as np, awkward as ak
a=uproot.open(sys.argv[1])['probe/t']; b=uproot.open(sys.argv[2])['probe/t']
A=a.arrays(); B=b.arrays(); n=len(A); print(sys.argv[1],'events',n,'v13',len(B))
ib={(int(r),int(l),int(e)):i for i,(r,l,e) in enumerate(zip(B.run,B.lumi,B.evt))}
def rows(E,i,cut):
    c=np.asarray(E.io_seg_ch[i]); t=np.asarray(E.io_ch_trk[i]); d=np.asarray(E.io_ch_det[i]); s=np.asarray(E.io_ch_st[i]); dx=np.asarray(E.io_seg_dx[i]); dy=np.asarray(E.io_seg_dy[i]); p=np.asarray(E.io_seg_pullx[i])
    k=np.abs(dx)<cut
    return sorted(zip(t[c][k],d[c][k],s[c][k],np.round(dx[k],3),np.round(dy[k],3),np.round(p[k],3)))
bad=tot=0; nf=seen=0
for i in range(n):
    j=ib[(int(A.run[i]),int(A.lumi[i]),int(A.evt[i]))]; x=rows(A,i,49.99); y=rows(B,j,49.99); tot+=len(y); bad+=(x!=y)
    c=np.asarray(A.io_seg_ch[i]); ids=np.asarray(A.io_ch_id[i]); det=np.asarray(A.io_ch_det[i]); sx=np.asarray(A.io_ch_x[i])[c]+np.asarray(A.io_seg_dx[i]); sd=np.asarray(A.io_seg_dxdz[i])
    mi=np.asarray(A.ms_id[i]); mx=np.asarray(A.ms_x[i]); md=np.asarray(A.ms_dxdz[i]); hp=np.asarray(A.io_seg_hasphi[i])
    for q in np.where((det[c]<3)&(hp==1))[0]:
        seen+=1; nf+=not np.any((mi==ids[c[q]])&(np.abs(mx-sx[q])<2e-3)&(np.abs(md-sd[q])<1e-3))
print('1. events with differing segment rows (<50 cm):',bad,'of',n,'rows',tot)
print('2. io segments (DT phi, CSC) not found in ms_*:',nf,'of',seen)
f=lambda k:ak.to_numpy(ak.flatten(A[k]))
pt=f('trk_pt'); pdg=f('trk_any_pdg'); ev=f('trk_any_evt'); bx=f('trk_any_bx'); r=f('trk_any_r'); md=f('trk_any_mudec_r')
g=pt>3
print('3. tracks pT>3 per event %.1f; with a tracking particle %.3f; from pileup %.3f; bx!=0 %d'%(g.sum()/n,(pdg[g]!=0).mean(),((ev[g]>0)|((bx[g]!=0)&(pdg[g]!=0))).mean(),((bx[g]!=0)&(pdg[g]!=0)).sum()))
print('   |pdg| of tracks pT>3:',dict(zip(*[x.tolist() for x in np.unique(np.abs(pdg[g]),return_counts=True)])))
print('   with a stored decay to a muon:',int((md[g]>=0).sum()),' radii',np.percentile(md[g&(md>=0)],[10,50,90]).round(1) if (md[g]>=0).any() else '')
pp=f('pumu_pt'); pe=np.abs(f('pumu_eta')); pr=f('pumu_r'); pb=f('pumu_bx'); s=(pp>3)&(pe<2.4)
print('   pileup muons pT>3 |eta|<2.4: all bx',int(s.sum()),'bx0',int((s&(pb==0)).sum()),'of these r<1cm',int((s&(pb==0)&(pr<1)).sum()),'per event bx0 %.3f'%((s&(pb==0)).sum()/n),' bx values',np.unique(pb).tolist()[:20], 'max interaction', int(f('pumu_evt').max()) if len(pp) else None)
D=[];P=[];O=[]
for i in range(n):
    c=np.asarray(A.io_seg_ch[i]); t=np.asarray(A.io_ch_trk[i])[c]; T=np.asarray(A.trk_tp[i])[t]; own=(np.asarray(A.io_seg_tp[i])==T)&(T>=0); d=np.asarray(A.io_ch_det[i])[c]; k=(d<3)&(np.asarray(A.io_seg_hasphi[i])==1)&(np.abs(np.asarray(A.io_seg_pullx[i]))<5)
    res=np.asarray(A.io_seg_dxdz[i])-np.asarray(A.io_ch_dxdz[i])[c]; er=np.hypot(np.asarray(A.io_seg_dxdzerr[i]),np.asarray(A.io_ch_dxdzerr[i])[c]); pl=np.asarray(A.trk_pt[i])[t]>3
    D+=list((res/er)[k&own&pl]); O+=list((res/er)[k&~own&pl&(T<0)])
D=np.abs(D);O=np.abs(O); qs=[50,90,99]
print('4. |direction pull| own segments n',len(D),'quantiles',np.percentile(D,qs).round(2) if len(D) else '','; segments on non-signal tracks n',len(O),np.percentile(O,qs).round(2) if len(O) else '')
