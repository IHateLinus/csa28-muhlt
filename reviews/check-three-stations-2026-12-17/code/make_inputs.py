"""Inputs of the blind check of three stations and of ours against offline. usage: make_inputs.py <outdir>
A = ours, D = offline. X1 = tracker based muons, X2 = standalone candidates. gun1 = displaced, gun2 = prompt."""
import sys,os,glob,numpy as np; M='/home/users/yagil/csa28/exchange/muhlt/studies/io-match/'; sys.path.insert(0,M+'2026-12-16-displaced-kf/code')
import uproot; from allfit import *; mn,TN=sa.mn,sa.TN; W='/ceph/users/yagil/muhlt/kfseg-v1/runs/'; o=sys.argv[1]
def lines(p): return {(int(l[0]),int(l[1]),int(l[2])):int(l[4]) for l in (x.split() for x in open(p)) if l}
def kal(p): return {(int(r[0]),int(r[1]),int(r[2])):(r[4] if r[3]==0 else np.nan) for r in np.loadtxt(p)}
for s,G,d,n_ in(('displaced','displaced-gun-50cm','gun50','gun1'),('prompt','prompt-gun-2to40','prompt','gun2')):
    K=kal(W+d+'/v2/slots-kf1.txt'); A1=[];A2=[]
    for p in sorted(glob.glob(f'/ceph/users/yagil/muhlt/{G}/pt*/probe.root')):
        nm=os.path.basename(os.path.dirname(p)); T=np.load(f'{W}{d}/{nm}.npz')['T']; N=lines(f'{W}{d}/{nm}-slots.txt'); k3=[tuple(int(v) for v in r[:3]) for r in T]; A2.append(np.c_[T[:,:2],T[:,4:6],[K.get(q,np.nan) for q in k3],T[:,3],[N.get(q,0) for q in k3]])
        a=uproot.open(p)['probe/t'].arrays(sorted(set(sa.BR)|{'lumi'})); rp=lambda b:np.repeat(np.arange(len(a)),m.num(a[b])); C=lambda q:np.c_[rp(q+'_pt'),f(a[q+'_eta']),f(a[q+'_phi']),f(a[q+'_pt'])]; S=geo(a,m.segments(a)); ok=intime(a,S); trk=C('trk'); l1=C('l1tkfix'); l1=l1[l1[:,3]>2]; L=sa.nearest(trk[:,:3],l1[:,:3])[1]<.025; q=mn.pairs(a,TN); k=mn.passes(q,float(TN['scale']),TN['D'])&ok[q['m']]; st=mn.nst(mn.mask(q,k)); hi=trk[:,3]>3; gt=((st>=np.where(reg(trk[:,1])==2,2,1))&hi&L)|((st>=2)&hi); t=trk[gt]; e=t[:,0].astype(int); A1.append(np.c_[np.asarray(a.lumi)[e],np.asarray(a.evt)[e],t[:,1:]])
    O=np.load(M+f'2026-12-17-offline-with-inout/out/offline-{s}.npz')['T']; i=(O[:,2]<2)&((O[:,8]>0)|(O[:,9]>0))&(O[:,3]>3); sw=lambda x:x[:,[0,1,4,5,3]]
    np.savez_compressed(f'{o}/objects_{n_}.npz',A1=np.concatenate(A1),A2=np.concatenate(A2),D1a=sw(O[i&(O[:,2]==0)]),D1b=sw(O[i&(O[:,2]==1)]),D2=sw(O[O[:,2]==2])); print(n_,{k:len(v) for k,v in np.load(f'{o}/objects_{n_}.npz').items()})
B=np.load(M+'2026-12-17-three-stations/out/muons.npz')['minbias']; k=np.load(M+'2026-12-17-kalman-on-ours/out/minbias-kf.npz')['k_kalman']; np.savez_compressed(f'{o}/candidates_minbias.npz',C=np.c_[B[:,[0,1,6,7]],k,B[:,4],B[:,11],B[:,3]]); print('minbias',len(B))
