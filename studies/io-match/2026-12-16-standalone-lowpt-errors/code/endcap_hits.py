"""1. E in slices of |eta| above 1.0, one value for all stations there (score of scan_E.py). 2. pulls and tails against the number of DT phi hits. 3. bias and width per |eta| cell at 3-4 GeV, 1.0-1.4. Even events. NOT CHECKED."""
from model2 import *
z,best=loadbest(); w=z['window']==1; fold=(np.random.default_rng(5).permutation(int(z['muon'].max())+1)%5)[z['muon'].astype(int)]; S1=[2.2,2.7,2.9,3.8,2.5,2.5,2.5,2.5,2.5]
def score(Est,ms=False):
    c=np.full(len(w),np.nan); q=np.full((len(w),3),np.nan)
    for f in range(5):
        t=np.where(fold==f)[0]; M=derive2(z,best&(fold!=f),Est,ncell=25,endcap_stored=False); p,e=z['P'][t],z['e'][t]; u=1/z['pt'][t]; V=cov(z['D'][t],M['C1'][p,e],u,M['E'][p,e]); r=(z['y'][t]-F(M['A'][p,e],z['q'][t]*u))*z['q'][t,None]; c[t]=np.linalg.slogdet(V)[1]+np.minimum(np.einsum('ni,nij,nj->n',r,np.linalg.inv(V),r),25); q[t]=r/np.sqrt(np.einsum('nii->ni',V))
    return c,q
h=w&(z['pt']>3)&(z['pt']<200); EV=[0,.5,1,1.5,2,2.5,3]; R={E:score(S1[:4]+[E]*5) for E in EV}
G=[(10,12),(12,14),(14,16),(16,19),(19,25)]; me11=PA[z['P']]==4; print('score, ME stations E =',EV)
for a,b in G:
    for nm,x in(('all',np.ones(len(w),bool)),('pairs with ME1/1',me11),('pairs without',~me11)):
        s=h&(z['e']>=a)&(z['e']<b)&x&(z['st_a']>3)
        if s.sum()>60: print('|eta| %.1f-%.1f'%(a/10,b/10),nm,s.sum(),*['%.3f'%R[E][0][s].mean() for E in EV],'pT<5:',*['%.3f'%R[E][0][s&(z['pt']<5)].mean() for E in EV])
q=R[2.5][1]; q0=score([0]*9)[1]
print('\nDT segments, barrel, b pull with corrected errors: phi hits, side, pT, n, width, %>3 | stored method width, %>3')
for nm,c,n in(('a',0,0),('b',0,1)):
    for lo,hi in((3,5),(5,10),(10,200)):
        for n0,n1 in((3,4),(5,6),(7,8)): s=h&best&(z['e']<8)&(z['nphi_'+nm]>=n0)&(z['nphi_'+nm]<=n1)&(z['pt']>lo)&(z['pt']<hi); print(nm,f'{lo}-{hi}',f'{n0}-{n1}',s.sum(),'%.2f %.1f%%'%(w68(q[s,n]),100*(np.abs(q[s,n])>3).mean()),'| %.2f %.1f%%'%(w68(q0[s,n]),100*(np.abs(q0[s,n])>3).mean()),'median stored error mrad %.1f'%(1e3*np.sqrt(np.median(z['D'][s,n]))))
print('\n3-4 GeV, ME pairs, per cell: n, median pull b_a b_b dphi, width | E 0 then E 2.5')
for e in range(10,15):
    for lo,hi in((3,3.5),(3.5,4)):
        s=w&best&(z['e']==e)&(z['st_a']>3)&(z['pt']>lo)&(z['pt']<hi)
        if s.sum()>14: print(e/10,f'{lo}-{hi}',s.sum(),*['%.2f'%v for v in np.median(q0[s],0)],*['%.2f'%w68(q0[s,c]) for c in range(3)],'|',*['%.2f'%v for v in np.median(q[s],0)],*['%.2f'%w68(q[s,c]) for c in range(3)])
