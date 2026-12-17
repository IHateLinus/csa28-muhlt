"""Ours against offline, each with its inside-out muons and its displaced standalone, on the two guns (no pileup). NOT CHECKED. usage: compare.py
A. Yagil, 17 Dec, "3 in 2nd pass OK. I want to see the comparison to offline that includes the in-out part."
Ours
  in-out  tracker track of the HLT, pT > 3, with segments by the decided rule. Two stations, or with a fixed L1 tracker muon (2 GeV) within 0.025 one station in barrel and overlap and two in the endcap. Time cut 12.5 ns. pT of the track.
  standalone  candidates of 2026-12-17-kalman-on-ours, three stations in pass 2, pT = one Kalman pass from our fit.
Offline (release, unchanged)
  in-out  tracker or global muon of muons1stStep or displacedMuons, pT > 3. pT of the muon.
  standalone  displacedStandAloneMuons.
All = in-out if one is there, else standalone. The pT given is that of the in-out muon when there is one. No ID on either side, no L1 asked of the displaced standalone, offline has no time cut.
Odd events. True muons pT > 3, |eta| < 2.4, start below 50 cm (displaced) or 1 cm (prompt). Cone to the true muon 1.0 displaced, 0.5 prompt, the same for all objects of that gun. The highest pT in the cone counts.
Paired errors."""
import sys,os,glob,csv,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../../2026-12-16-displaced-kf/code')
import uproot; from allfit import *; H=os.path.dirname(os.path.abspath(__file__)); mn,TN=sa.mn,sa.TN; W='/ceph/users/yagil/muhlt/kfseg-v1/runs/'; wrap=lambda x:(x+np.pi)%(2*np.pi)-np.pi
def lines(p): return {(int(l[0]),int(l[1]),int(l[2])):int(l[4]) for l in (x.split() for x in open(p)) if l}
def kal(p): return {(int(r[0]),int(r[1]),int(r[2])):(1/max(abs(r[4]),1e-4) if r[3]==0 else 0.) for r in np.loadtxt(p)}
NM=['ours in-out','ours standalone','ours all','off in-out','off standalone','off all','hlt track','off track','off in-out prompt set']; SAVE={}; w=csv.writer(open(H+'/../out/compare.csv','w')); w.writerow('sample region dxy what pT muons'.split()+NM+['all diff','err','in-out diff','err'])
for s,G,d,rmax,cone in(('displaced','displaced-gun-50cm','gun50',50,1.),('prompt','prompt-gun-2to40','prompt',1,.5)):
    K=kal(W+d+'/v2/slots-kf1.txt'); O=np.load(H+f'/../out/offline-{s}.npz')['T']; rows=[]; bo={}
    for x,r in enumerate(O): bo.setdefault((int(r[0]),int(r[1])),[]).append(x)
    for p in sorted(glob.glob(f'/ceph/users/yagil/muhlt/{G}/pt*/probe.root')):
        nm=os.path.basename(os.path.dirname(p)); T=np.load(f'{W}{d}/{nm}.npz')['T']; N=lines(f'{W}{d}/{nm}-slots.txt'); k3=[tuple(int(v) for v in r[:3]) for r in T]; ns=np.array([N.get(q,0) for q in k3]); pt=np.array([K.get(q,0.) for q in k3]); pt=np.where((T[:,3]==1)|(ns>=3),pt,0); by={}
        for x,r in enumerate(k3): by.setdefault(r[:2],[]).append(x)
        a=uproot.open(p)['probe/t'].arrays(sorted(set(sa.BR)|set('lumi tp_vx tp_vy'.split()))); n=len(a); rp=lambda b:np.repeat(np.arange(n),m.num(a[b])); C=lambda q:np.c_[rp(q+'_pt'),f(a[q+'_eta']),f(a[q+'_phi']),f(a[q+'_pt'])]; S=geo(a,m.segments(a)); ok=intime(a,S)
        trk=C('trk'); l1=C('l1tkfix'); l1=l1[l1[:,3]>2]; L=sa.nearest(trk[:,:3],l1[:,:3])[1]<.025; q=mn.pairs(a,TN); k=mn.passes(q,float(TN['scale']),TN['D'])&ok[q['m']]; st=mn.nst(mn.mask(q,k)); hi=trk[:,3]>3; gt=((st>=np.where(reg(trk[:,1])==2,2,1))&hi&L)|((st>=2)&hi)
        t=np.c_[C('tp'),f(a.tp_vx),f(a.tp_vy)]; ev=np.asarray(a.evt); lu=np.asarray(a.lumi)
        for u in np.where((t[:,3]>3)&(abs(t[:,1])<2.4)&(np.hypot(t[:,4],t[:,5])<rmax)&(ev[t[:,0].astype(int)]%2==1))[0]:
            e,et,ph,tp,vx,vy=t[u]; e=int(e); key=(int(lu[e]),int(ev[e])); i=np.array(by.get(key,[]),int); o=O[bo.get(key,[])].reshape(-1,O.shape[1]); z=trk[trk[:,0]==e]; g=gt[trk[:,0]==e]
            mx=lambda E,F,P:max(P[np.hypot(E-et,wrap(F-ph))<cone],default=0.); oo=lambda h:mx(o[h,4],o[h,5],o[h,3]); io=(o[:,2]<2)&((o[:,8]>0)|(o[:,9]>0))&(o[:,3]>3)
            v=[mx(z[g,1],z[g,2],z[g,3]),mx(T[i,4],T[i,5],pt[i]),0,oo(io),oo(o[:,2]==2),0,mx(z[:,1],z[:,2],np.where(z[:,3]>3,z[:,3],0)),oo(o[:,2]>=3),oo(io&(o[:,2]==0))]; v[2]=v[0] or v[1]; v[5]=v[3] or v[4]; rows.append([tp,et,abs(-vx*np.sin(ph)+vy*np.cos(ph))]+v)
    R=np.array(rows); SAVE[s]=R; rg=reg(R[:,1]); print('\n'+s,'odd muons above 3 GeV',len(R)); print('region dxy what pT muons |',' | '.join(NM),'| all ours-offline | in-out ours-offline')
    for gi in(-1,0,1,2):
        for lo,hi in([(0,50),(0,1),(1,5),(5,20),(20,50)] if s=='displaced' else [(0,99)]):
            for wh,cut,pb in(('found',0,[(3,100)]+([(3,4),(4,5),(5,10),(10,100)] if s=='prompt' else [])),('above 20',20,[(10,20),(20,30),(30,100)])):
                for a_,b_ in pb:
                    h=((rg==gi)|(gi<0))&(R[:,2]>=lo)&(R[:,2]<hi)&(R[:,0]>=a_)&(R[:,0]<b_); V=[R[h,3+q]>cut for q in range(len(NM))]; df=lambda x,y:(int(V[x].sum())-int(V[y].sum()),'%.1f'%np.sqrt((V[x]!=V[y]).sum())); r=[s,['all','barrel','overlap','endcap'][gi+1],f'{lo}-{hi}',wh,f'{a_}-{b_}',int(h.sum())]+[int(v.sum()) for v in V]+[*df(2,5),*df(0,3)]; w.writerow(r)
                    print(*r[1:6],'|',' | '.join(map(str,r[6:6+len(NM)])),'| %s +- %s | %s +- %s'%tuple(r[-4:]))
    h=R[:,0]>10
    for x in(2,5): v=R[h&(R[:,3+x]>0)]; r=v[:,3+x]/v[:,0]; print(NM[x],'pT over true, true above 10, median %.3f half width %.3f'%(np.median(r),np.diff(np.percentile(r,[16,84]))[0]/2),len(v))
np.savez_compressed(H+'/../out/muons.npz',**SAVE,names=NM)
