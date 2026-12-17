"""Muons found and passing a pT cut, ours against the Kalman fit of offline. NOT CHECKED. usage: count.py <label> <start below cm> <offline npz> <probe.root> ...
True muon pT > 2, |eta| < 2.4, start r below the limit. An object belongs to the muon if it lies within dR 0.5 of its direction (two muons back to back, no pileup). ODD and EVEN are both stored, parity in column 6.
pass 1 = today's standalone (windows with the beam line) on all segments, with the beam pT and with the free pT of gen.refit. 'pair' = best pair, 'all' = all stations (allfit.py). pass 2 = gen.find on the segments that pass 1 left.
kf = standAloneMuons, kf beam = the same with the beam spot, kfd = displacedStandAloneMuons, l2 = level 2 of the release (beam spot, starts from the L1 tracker muon).
Stored per muon and kind: highest pT in the cone (0 = none), q/pT of the nearest. L1 = an L1 standalone muon within dR 0.5 of the muon."""
import uproot; from allfit import *
TA=dict(np.load(TF))
NM=['ours beam','pair free + pass 2','all free + pass 2','kf beam','kf','kfd','l2','pass 2 alone']
def rd(p,rmax,O,W2):
    a=uproot.open(p)['probe/t'].arrays(sorted(set(sa.BR)|set('lumi tp_q tp_vx tp_vy tp_vz l2_pt l2_eta l2_phi l2_q l1sa_pt l1sa_eta l1sa_phi'.split()))); n=len(a); S=geo(a,m.segments(a)); base=S['ok']&intime(a,S); rp=lambda b:np.repeat(np.arange(n),m.num(a[b]))
    c,sg,ci=sa.build(S,np.where(base)[0],'support'); Z=refit(S,sg,ci,len(c)); used=np.zeros(len(base),bool); used[sg]=True; g,gs,gc=find(S,np.where(base&~used)[0],W2); A1=fitall(S,sg,ci,len(c),Z,TA); A1[:,0]=np.where(np.isfinite(A1[:,0]),A1[:,0],Z[:,0]); A2=fitall(S,gs,gc,len(g),g[:,[1,2,7]],TA); A2=np.where(np.isfinite(A2[:,0]),A2[:,0],g[:,1]) if len(g) else np.zeros(0)
    key={(int(l),int(e)):x for x,(l,e) in enumerate(zip(a.lumi,a.evt))}; o=O['T']; oe=np.array([key.get((int(l),int(e)),-1) for l,e in o[:,:2]]); o,oe=o[oe>=0],oe[oe>=0]; kf=lambda k:np.c_[oe,o[:,4],o[:,5],o[:,6]/o[:,3]][o[:,2]==k]
    fr=np.c_[c[:,0],c[:,4],c[:,5],Z[:,0]]; fr=fr[np.isfinite(fr[:,3])]; p2=np.c_[g[:,[0,4,5]],A2]; al=np.c_[c[:,0],c[:,4],c[:,5],A1[:,0]]; al=al[np.isfinite(al[:,3])]; ob=[np.c_[c[:,0],c[:,4],c[:,5],c[:,1]],np.r_[fr,g[:,[0,4,5,1]]],np.r_[al,p2],kf(1),kf(0),kf(2),np.c_[rp('l2_pt'),f(a.l2_eta),f(a.l2_phi),f(a.l2_q)/f(a.l2_pt)],p2]; l1=np.c_[rp('l1sa_pt'),f(a.l1sa_eta),f(a.l1sa_phi)]
    t=np.c_[rp('tp_pt'),f(a.tp_eta),f(a.tp_phi),f(a.tp_pt)]; vx,vy=f(a.tp_vx),f(a.tp_vy); d=-vx*np.sin(t[:,2])+vy*np.cos(t[:,2]); mu=np.where((t[:,3]>2)&(np.abs(t[:,1])<2.4)&(np.hypot(vx,vy)<rmax))[0]; q=f(a.tp_q); par=np.asarray(a.evt)%2; seg=np.c_[S['ev'],S['eta'],S['phi'],SID[S['st']]][base]; R=np.zeros((len(mu),8+2*len(ob)))
    for x,u in enumerate(mu):
        ev,e0,p0,pt=t[u]; near=lambda z:np.hypot(z[:,1]-e0,m.wrap(z[:,2]-p0)); z=seg[seg[:,0]==ev]; y=l1[l1[:,0]==ev]; R[x,:8]=pt,e0,q[u],d[u],np.hypot(vx[u],vy[u]),len(set(z[near(z)<.5][:,3])),par[int(ev)],(near(y)<.5).any()
        for w,b in enumerate(ob):
            z=b[b[:,0]==ev]; r=near(z); h=r<.5
            if h.any(): R[x,8+2*w]=1/np.maximum(np.abs(z[h][:,3]),1e-4).min(); R[x,9+2*w]=z[r.argmin(),3]
    return R
