"""DT y offset above 10 GeV: where does it come from"""
import numpy as np, uproot, sys
B='/ceph/users/yagil/muhlt/blind-2026-12-16-stations/'
sys.path.insert(0,B+'check/code'); from extract import *
L=open(I+'files.txt').read().split('\n'); R=[]
for i in range(110):
    samp,nt,_=L[i].split()
    if samp=='MinBias': continue
    d=uproot.open(nt)['probe/t'].arrays(['trk_pt','trk_eta','trk_phi','trk_q','trk_dz','trk_dxy','trk_tp','io_ch_trk','io_ch_id','io_ch_x','io_ch_y'],library='np')
    for k in range(len(d['trk_pt'])):
        g=lambda n:d[n][k]
        for j,t in enumerate(g('io_ch_trk')):
            c=CH.get(int(g('io_ch_id')[j]))
            if c is None or c['s']!=0 or t<0 or g('trk_tp')[t]<0 or g('trk_pt')[t]<3: continue
            pt,eta,phi=[float(g(n)[t]) for n in('trk_pt','trk_eta','trk_phi')]; q=int(g('trk_q')[t]); b=min(int(abs(eta)/0.05),51)
            if not OK[0,b]: continue
            o=np.array([0,0,float(g('trk_dz')[t])]); v=direction(A,Bt,0,b,pt,eta,phi,q)
            z=lambda v:(o+((c['p']-o)@c['z'])/(v@c['z'])*v)
            w=v.copy(); w[2]=np.sinh(eta)
            glob=c['p']+g('io_ch_x')[j]*c['x']+g('io_ch_y')[j]*c['y']
            R.append((pt,eta,z(v)[2]-glob[2],z(w)[2]-glob[2],b,c['y'][2],(samp=='ZMM')))
R=np.array(R); np.save(B+'check/out/ybias.npy',R)
print('MB1, global z of crossing minus stored state, medians in cm. with tables | with plain sinh(eta)')
for lo,hi in((3,5),(5,10),(10,20),(20,40),(40,1e9)):
    for s in(-1,1):
        m=(R[:,0]>=lo)&(R[:,0]<hi)&(R[:,1]*s>0); print(lo,hi,'eta sign',s,int(m.sum()),np.round(np.median(R[m][:,2:4],0),2))
print('local y along z: ',np.unique(np.round(R[:,5])))
print('Bt[0] first bins',Bt[0,:20].round(4).tolist())
