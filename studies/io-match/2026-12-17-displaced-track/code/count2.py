"""MinBias with the tracker track, and pT on the same muons as offline. usage: count2.py
MinBias = candidates of mbev.py (PU200, 5500 events). Track = best track of that candidate, as in gun.py. Events with a candidate above the cut, pT of the standalone, or of the track when there is one."""
import os,csv,numpy as np; from gun import tracks; H=os.path.dirname(os.path.abspath(__file__)); O='/ceph/users/yagil/muhlt/displaced-track-v1/mb/'; R=np.load(O+'sel.npz')['R']; TR={}
for i in range(5): TR.update(tracks(f'{O}mb{i}-tracks.txt'))
k=[tuple(int(v) for v in r[:3]) for r in R]; run=(R[:,6]<.6)|(R[:,3]>10); t=np.array([TR[x][3] if x in TR else 0 for x in k]); hit=np.array([TR[x][11] if x in TR else 0 for x in k]); L=R[:,6]<.6; pt2=np.where(t>0,t,R[:,3]); n=lambda h:len({x[:2] for x,y in zip(k,h) if y}); w=csv.writer(open(H+'/../out/minbias.csv','w')); w.writerow('pT_above events L1_standalone_pT L1_track_pT_when_found'.split())
print('candidates run',run.sum(),'with L1',(L).sum(),'of these with a track',(L&(t>0)).sum(),'| without L1, above 10 GeV',(run&~L).sum(),'with a track',(run&~L&(t>0)).sum())
for c in(3,5,10,20): r=[c,5500,n(L&(R[:,3]>c)),n(L&(pt2>c))]; w.writerow(r); print('MinBias events above',*r,'| no L1, only candidates above 10 GeV',n(run&(R[:,3]>c)),n(run&(R[:,3]>10)&(pt2>c)))
print('with L1: standalone pT, track pT, hits, real muon near'); [print('  %.1f %.1f %d %d'%(R[x,3],t[x],hit[x],R[x,7])) for x in np.where(L)[0]]
G=np.load(H+'/../out/gun.npz')['R']; h=(G[:,0]>10)&(G[:,4]>0)&((G[:,12]>0)|(G[:,13]>0)); q=G[h,0]; sp=lambda v:'median %.3f spread %.3f outside 0.5-2 %d'%(np.median(v),np.diff(np.percentile(v,[16,84]))[0]/2,((v<.5)|(v>2)).sum())
print('\nsame muons, true above 10, found by ours with L1 and by offline',h.sum()); print('ours standalone',sp(G[h,4]/q)); print('ours with track when found',sp(np.where(G[h,5]>0,G[h,5],G[h,4])/q),'with track',(G[h,5]>0).sum()); print('offline',sp(np.where(G[h,13]>0,G[h,13],G[h,12])/q),'with track',(G[h,13]>0).sum())
for nm,lo,hi in(('barrel',0,.83),('overlap',.83,1.24),('endcap',1.24,9)): g=h&(abs(G[:,1])>=lo)&(abs(G[:,1])<hi); q=G[g,0]; print(nm,g.sum(),'| ours standalone',sp(G[g,4]/q),'| ours',sp(np.where(G[g,5]>0,G[g,5],G[g,4])/q),'| offline',sp(np.where(G[g,13]>0,G[g,13],G[g,12])/q))
print('END ok')
