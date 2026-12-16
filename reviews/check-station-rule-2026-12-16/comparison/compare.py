import sys; sys.path.insert(0,'/home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-15-two-paths-consistent/code')
from match import *; import pandas as pd
S='/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-16-release-only/out/'; C_='/ceph/users/yagil/muhlt/blind-2026-12-16-stations/check/out/'
L=pd.read_csv(C_+'2x_true_muon_list.csv')
for d,h in(('','odd'),('even/','even')):
    m=pd.read_csv(S+d+'muons.csv',keep_default_na=False); e1=(m.ntrk>0)&(m.ours_nst>=1)&(m.l1_dr<.025); tp=pd.to_numeric(m.trk_pt,errors='coerce'); bo=m.region!='endcap'
    m['Q']=m.ours; m['P']=((m.ours==1)|(e1&bo)).astype(int); m['R']=((m.ours==1)|e1).astype(int); m['S']=((m.ours==1)|(e1&bo&(tp<5))).astype(int); m['T']=((m.ours==1)|(e1&(tp<5))).astype(int); m['M1']=m.release
    l=L[L.half==h].reset_index(drop=True); m=m.reset_index(drop=True)
    key=lambda x,ev:list(zip(x['sample'],x.run,x.lumi,x[ev],x.pt.round(2),x.eta.round(3)))
    a=m.assign(k=[f'{s}|{r}|{u}|{e}|{i}' for (s,r,u,e),g in m.groupby(['sample','run','lumi','evt'],sort=False) for i in range(len(g))]); b=l.assign(k=[f'{s}|{r}|{u}|{e}|{i}' for (s,r,u,e),g in l.groupby(['sample','run','lumi','event'],sort=False) for i in range(len(g))])
    j=a.merge(b,on='k',suffixes=('','_c')); print(h,len(a),len(b),'joined',len(j),'max pt diff',(j.pt-j.pt_c).abs().max())
    for x in ['M1','P','Q','R','S','T'] if h=='odd' else list('PQRST'): 
        q=j[j[x]!=j[x+'_c']]; print(x,'different',len(q)); 
        if len(q): print(q[['sample','evt','pt','eta','region','ntrk','trk_pt','ours_nst','l1_dr','why',x,x+'_c']].to_string())
# y table: formula against the stored release crossing, even and odd, MB1 and MB2, and what a weighted fit would give
T=load_tables(); Z=[]
for l,p in files():
    if l not in('BsToMuMu','ZMM'): continue
    a=uproot.open(p)['probe/t'].arrays('evt trk_pt trk_eta trk_dz trk_tp io_ch_trk io_ch_id io_ch_x io_ch_y io_ch_yerr'.split()); ev=np.repeat(np.arange(len(a)),ak.to_numpy(ak.num(a.io_ch_id))); t=off(a.trk_pt)[ev]+f(a.io_ch_trk,int); i=f(a.io_ch_id,np.int64); g=np.minimum(np.searchsorted(gid,i),len(gid)-1); k=(gid[g]==i)&(f(a.trk_pt)[t]>3)&(f(a.trk_tp,int)[t]>=0); g,t=g[k],t[k]
    v=np.einsum('nji,nj->ni',R[g],np.c_[f(a.io_ch_x)[k],f(a.io_ch_y)[k],np.zeros(len(g))])+P[g]; eta=f(a.trk_eta)[t]; r=np.hypot(v[:,0],v[:,1]); Z.append(np.c_[gt[g],np.abs(eta),f(a.trk_pt)[t],(v[:,2]-f(a.trk_dz)[t])/r/np.sinh(eta)-1,r*np.abs(np.sinh(eta)),f(a.io_ch_yerr)[k]])
Z=np.concatenate(Z); b=np.minimum((Z[:,1]/.05).astype(int),NE-1); s=Z[:,0].astype(int); u=1/Z[:,2]; B_=T['Bt'][s,b]; S_=T['S'][s,b]; miss=(B_[:,0]+B_[:,1]*u**2+B_[:,2]*u**3-Z[:,3])*Z[:,4]; err=np.sqrt(S_[:,2]+S_[:,3]*u*u); ok=T['ok'][s,b]&(Z[:,1]>.1)
print('station pT n | y miss of our table, median, 16-84 half width | our y error, release y error (cm)')
for q in range(4):
    for lo,hi in((3,4),(4,5),(5,10),(10,20),(20,1e9)):
        h=ok&(s==q)&(Z[:,2]>=lo)&(Z[:,2]<hi)
        if h.sum()<30: print("MB%d %g-%g %d tracks, too few"%(q+1,lo,hi,h.sum())); continue
        x=np.percentile(miss[h],[16,50,84]); print('MB%d %g-%g %d | %.1f %.1f | %.1f %.2f'%(q+1,lo,hi,h.sum(),x[1],(x[2]-x[0])/2,np.median(err[h]),np.median(Z[h,5])))
