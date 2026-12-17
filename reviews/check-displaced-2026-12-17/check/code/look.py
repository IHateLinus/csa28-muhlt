"""Critical look: what the matching cones do, empty table cells, sign bias, unequal conditions."""
import sys; sys.argv=['x','main','']
import numpy as np; exec(open('/ceph/users/yagil/muhlt/blind-2026-12-17-displaced/check/code/tables.py').read().split("if __name__")[0])
import os
np.set_printoptions(linewidth=200,precision=4,suppress=True)
z=np.load(IN+'standalone_constants.npz')
for s in ('GUN1','GUN2'):
    D=load(s); n=D['n']; m=np.load(K+f'work/muons_{s}.npz'); tp,dxy,odd=m['tp'],m['dxy'],m['odd']; sel=odd&(tp[:,1]>3); Q=tp[:,[0,2,3]]
    print('==',s)
    # found versus cone size
    for me in METH:
        print(me,'found at cone .2 .3 .5 .7 1.0 1.5:',[int((near(Q[sel],D[me],n,r)[:,0]>0).sum()) for r in (.2,.3,.5,.7,1.,1.5)],'of',sel.sum())
    # dR of nearest object for dxy>20
    for me in METH:
        d=m['N_'+me][:,3]; q=sel&(dxy>=20) if s=='GUN1' else sel&(tp[:,1]<6); v=d[q&np.isfinite(d)&(d<1.5)]; print(me,'nearest dR median, 90, 97%',np.percentile(v,[50,90,97]) if len(v) else '')
    # objects per muon and objects not near any muon
    allmu=D['tp']; 
    for me in METH:
        O=D[me]; r=near(O[:,[0,2,3]],allmu[:,:5],n,.5); print(me,'objects',len(O),'not within .5 of any muon',int((r[:,0]==0).sum()),'same with pt>10',int(((r[:,0]==0)&(O[:,1]>10)).sum()))
        T,l=groups(O,n); c=[((np.hypot(T[l[int(e)]:l[int(e)+1],2]-a,wrap(T[l[int(e)]:l[int(e)+1],3]-b))<.5).sum()) for e,a,b in Q[sel]]; print('   objects per found muon: share with >1',round(float(np.mean(np.array(c)>1)/max(np.mean(np.array(c)>0),1e-9)),4), 'max pt object is not the nearest is possible there')
    # opposite muon in cone
    dd=[]; 
    for i in range(0,len(tp)-1):
        if tp[i,0]==tp[i+1,0]: dd.append(np.hypot(tp[i,2]-tp[i+1,2],wrap(tp[i,3]-tp[i+1,3])))
    print('smallest dR between the two muons',min(dd))
    # even against odd
    for me in METH:
        f=m['N_'+me][:,0]>0; b=tp[:,1]>3; print(me,'found share odd, even',round(f[b&odd].mean(),4),round(f[b&~odd].mean(),4), 'pt>10|pt 20-100', round((m['N_'+me][b&odd&(tp[:,1]>20),1]>10).mean(),4), round((m['N_'+me][b&~odd&(tp[:,1]>20),1]>10).mean(),4))
    # by charge
    for me in ('B1','B2','B3','S0','S1','S2'):
        o=[]
        for ch in (-1,1):
            q=sel&(tp[:,4]==ch)&(m['N_'+me][:,0]>0)&(tp[:,1]>10); v=m['N_'+me][q,2]*ch*tp[q,1]; o+=[round(np.median(v),3),round((m['N_'+me][sel&(tp[:,4]==ch)&(tp[:,1]>10),1]>20).mean(),3)]
        print(me,'q=-1 median, share pt>20; q=+1 same (tp pt>10)',o)
    # clipped values and boundaries
    c=D['cand']; ok=np.isfinite(c[:,3]); print('first pass cands',(c[:,1]==1).sum(),'without refit',((c[:,1]==1)&~ok).sum(),'|k2|>=.4999',(np.abs(c[ok,3])>=.4999).sum(),'|k3|>=.4999',(np.abs(c[ok,4])>=.4999).sum(),'|d2|>50',(np.abs(c[ok,7])>50).sum(),'|d2|>100',(np.abs(c[ok,7])>100).sum(),'n3==0',(c[ok,14]==0).sum(),'pass1 pt B2>1000',(np.abs(c[ok,3])<1e-3).sum(),'cands with 0 confirming',(c[:,13]==0).mean())
    # muons not found, where
    for lo,hi in ((1.04,1.2),(1.5,1.7),(2.2,2.4)):
        q=sel&(np.abs(tp[:,2])>=lo)&(np.abs(tp[:,2])<hi); print('|eta|',lo,hi,'muons',q.sum(),{me:int((m['N_'+me][q,0]>0).sum()) for me in METH})
    # T2 max against nearest
    for me in METH:
        N=m['N_'+me]; q=sel&(N[:,0]>0); print(me,'pt of nearest differs from highest pt',int((np.abs(1/np.abs(N[q,2])/N[q,1]-1)>1e-6).sum()),'low muons (3-10) above 20 highest, nearest',int((N[q&(tp[:,1]<10),1]>20).sum()),int((np.abs(N[q&(tp[:,1]<10),2])<.05).sum()))
