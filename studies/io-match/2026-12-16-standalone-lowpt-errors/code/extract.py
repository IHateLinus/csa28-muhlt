"""Pairs of true muons, EVEN events only, 7 signal samples, one flat table. NOT CHECKED. usage: extract.py <out.npz> <processes> [parity, default 0 = even]. Odd (1) was made only after the setups were frozen, for test_pairs.py
Muon = prompt (made within 1 cm), pT > 2.5 GeV, |eta| < 2.4. Pairs = own segments (simulation label) in two different stations, cell in the old table or not, windows not applied but stored.
own_a, own_b = hits of the segment that belong to the muon / hits of the segment."""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../../2026-12-16-standalone-chi2/code')
from chi2_cut import *
EX=['tp_q','io_seg_nown','io_seg_nhit','ms_nhitphi']
COL='sample file muon pt eta q P e old_cell window hz_a hz_b nh_a nh_b nphi_a nphi_b own_a own_b ya yb yphi Da Db Dphi k sk chi2 i j st_a st_b eta_pair'.split()
PAR=int(sys.argv[3]) if len(sys.argv)>3 else 0
def own_frac(a):
    """io_ rows linked to ms_ rows as in light_sa.track_segments; fraction of own hits per ms_ row, -1 not linked"""
    n=len(a); ev=np.repeat(np.arange(n),m.num(a.io_seg_dx)); c=m.start(a.io_ch_id)[ev]+f(a.io_seg_ch,int); cid=f(a.io_ch_id,np.int64)[c]; x=f(a.io_ch_x)[c]+f(a.io_seg_dx)
    key=lambda e,i,x:e*1e7+np.searchsorted(m.GID,i)*1e3+x+500
    mid=f(a.ms_id,np.int64); k=key(np.repeat(np.arange(n),m.num(a.ms_id)),mid,f(a.ms_x)); o=np.argsort(k); q=key(ev,cid,x); j=np.clip(np.searchsorted(k[o],q),1,len(o)-1); j=np.where(np.abs(k[o][j]-q)<np.abs(k[o][j-1]-q),j,j-1); row=o[j]
    r=np.full(len(mid),-1.); h=(np.abs(k[row]-q)<.01)&(f(a.io_seg_tp,int)>=0); r[row[h]]=f(a.io_seg_nown)[h]/np.maximum(f(a.io_seg_nhit)[h],1); return r
def one(job):
    fi,lab,p=job; a=uproot.open(p)['probe/t'].arrays(sorted(set(BR)|set(EX)),cut=f'evt%2=={PAR}'); S=m.segments(a); _,tp,_,_=m.track_segments(a); own_=own_frac(a); nphi=f(a.ms_nhitphi)
    t=np.c_[np.repeat(np.arange(len(a)),m.num(a.tp_pt)),f(a.tp_eta),f(a.tp_phi),f(a.tp_pt)]; pr=(t[:,3]>2.5)&(np.abs(t[:,1])<2.4)&(np.hypot(f(a.tp_vx),f(a.tp_vy))<1); k=np.where(S['ok']&(tp>=0))[0]; k=k[pr[tp[k]]]
    i,j=m.same_event_pairs(S,k); s=tp[i]==tp[j]; i,j=i[s],j[s]
    if not len(i): return np.zeros((0,len(COL)))
    P,e,eta,y,w,D=m.pair_values(S,i,j); h=np.isfinite(T['A'][P,e,0,0])&T['use'][P]; win=h&(np.abs(w)<=T['W'][P,e]).all(1); K=np.full((len(i),3),np.nan); K[h]=np.stack(C0(y[h],D[h],T,P[h],e[h]),1); u=tp[i]; q=f(a.tp_q)[u]
    return np.c_[np.full(len(i),m.LAB.index(lab)),np.full(len(i),fi),u+1e6*fi,t[u,3],t[u,1],q,P,e,h,win,S['hz'][i],S['hz'][j],S['nhit'][i],S['nhit'][j],nphi[i],nphi[j],own_[i],own_[j],y,D,K,i,j,S['st'][i],S['st'][j],eta]
if __name__=='__main__':
    J=[(n,l,p) for n,(l,p) in enumerate(paths()) if l!='MinBias']
    with Pool(int(sys.argv[2])) as P: Z=np.concatenate(P.map(one,J,chunksize=1))
    np.savez_compressed(sys.argv[1],Z=Z,col=np.array(COL)); print('files',len(J),'pairs',len(Z),'muons',len(np.unique(Z[:,2])))
    z={c:Z[:,n] for n,c in enumerate(COL)}; h=(z['window']==1)&(z['pt']>3)&(z['pt']<10); o=np.lexsort((z['chi2'][h],z['muon'][h])); x=np.where(h)[0][o]; x=x[np.unique(z['muon'][x],return_index=True)[1]]; r=reg(z['eta'][x])
    print('check with derive.csv (even only) (975, 486, 1528 muons, 93.64, 93.42, 99.35%):',[(int((r==g).sum()),round(100*(z['chi2'][x][r==g]<10).mean(),2)) for g in range(3)]); print('END ok')