if __name__=='__main__':
    lab,rmax=sys.argv[1],float(sys.argv[2]); O=np.load(sys.argv[3]); W2=np.load(H+'/../out/pass2.npz'); R=np.concatenate([rd(p,rmax,O,W2) for p in sys.argv[4:]]); np.savez_compressed(f'{H}/../out/count-{lab}.npz',R=R,names=NM); R=R[R[:,6]==1]; print(lab,'odd events. muons',len(R)); rg=reg(R[:,1]); PB=[(2,5),(5,10),(10,15),(15,20),(20,30),(30,100)]
    DB=[(0,99)] if rmax<2 else [(0,5),(5,10),(10,20),(20,30),(30,50)]; print('found, any pT | L1 sa |',' | '.join(NM))
    for r in(-1,0,1,2):
        for lo,hi in DB:
            h=(np.abs(R[:,3])>=lo)&(np.abs(R[:,3])<hi)&((rg==r)|(r<0))&(R[:,0]>3); print(['all','barrel','overlap','endcap'][r+1],'dxy %d-%d'%(lo,hi),h.sum(),'|',int(R[h,7].sum()),'|',' | '.join(str(int((R[h,8+2*w]>0).sum())) for w in range(len(NM))))
    for cut in(10,20):
        print('pass',cut,'GeV |',' | '.join(NM))
        for r in(-1,0,1,2):
            for dl,dh in ([(0,99)] if rmax<2 else [(0,5),(5,20),(20,50)]):
                for lo,hi in PB:
                    h=(R[:,0]>=lo)&(R[:,0]<hi)&((rg==r)|(r<0))&(np.abs(R[:,3])>=dl)&(np.abs(R[:,3])<dh)
                    if h.sum()>=20: print(['all','barrel','overlap','endcap'][r+1],'dxy %d-%d pT %d-%d'%(dl,dh,lo,hi),h.sum(),'|',' | '.join(str(int((R[h,8+2*w]>cut).sum())) for w in range(len(NM))))
    print('resolution of q/pT, half width of measured over true, right charge |',' | '.join(NM))
    for r in(0,1,2):
        for dl,dh in ([(0,99)] if rmax<2 else [(0,5),(5,20),(20,50)]):
            for lo,hi in((3,10),(10,30),(30,100)):
                h=(R[:,0]>=lo)&(R[:,0]<hi)&(rg==r)&(np.abs(R[:,3])>=dl)&(np.abs(R[:,3])<dh); s=[]
                for w in range(len(NM)):
                    v=(R[h,9+2*w]*R[h,2]*R[h,0])[R[h,8+2*w]>0]; s.append('-' if len(v)<20 else '%.2f %.2f %.2f'%(np.median(v),np.diff(np.percentile(v,[16,84]))[0]/2,(v>0).mean()))
                print(['barrel','overlap','endcap'][r],'dxy %d-%d pT %d-%d'%(dl,dh,lo,hi),h.sum(),'|',' | '.join(s))
