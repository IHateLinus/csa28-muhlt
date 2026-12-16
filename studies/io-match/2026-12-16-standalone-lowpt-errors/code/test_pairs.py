"""Odd events, frozen tables (from even events): smallest chi2 of the muon, pulls, pT width and charge. Definitions of derive() in chi2_cut.py and of compare_even2.py. NOT CHECKED. usage: test_pairs.py <pairs.npz>"""
from model2 import *
z=load(sys.argv[1]); ok=z['old_cell']==1; best=best_segments(z)[ok]; z={k:v[ok] for k,v in z.items()}; w=z['window']==1; X3=(0.,-.28,.28); rng=np.random.default_rng(1); P,e=z['P'],z['e']
tb=lambda n:dict(np.load(CE+f'table_{n}.npz')); MC=tb('corr_3_starts'); M0=tb('stored'); M0['C1']=T['C1']; M0['A']=T['A']
R={'today':np.stack(curv2(z['y'],z['D'],M0,P,e),1),'today, 3 starts':np.stack(curv2(z['y'],z['D'],M0,P,e,starts=X3),1),'corrected, 3 starts':np.stack(curv2(z['y'],z['D'],MC,P,e,starts=X3),1)}
print('today equals stored chi2, max diff',np.abs(R['today'][:,2]-z['chi2'])[w].max()); print('setup | region | muons | % below 10: 3-4, 4-5, 5-10, 3-10 (+- binomial) | q99, q99.5 (68% range) | 1/pT 3-10: width +- boot, bias, wrong charge')
for nm,o in R.items():
    c=o[:,2]; i=permuon(z,w,c); cut=np.full(len(w),10.); j=permuon(z,w&(c<cut),o[:,1])
    for r in range(3):
        a=(z['r'][i]==r)&(z['b'][i]>=0)&(z['b'][i]<3); x=c[i][a]; n=len(x); p=(x<10).mean(); bt=np.percentile([np.percentile(rng.choice(x,n),99.5) for _ in range(300)],[16,84]); s=j[(z['r'][j]==r)&(z['b'][j]>=0)&(z['b'][j]<3)]; v=o[s,0]*z['pt'][s]*z['q'][s]
        print(nm,RG[r],n,*['%.1f'%(100*(c[i][a&(z['b'][i]==b)]<10).mean()) for b in range(3)],'%.1f+-%.1f'%(100*p,100*np.sqrt(p*(1-p)/n)),'%.1f %.1f (%.0f-%.0f)'%(*np.percentile(x,[99,99.5]),*bt),'%.3f+-%.3f %+.3f %d of %d'%(w68(v),np.std([w68(rng.choice(v,len(v))) for _ in range(200)]),np.median(v)-1,(v<0).sum(),len(v)),sep=' | ')
print('\npulls at the true pT, pairs of the best segments in the windows: bias b_a b_b dphi | width b_a b_b dphi (+- muon bootstrap of b_b) | muons')
for nm,M in(('today',M0),('corrected',MC)):
    u=1/z['pt']; V=cov(z['D'],M['C1'][P,e],u,M['E'][P,e]); q=(z['y']-F(M['A'][P,e],z['q']*u))*z['q'][:,None]/np.sqrt(np.einsum('nii->ni',V))
    for r in range(3):
        for b in range(4):
            h=np.where(w&best&(z['r']==r)&(z['b']==b))[0]; um,g=np.unique(z['muon'][h],return_inverse=True); L=[h[g==k] for k in range(len(um))]; bs=np.std([w68(q[np.concatenate([L[k] for k in rng.integers(0,len(L),len(L))]),1]) for _ in range(60)]); print(nm,RG[r],PN[b],*['%+.2f'%v for v in np.median(q[h],0)],'|',*['%.2f'%w68(q[h,c]) for c in range(3)],'+-%.2f'%bs,'|',len(um))
