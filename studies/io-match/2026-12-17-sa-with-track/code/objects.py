"""Objects for the SA-only muons of the prompt path with and without a tracker track, pileup 200. usage: objects.py <processes> <outdir>
A. Yagil, 17 Dec, "check 2 and report performance of SA only w and wo it" / "agree w 3" / "agree w 1".
in-out   HLT track pT > 3 with segments (new z table, scale 0.95, 12.5 ns, one station in barrel and overlap, two in the endcap), matched to a fixed L1 tracker muon above 2 GeV within 0.025.
SA       our standalone with the beam spot (sa.build, support, 12.5 ns) on the segments not claimed by an in-out muon. For the windows also on all segments.
For every SA and every HLT track above 2 GeV within |deta| < 0.3 that is not an in-out muon: dphi = SA direction at the beam line computed with the pT of the TRACK minus phi of the track, deta, and dk = (q/pT track - q/pT SA) / error of the SA.
L1 SA    distance of the first segment of the SA to every l1sa_* (which sits at station 1)."""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../../2026-12-16-standalone-redesign/code')
import sa; from sa import *; H=os.path.dirname(os.path.abspath(__file__)); BRX=sorted(set(BR)|set('lumi trk_q l1sa_pt l1sa_eta l1sa_phi l1sa_tf l1sa_kind tp_vx tp_vy'.split()))
def bend(k,s,e): u=np.abs(k); return np.sign(k)*(m.cubic(u)*np.nan_to_num(T['g'][s,np.minimum((np.abs(e)/.1).astype(int),m.NETA-1)])).sum(1)
def one(job):
    lab,p,par,out=job; a=uproot.open(p)['probe/t'].arrays(BRX,cut=f'evt%2=={par}'); n=len(a); S=m.segments(a); dt=S['st']<4; tm=f(a.ms_time); good=~dt|((tm>-998)&(tm!=0)); t=tm-np.where(dt,OFF[1],OFF[0]); ok=~good|(np.abs(t)<WT); rp=lambda b:np.repeat(np.arange(n),m.num(a[b])); C=lambda q:np.c_[rp(q+'_pt'),f(a[q+'_eta']),f(a[q+'_phi']),f(a[q+'_pt'])]
    trk=C('trk'); kt=f(a.trk_q)/trk[:,3]; l1=C('l1tkfix'); l1=l1[l1[:,3]>2]; L=nearest(trk[:,:3],l1[:,:3])[1]<.025; q=mn.pairs(a,TN); k=mn.passes(q,float(TN['scale']),TN['D'])&ok[q['m']]; ns=mn.nst(mn.mask(q,k)); r1=(ns>=np.where(reg(trk[:,1])==2,2,1))&(trk[:,3]>3); io=r1&L; cl=np.zeros(len(dt),bool); cl[q['m'][k&io[q['t']]]]=True; ls=np.c_[C('l1sa'),f(a.l1sa_tf),f(a.l1sa_kind)]
    tp=C('tp'); pu=C('pumu'); bx=f(a.pumu_bx); r=dict(n=n,real=np.r_[tp[tp[:,3]>2],pu[(pu[:,3]>2)&(bx==0)]],io=trk[io],l1=l1,lead=np.array([max(x,default=0) for x in a.l1tkfix_pt.tolist()]))
    mu=tp[(tp[:,3]>3)&(np.abs(tp[:,1])<2.4)&(np.hypot(f(a.tp_vx),f(a.tp_vy))<1)]; hi=trk[:,3]>2; r['mu']=np.c_[mu,nearest(mu[:,:3],trk[io][:,:3])[1]<.05,nearest(mu[:,:3],trk[hi][:,:3])[1]<.05,nearest(mu[:,:3],l1[:,:3])[1]<.025]
    for nm,idx in(('free',np.where(S['ok']&ok&~cl)[0]),('all',np.where(S['ok']&ok)[0])):
        c=build(S,idx,'support')[0]; c=c[1/np.abs(c[:,1])>3]; s=c[:,8].astype(int); ph=m.wrap(c[:,5]+bend(c[:,1],s,c[:,4])); X=[]; D=np.full((len(c),3),np.nan)
        for e in np.unique(c[:,0]) if len(c) else []:
            i=np.where(c[:,0]==e)[0]; j=np.where((trk[:,0]==e)&hi&((~io)|(nm=='all')))[0]; z=ls[ls[:,0]==e]
            for x in i:
                if len(z): de,dp=z[:,1]-c[x,4],m.wrap(z[:,2]-ph[x]); w=np.where((np.abs(de)<.6))[0]; 
                if len(z) and len(w): b=w[np.abs(dp[w]).argmin()]; D[x]=de[b],dp[b],z[b,4]
                g=j[np.abs(trk[j,1]-c[x,4])<.3]; pr=m.wrap(ph[x]-bend(kt[g],np.full(len(g),s[x]),np.full(len(g),c[x,4])))
                X.append(np.c_[np.full(len(g),x),g,m.wrap(trk[g,2]-pr),trk[g,1]-c[x,4],(kt[g]-c[x,1])/c[x,2],trk[g,3],trk[g,1],trk[g,2],ns[g],r1[g]][np.abs(m.wrap(trk[g,2]-pr))<.3])
        r['sa|'+nm]=np.c_[c,D]; r['pair|'+nm]=np.concatenate(X) if X else np.zeros((0,10))
    np.savez_compressed(f'{out}/{lab}__{par}__{os.path.basename(p)[:-5]}.npz',**r); return lab,par,n,len(r['sa|free'])
if __name__=='__main__':
    out=sys.argv[2]; os.makedirs(out,exist_ok=True); J=[(l,p,par,out) for l,p in cc.paths() if l in('BsToMuMu','ZMM','MinBias','WToMuNu','Upsilon1S') for par in((0,1) if l in('BsToMuMu','ZMM','MinBias') else (0,))]
    with Pool(int(sys.argv[1])) as P: Q=P.map(one,J,chunksize=1)
    for l in sorted({q[0] for q in Q}): print(l,[(par,sum(q[2] for q in Q if q[:2]==(l,par)),sum(q[3] for q in Q if q[:2]==(l,par))) for par in(0,1)])
    print('END ok')
