"""The prompt path with the wider search region and the chi2 cut. usage: total.py <even|odd>
Track first, else the SA is kept (A. Yagil, 17 Dec, "1. yes."). An SA whose best track fails chi2 is dropped. Same counting rules as count.py. Cut chi2/ndof < 1.72 = 98% of good in-out muons, even events. Errors, paired, against the first row of the same block."""
import cone as N,sys,csv; from derive import *
CUT=1.72; w=csv.writer(open(H+f'/../out/total_{N.half}.csv','w')); hd='half setup Bs_muons Bs_found diff err ZMM_muons ZMM_found diff err MB_fake diff err MB_real MB_fake_above5 Bs_added_with_track ZMM_added_with_track'.split(); w.writerow(hd); print(*hd,sep=' | ')
def run(l,io_cut,f,sa_cut,sa=True):
    c=N.C[l]; io=c['io']; io=io[io[:,6]<CUT] if io_cut else io; T=io[:,:4]; S=np.zeros((0,4)); X=np.zeros((0,4))
    if sa:
        ok,b=N.pick(c,'box',f); s,p=c['sa'],c['pair']; i=np.where(ok&(b>=0))[0]; t=p[b[i]]; e=s[i,0]
        if sa_cut: g=t[:,12]<CUT; t,e=t[g],e[g]
        X=np.c_[e,t[:,6],t[:,7],t[:,5]]; i=np.where(ok&(b<0))[0]; S=np.c_[s[i][:,[0,4,5]],1/np.abs(s[i,1])]
    R=c['mu'] if l!='MinBias' else c['real']
    if l!='MinBias': a=near(R[:,:3],T,.05)[0]>=0; x=near(R[:,:3],X,.05)[0]>=0 if len(X) else 0*a>0; k=near(R[:,:3],S,.2)[0]>=0 if len(S) else 0*a>0; return a|x|k,int((x&~a).sum())
    A=np.concatenate([np.c_[y,near(y[:,:3],R,d)[0]<0] for y,d in((T,.05),(X,.05),(S,.2)) if len(y)]); return A
B0=None
for nm,v in (('in-out',(False,1,False,False)),('in-out, chi2',(True,1,False,False)),('in-out + SA, window 1',(False,1,False)),('in-out + SA, window 2',(False,2,False)),('in-out + SA, window 2, chi2 on SA tracks',(False,2,True)),('in-out + SA, window 2, chi2 on all',(True,2,True))):
    b,nb=run('BsToMuMu',*v); z,nz=run('ZMM',*v); m=run('MinBias',*v); fk=np.bincount(m[m[:,4]>0,0].astype(int),minlength=int(N.C['MinBias']['n'])); B0=B0 or (b,z,fk); d=lambda x,y:(int(x.sum())-int(y.sum()),'%.1f'%np.sqrt((x!=y).sum())); r=[N.half,nm,len(b),int(b.sum()),*d(b,B0[0]),len(z),int(z.sum()),*d(z,B0[1]),int(fk.sum()),int(fk.sum()-B0[2].sum()),'%.1f'%np.sqrt(((fk-B0[2])**2).sum()),int((m[:,4]==0).sum()),int(((m[:,4]>0)&(m[:,3]>5)).sum()),nb,nz]; w.writerow(r); print(*r,sep=' | ')
