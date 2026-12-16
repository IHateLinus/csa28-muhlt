"""Candidates of the correction on even events, each muon tested with a table made without it (5 folds). NOT CHECKED. Pairs inside the windows.
% of muons with smallest chi2 < 10, its 99.5% point (3-10), then for the pair that sets pT (smallest expected error among pairs with chi2 < 10): half 16-84 width of pT-true/pT-reco-1, wrong charge."""
from model import *
z,best=loadbest(); w=z['window']==1; fold=(np.random.default_rng(5).permutation(int(z['muon'].max())+1)%5)[z['muon'].astype(int)]
V={'stored, E 0':dict(E=[0,0,0]),'E 0, no removal':dict(E=[0,0,0],trunc=False),'E 2.2':dict(E=[2.2,2.2,0]),'E 2.5/2.0':dict(E=[2.5,2,0]),'E 2.2 no removal':dict(E=[2.2,2.2,0],trunc=False),'E 2.2 mean s':dict(E=[2.2,2.2,0],mean='s'),'E 1.0 everywhere':dict(E=[1,1,1]),'E 2.2, two more starts':dict(E=[2.2,2.2,0]),'E 0, two more starts':dict(E=[0,0,0]),'E 2.2, 9 steps':dict(E=[2.2,2.2,0]),'E 2.2 mean s, two more starts':dict(E=[2.2,2.2,0],mean='s')}
print('variant | '+' | '.join(f'{RG[r]} {PN[b]}' for r in range(3) for b in range(3))+' | % <10 for 3-10 b,o,e | 99.5% point b, o, e')
Q={}
for nm,kw in V.items():
    kw=dict(kw); E=kw.pop('E'); o=np.full((len(w),3),np.nan); ck=dict(two='starts' in nm,it_=9 if '9 steps' in nm else 5)
    for f in range(5):
        t=fold==f; M=derive(z,best&~t,E,**kw); o[t]=np.stack(curv(z['y'][t],z['D'][t],M,z['P'][t],z['e'][t],**ck),1)
    Q[nm]=o; c=o[:,2]; i=permuon(z,w,c); r_=z['r'][i]; b_=z['b'][i]; a=(b_>=0)&(b_<3)
    print(nm,*['%.1f'%(100*(c[i][(r_==r)&(b_==b)]<10).mean()) for r in range(3) for b in range(3)],' '.join('%.1f'%(100*(c[i][(r_==r)&a]<10).mean()) for r in range(3)),' '.join('%.1f'%np.percentile(c[i][(r_==r)&a],99.5) for r in range(3)),sep=' | ')
print('\npT of the muon from its pair with the smallest expected error, chi2 < 10: muons, width of reco curvature/true - 1, bias, wrong charge')
for nm,o in Q.items():
    i=permuon(z,w&(o[:,2]<10),o[:,1]); L=[]
    for r in range(3):
        for b in range(4):
            s=i[(z['r'][i]==r)&(z['b'][i]==b)]; v=o[s,0]*z['pt'][s]*z['q'][s]; L.append('%d %.3f %+.3f %d'%(len(s),w68(v),np.median(v)-1,(v<0).sum()))
    print(nm,*L,sep=' | ')
np.savez(CE+'even_xval.npz',**{k.replace(' ','_').replace('/','-'):v for k,v in Q.items()})
