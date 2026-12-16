"""As compare_even.py for the correction with the energy loss per station. 5 folds, even events. NOT CHECKED."""
from model2 import *
z,best=loadbest(); w=z['window']==1; fold=(np.random.default_rng(5).permutation(int(z['muon'].max())+1)%5)[z['muon'].astype(int)]
S0=[0]*9; S1=[2.2,2.7,2.9,3.8,2.5,2.5,2.5,2.5,2.5]; X3=(0.,-.28,.28)
V={'stored method, refitted':dict(E=S0),'same, 3 starts':dict(E=S0,st=X3),'2.2 for all':dict(E=[2.2]*9),'per station':dict(E=S1),'per station, 3 starts':dict(E=S1,st=X3),'per station, no removal, 3 starts':dict(E=S1,st=X3,trunc=False)}
print('variant | '+' | '.join(f'{RG[r]} {PN[b]}' for r in range(3) for b in range(3))+' | % <10 for 3-10 b,o,e | 99.5% point b, o, e, and 68% range b, o'); Q={}; rng=np.random.default_rng(1)
for nm,kw in V.items():
    o=np.full((len(w),3),np.nan)
    for f in range(5): t=fold==f; M=derive2(z,best&~t,kw['E'],trunc=kw.get('trunc',True)); o[t]=np.stack(curv2(z['y'][t],z['D'][t],M,z['P'][t],z['e'][t],starts=kw.get('st',(0.,))),1)
    Q[nm]=o; c=o[:,2]; i=permuon(z,w,c); r_=z['r'][i]; b_=z['b'][i]; a=(b_>=0)&(b_<3); bt=[]
    for r in(0,1): x=c[i][(r_==r)&a]; bt.append('%.0f-%.0f'%tuple(np.percentile([np.percentile(rng.choice(x,len(x)),99.5) for _ in range(300)],[16,84])))
    print(nm,*['%.1f'%(100*(c[i][(r_==r)&(b_==b)]<10).mean()) for r in range(3) for b in range(3)],' '.join('%.1f'%(100*(c[i][(r_==r)&a]<10).mean()) for r in range(3)),' '.join('%.1f'%np.percentile(c[i][(r_==r)&a],99.5) for r in range(3)),*bt,sep=' | ')
print('\npT from the pair with the smallest expected error, chi2 < 10: muons, width, bias, wrong charge')
for nm,o in Q.items():
    i=permuon(z,w&(o[:,2]<10),o[:,1]); L=[]
    for r in range(3):
        for b in range(4): s=i[(z['r'][i]==r)&(z['b'][i]==b)]; v=o[s,0]*z['pt'][s]*z['q'][s]; L.append('%d %.3f %+.3f %d'%(len(s),w68(v),np.median(v)-1,(v<0).sum()))
    print(nm,*L,sep=' | ')
# what is left
o=Q['per station, 3 starts']; i=permuon(z,w,o[:,2]); bad=i[(o[i,2]>10)&(z['b'][i]>=0)&(z['b'][i]<3)]; print('\nmuons still above 10, per station, 3 starts: region, pT, eta, pair, chi2, own hits a b, phi hits a b, chi2 today')
for x in bad[np.lexsort((z['pt'][bad],z['r'][bad]))]: print(RG[z['r'][x]],'%.2f %.2f'%(z['pt'][x],z['eta'][x]),pn(z['P'][x]),'%.1f'%o[x,2],'%.2f %.2f'%(z['own_a'][x],z['own_b'][x]),z['nphi_a'][x],z['nphi_b'][x],'%.1f'%z['chi2'][x])
# pulls with the corrected errors at the true pT, tables without the muon
print('\npulls with corrected errors: median b_a b_b dphi, width b_a b_b dphi; all 3 numbers chi2 at true pT: % above 12.8 (0.5% expected)')
for nm,E in(('today',S0),('per station',S1)):
    p_=np.full((len(w),3),np.nan); x2=np.full(len(w),np.nan)
    for f in range(5): t=np.where(fold==f)[0]; M=derive2(z,best&(fold!=f),E); p,e=z['P'][t],z['e'][t]; u=1/z['pt'][t]; V_=cov(z['D'][t],M['C1'][p,e],u,M['E'][p,e]); r=(z['y'][t]-F(M['A'][p,e],z['q'][t]*u))*z['q'][t,None]; p_[t]=r/np.sqrt(np.einsum('nii->ni',V_)); x2[t]=np.einsum('ni,nij,nj->n',r,np.linalg.inv(V_),r)
    for r in range(3):
        for b in range(4): h=w&best&(z['r']==r)&(z['b']==b); print(nm,RG[r],PN[b],h.sum(),*['%.2f'%v for v in np.median(p_[h],0)],*['%.2f'%w68(p_[h,c]) for c in range(3)],'%.1f%%'%(100*(x2[h]>12.8).mean()),sep=' | ')
