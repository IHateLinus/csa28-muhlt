"""quick look: all-station fit against the pair fit and offline, ODD events. usage: try.py <gun start limit> <probe.root> ..."""
from allfit import *; import glob
TA=dict(np.load(TF))
def rd(p,gun,rmax,cut=True):
    a=uproot.open(p)['probe/t'].arrays(sorted(set(BRT)|{'tp_vz'}),cut='evt%2=='+os.environ.get('PAR','1')); S=geo(a,m.segments(a)); base=S['ok']&intime(a,S); c,sg,ci=sa.build(S,np.where(base)[0],'support'); Z=refit(S,sg,ci,len(c)); A=fitall(S,sg,ci,len(c),Z,TA); Bm=fitall(S,sg,ci,len(c),np.c_[c[:,1],c[:,2],0*c[:,1]],TA,sd=.01)
    ev=np.repeat(np.arange(len(a)),m.num(a.tp_pt)); pt,e0,p0,q,vx,vy=[f(a['tp_'+x]) for x in('pt','eta','phi','q','vx','vy')]; d=-vx*np.sin(p0)+vy*np.cos(p0); R=[]
    for u in np.where((pt>3)&(np.abs(e0)<2.4)&(np.hypot(vx,vy)<rmax))[0]:
        z=np.where(c[:,0]==ev[u])[0]
        if len(z):
            r=np.hypot(c[z,4]-e0[u],m.wrap(c[z,5]-p0[u])); b=z[r.argmin()]
            if r.min()<(.5 if gun else .2): R.append([pt[u],e0[u],q[u],d[u],c[b,1],Z[b,0],A[b,0],Bm[b,0],Z[b,2],A[b,2],A[b,4],A[b,5],Z[b,1],A[b,1]])
    return np.array(R).reshape(-1,14)
def show(R,DB,PB=((3,5),(5,10),(10,30),(30,100))):
    print('region dxy pT n | median half-width right-charge: beam pair | beam all | free pair | free all || d error pair, all | chi2/dof median | err/|k| expected pair, all')
    for r in range(3):
        for dl,dh in DB:
            for lo,hi in PB:
                h=(reg(R[:,1])==r)&(R[:,0]>=lo)&(R[:,0]<hi)&(np.abs(R[:,3])>=dl)&(np.abs(R[:,3])<dh)&np.isfinite(R[:,5])&np.isfinite(R[:,6])
                if h.sum()<20: continue
                w=lambda v:np.diff(np.percentile(v,[16,84]))[0]/2; s=['%.2f %.2f %.2f'%(np.median(v),w(v),(v>0).mean()) for v in(R[h,x]*R[h,2]*R[h,0] for x in(4,7,5,6))]; print(['barrel','overlap','endcap'][r],'%d-%d'%(dl,dh),'%d-%d'%(lo,hi),h.sum(),'|',' | '.join(s),'|| %.1f %.1f | %.2f | %.2f %.2f'%(w(R[h,8]-R[h,3]),w(R[h,9]-R[h,3]),np.median(R[h,10]/np.maximum(2*R[h,11]-3,1)),np.median(R[h,12]*R[h,0]),np.median(R[h,13]*R[h,0])))
if __name__=='__main__':
    D=sorted(glob.glob('/ceph/users/yagil/muhlt/displaced-gun-50cm/pt*/probe.root'))
    with Pool(8) as P: G=P.starmap(rd,[(p,1,50) for p in D]); Q=P.starmap(rd,[(p,0,1) for l,p in sa.cc.paths() if l in('BsToMuMu','ZMM','WToMuNu')],chunksize=1)
    print('PROMPT, pileup 200, parity',os.environ.get('PAR','1')); show(np.concatenate(Q),[(0,99)]); print('GUN'); show(np.concatenate(G),[(0,5),(5,20),(20,50)],((3,10),(10,30),(30,100)))
