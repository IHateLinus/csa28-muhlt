"""Displaced muons, no pileup. Who finds them, against the distance dxy of the true trajectory line to the beam line. NOT CHECKED. usage: disp.py <label> <rmax cm> <processes> <ntuple> ...
Events hold two muons back to back, so an object belongs to a true muon if it lies within dR 0.5 of its direction and is nearer to it than to the other one. The cone is wide because direction and position of a displaced muon differ.
True muon: pT > 3, |eta| < 2.4, start r < rmax. dxy from start point and direction at the start, curvature ignored. All events used, nothing is tuned here. Objects above 3 GeV unless said.
release   hltPhase2L3Muons as stored (released L1)        track  hltGeneralTracks above 3 GeV
ours      track + segments, z table, scale 0.95, 12.5 ns, decided station rule (1 station barrel and overlap, 2 endcap with L1 match, else 2). ours+L1 = with the match to the fixed L1 tracker muon
SA        our standalone on all segments, 12.5 ns, chi2 20 barrel else 10, pair confirmed by most stations
segs      segments in at least 2 stations in time within the cone, what any standalone could use
L1tk      fixed L1 tracker muon > 2 GeV    L1sa p, d   L1 standalone of the release, prompt and displaced kind, any pT
SA+L1sa   SA with an L1 standalone muon of either kind within dR 0.3, the form counted on MinBias in fakes.py. ours or SA+L1sa = all our muons that have an L1 match
Our standalone step by step, for muons with segs: pair inside the windows, then chi2."""
import sys,os,csv,numpy as np,uproot,awkward as ak; from multiprocessing import Pool
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../../2026-12-16-standalone-redesign/code'); import sa; from sa import m,mn,TN,T,OFF,cc,reg
f=m.flat; BR=sorted(set(sa.BR)|set('l3_pt l3_eta l3_phi l1sa_pt l1sa_eta l1sa_phi l1sa_kind l2_pt l2_eta l2_phi tp_vz tp_nst_dt tp_nst_csc'.split())); NM=['release','track','ours','ours+L1','SA','segs','L1tk','L1sa p','L1sa d','SA win','any ours','SA+L1sa','ours or SA+L1sa']
def one(job):
    p,rmax=job; a=uproot.open(p)['probe/t'].arrays(BR); n=len(a); rp=lambda b:np.repeat(np.arange(n),m.num(a[b])); C=lambda q:np.c_[rp(q+'_pt'),f(a[q+'_eta']),f(a[q+'_phi']),f(a[q+'_pt'])]
    S=m.segments(a); dt=S['st']<4; tm=f(a.ms_time); good=~dt|((tm>-998)&(tm!=0)); t=tm-np.where(dt,OFF[1],OFF[0]); ok=~good|(np.abs(t)<12.5); base=S['ok']&ok
    trk=C('trk'); l1=C('l1tkfix'); l1=l1[l1[:,3]>2]; L=sa.nearest(trk[:,:3],l1[:,:3])[1]<.025 if len(l1) else np.zeros(len(trk),bool); q=mn.pairs(a,TN); k=mn.passes(q,float(TN['scale']),TN['D'])&ok[q['m']]; ns=mn.nst(mn.mask(q,k)); hi=trk[:,3]>3; U=(ns>=np.where(reg(trk[:,1])==2,2,1))&hi&L; V=(ns>=2)&hi
    c,_,_=sa.build(S,np.where(base)[0],'support'); c=np.c_[c[:,0],c[:,4],c[:,5],1/np.abs(c[:,1])]; c=c[c[:,3]>3]
    i,j=m.same_event_pairs(S,np.where(base)[0]); P,e,eta,y,w,D=m.pair_values(S,i,j); h=(np.abs(w)<=T['W'][P,e]).all(1)&np.isfinite(T['A'][P,e,0,0])&T['use'][P]; win=np.c_[S['ev'][i],S['eta'][i],S['phi'][i],np.ones(len(i))*9][h]
    sg=np.c_[S['ev'],S['eta'],S['phi'],sa.SID[S['st']]][base]; s1=C('l1sa'); kd=f(a.l1sa_kind,int); l3=C('l3'); ob={'release':l3[l3[:,3]>3],'track':trk[hi],'ours':trk[(U)|V],'ours+L1':trk[U|(V&L)],'SA':c,'L1tk':l1,'L1sa p':s1[kd==0],'L1sa d':s1[kd==1],'SA win':win}; ob['any ours']=np.r_[ob['ours'],c]; ob['SA+L1sa']=c[sa.nearest(c[:,:3],s1[:,:3])[1]<.3] if len(c) and len(s1) else c[:0]; ob['ours or SA+L1sa']=np.r_[ob['ours+L1'],ob['SA+L1sa']]
    tp=C('tp'); vx,vy,vz=[f(a['tp_v'+x]) for x in 'xyz']; r=np.hypot(vx,vy); d=np.abs(-vx*np.sin(tp[:,2])+vy*np.cos(tp[:,2])); mu=(tp[:,3]>3)&(np.abs(tp[:,1])<2.4)&(r<rmax); out=np.zeros((mu.sum(),len(NM)))
    own=np.full((mu.sum(),2),np.nan); G=tp[(tp[:,3]>1)]
    for x,u in enumerate(np.where(mu)[0]):
        ev,e0,p0,_=tp[u]
        for y_,o in ob.items():
            z=o[o[:,0]==ev]; dr=np.hypot(z[:,1]-e0,m.wrap(z[:,2]-p0)); out[x,NM.index(y_)]=(dr<.5).any()
            if y_ in('SA','track') and (dr<.5).any(): own[x,int(y_=='SA')]=z[dr.argmin(),3]
        z=sg[sg[:,0]==ev]; out[x,NM.index('segs')]=len(set(z[np.hypot(z[:,1]-e0,m.wrap(z[:,2]-p0))<.5][:,3]))>=2
    return n,np.c_[tp[mu],d[mu],r[mu],np.abs(vz[mu]),own,out]
if __name__=='__main__':
    lab,rmax=sys.argv[1],float(sys.argv[2]); 
    with Pool(int(sys.argv[3])) as P: Q=P.map(one,[(p,rmax) for p in sys.argv[4:]],chunksize=1)
    M=np.concatenate([q[1] for q in Q]); np.savez_compressed(f'{H}/../out/{lab}.npz',M=M,names=NM); print(lab,'events',sum(q[0] for q in Q),'muons',len(M),'r <',rmax)
    w=csv.writer(open(f'{H}/../out/{lab}.csv','w')); hd=['pT','region','var','from','to','muons']+NM; w.writerow(hd); rg=reg(M[:,1])
    BN={'dxy':[0,.1,1,2,5,10,20,30,50,100,300.1],'r':[0,1,5,10,20,30,50,100,200,300.1]}
    for pl,ph in((3,1e9),(3,10),(10,30),(30,1e9)):
        for g in(-1,0,1,2):
            for va,col in(('dxy',4),('r',5)):
                B=BN[va]; B=[(B[i],B[i+1]) for i in range(len(B)-1)]+[(0,300.1)]
                for lo,hi in B:
                    h=(M[:,3]>=pl)&(M[:,3]<ph)&((rg==g)|(g<0))&(M[:,col]>=lo)&(M[:,col]<hi)
                    if h.sum()<1: continue
                    row=[f'{pl}-{ph if ph<1e8 else ""}',['all','barrel','overlap','endcap'][g+1],va,lo,hi,int(h.sum()),*M[h][:,9:].sum(0).astype(int)]; w.writerow(row)
    print('END ok')
