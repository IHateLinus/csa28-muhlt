"""Shared loading for the low pT error study. NOT CHECKED."""
import sys,os,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../../2026-12-15-light-standalone-build/code')
import light_sa as m
O=H+'/../out/'; CE='/ceph/users/yagil/muhlt/standalone-lowpt-errors-v1/'
T=dict(np.load(H+'/../../2026-12-15-light-standalone-build/out/constants.npz')); ST=m.ST; PAIRS=m.PAIRS; RG=['barrel','overlap','endcap']; PB=[3,4,5,10,200]; PN=['3-4','4-5','5-10','10-200']
reg=lambda e: np.select([np.abs(e)<.83,np.abs(e)<1.24],[0,1],2); pn=lambda p:'%s-%s'%(ST[PAIRS[p][0]],ST[PAIRS[p][1]])
def load(f='pairs_even.npz'):
    d=np.load(CE+f); Z=d['Z']; z={c:Z[:,n] for n,c in enumerate(d['col'])}
    for c in('P','e','st_a','st_b','nphi_a','nphi_b'): z[c]=z[c].astype(int)
    z['y']=np.c_[z['ya'],z['yb'],z['yphi']]; z['D']=np.c_[z['Da'],z['Db'],z['Dphi']]; z['r']=reg(z['eta']); z['b']=np.searchsorted(PB,z['pt'],'right')-1; z['own']=np.minimum(z['own_a'],z['own_b']); return z
def F(A,k): a=np.abs(k); return A[:,:,0]*k[:,None]+A[:,:,1]*(k*a)[:,None]+A[:,:,2]*(k**3)[:,None]
def resid(z,A=None):
    """(y - mean at the true k) times the charge"""
    A=T['A'] if A is None else A; return (z['y']-F(A[z['P'],z['e']],z['q']/z['pt']))*z['q'][:,None]
w68=lambda v:(np.percentile(v,84)-np.percentile(v,16))/2
def permuon(z,h,c):
    """smallest chi2 of the pairs h of each muon: muon rows (index of one pair), value"""
    i=np.where(h)[0]; o=np.lexsort((c[i],z['muon'][i])); i=i[o]; return i[np.unique(z['muon'][i],return_index=True)[1]]
