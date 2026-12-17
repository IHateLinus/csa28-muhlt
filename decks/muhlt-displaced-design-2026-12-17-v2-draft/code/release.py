"""Release HLT muons in the displaced gun, odd events, same muons and cone (1.0) as studies/io-match/2026-12-17-offline-with-inout/code/compare.py. usage: release.py   writes release.csv"""
import glob,os,numpy as np,uproot,awkward as ak; H=os.path.dirname(os.path.abspath(__file__)); B=[(0,1),(1,5),(5,20),(20,50),(0,50)]; w=lambda x:(x+np.pi)%(2*np.pi)-np.pi; R=[]
for p in sorted(glob.glob('/ceph/users/yagil/muhlt/displaced-gun-50cm/pt*/probe.root')):
    a=uproot.open(p)['probe/t'].arrays('evt tp_pt tp_eta tp_phi tp_vx tp_vy l3_pt l3_eta l3_phi'.split(),cut='evt%2==1')
    for e in a.tolist():
        for pt,et,ph,x,y in zip(*[e['tp_'+k] for k in('pt','eta','phi','vx','vy')]):
            if pt>3 and abs(et)<2.4 and np.hypot(x,y)<50: R.append((abs(-x*np.sin(ph)+y*np.cos(ph)),any(q>3 and np.hypot(a_-et,w(b-ph))<1 for q,a_,b in zip(e['l3_pt'],e['l3_eta'],e['l3_phi']))))
R=np.array(R); f=open(H+'/../release.csv','w'); f.write('dxy,muons,release\n')
for lo,hi in B: h=(R[:,0]>=lo)&(R[:,0]<hi); s=f'{lo}-{hi},{h.sum()},{int(R[h,1].sum())}'; f.write(s+'\n'); print(s)
