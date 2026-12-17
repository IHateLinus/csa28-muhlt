"""Inputs of the blind check of the Kalman pass. A = our fit of all stations, B = one Kalman pass started from it. usage: make_inputs.py <outdir>"""
import sys,glob,os,numpy as np; W='/ceph/users/yagil/muhlt/kfseg-v1/runs/'; o=sys.argv[1]
for s,n in(('gun50','gun1'),('prompt','gun2')):
    K={(int(r[0]),int(r[1]),int(r[2])):(r[4] if r[3]==0 else np.nan) for r in np.loadtxt(W+s+'/v2/slots-kf1.txt')}; T=np.concatenate([np.load(p)['T'] for p in sorted(glob.glob(W+s+'/pt*.npz'))]); b=np.array([K.get((int(r[0]),int(r[1]),int(r[2])),np.nan) for r in T]); np.savez_compressed(f'{o}/candidates_{n}.npz',C=np.c_[T[:,[0,1,2,4,5,8]],b]); print(n,len(T),int(np.isnan(b).sum()))
z=np.load('/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-17-kalman-on-ours/out/minbias-kf.npz'); T=z['T']; np.savez_compressed(f'{o}/candidates_minbias.npz',C=np.c_[T[:,[0,1,2,6,7,8]],z['k_kalman'],T[:,3:5]]); print('minbias',len(T))
