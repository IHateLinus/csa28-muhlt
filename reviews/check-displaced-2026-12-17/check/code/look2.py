"""MinBias: what the S tracks that are not real are made of. GUN1: role of the start radius. Segment times. T5 candidates."""
import sys; sys.argv=['x','main','']
exec(open('/ceph/users/yagil/muhlt/blind-2026-12-17-displaced/check/code/tables.py').read().split("if __name__")[0])
import uproot
m=np.load(K+'work/muons_GUN1.npz'); tp=m['tp']; D=load('GUN1'); rr=np.hypot(tp[:,5],tp[:,6]); q=(tp[:,1]>3)&(m['dxy']<1); Q=tp[:,[0,2,3]]
tk=near(Q,D['trk'],D['n'],.5)[:,0]>0; l3=near(Q,np.c_[D['l3'],0*D['l3'][:,0]][D['l3'][:,1]>3],D['n'],.5)[:,0]>0
for a,b in ((0,2),(2,5),(5,10),(10,20),(20,50)):
    s=q&(rr>=a)&(rr<b); print('GUN1 dxy<1, start radius',a,b,'muons',s.sum(),'trk',tk[s].sum(),'l3',l3[s].sum())
D=load('MinBias'); n=D['n']; L=[l.split()[1] for l in open(IN+'files.txt') if l.startswith('MinBias')]
pu=[];sg=[];o=0
chz={int(r['id']):1 for r in csv.DictReader(open(IN+'chambers.csv'))}
sys.path.insert(0,K+'code'); import fast
MS=['id','hasphi','haszed','x','y','xerr','yerr','dxdz','dydz','dxdzerr','dydzerr','time']
for f in L:
    X=uproot.open(f)['probe/t'].arrays(['pumu_pt','pumu_eta','pumu_phi','pumu_q','pumu_bx']+['ms_'+k for k in MS],library='np'); N=len(X['pumu_pt'])
    e=np.repeat(np.arange(N),[len(x) for x in X['pumu_pt']])+o; pu.append(np.c_[e,*[np.concatenate(X['pumu_'+k]).astype(float) for k in ('pt','eta','phi','q','bx')]])
    ms={k:np.concatenate(X['ms_'+k]).astype(int if k=='id' else float) for k in MS}; S=fast.segments(ms); e=np.repeat(np.arange(N),[len(x) for x in X['ms_x']])+o
    sg.append(np.c_[e,S['eta'],S['phi'],S['intime'],ms['time'],S['dt'],S['hasphi']]); o+=N
pu=np.concatenate(pu); sg=np.concatenate(sg)
print('MinBias segments per event',len(sg)/n,'with phi',(sg[:,6]==1).sum()/n,'in time',((sg[:,6]==1)&(sg[:,3]==1)).sum()/n)
print('true in-time bx0 pt>2',((pu[:,1]>2)&(pu[:,5]==0)).sum(),'other bx',{b:int(((pu[:,1]>2)&(pu[:,5]==b)).sum()) for b in range(-3,4)})
tru=np.r_[D['tp'][D['tp'][:,1]>2][:,[0,1,2,3,4]],D['pumu'][:,[0,1,2,3,4]]]; oot=pu[(pu[:,1]>2)&(pu[:,5]!=0)][:,:5]; soft=np.r_[pu[(pu[:,1]<=2)&(pu[:,5]==0)][:,:5],D['tp'][D['tp'][:,1]<=2][:,[0,1,2,3,4]]]; softo=pu[(pu[:,1]<=2)&(pu[:,5]!=0)][:,:5]
sin=sg[(sg[:,6]==1)&(sg[:,3]==1)]; sout=sg[(sg[:,6]==1)&(sg[:,3]==0)]; asT=lambda s: np.c_[s[:,0],s[:,0]*0+1,s[:,1],s[:,2],s[:,0]*0+1]
for me in ('S0','S1','S2','B2','B3'):
    O=D[me]; O=O[O[:,1]>3]; q=O[:,[0,2,3]]; g=lambda T,r=.5: near(q,T,n,r)[:,0]>0
    R=g(tru); A=~R&g(oot); B=~R&~A&(g(soft)); C=~R&~A&~B&g(softo); i3=g(asT(sin),.2); o3=g(asT(sout),.2)
    print(me,'objects pt>3',len(O),'real',R.sum(),'else true muon pt>2 of another bx',A.sum(),'else soft bx0',B.sum(),'else soft other bx',C.sum(),'none',(~R&~A&~B&~C).sum(),'| not real: with in-time segment within .2',(~R&i3).sum(),'only out-of-time',(~R&~i3&o3).sum(),'neither',(~R&~i3&~o3).sum(),'| |eta| of not real 10,50,90%',np.percentile(np.abs(O[~R,2]),[10,50,90]).round(2))
