from model import *
z,best=loadbest(); M=derive(z,best,[0,0,0]); d=np.abs(M['C1']-T['C1']).max((2,3))/np.abs(T['C1']).max((2,3)); N=np.zeros_like(T['N']); np.add.at(N,(z['P'][best],z['e'][best]),1)
print('max rel C1',np.nanmax(d),'cells',np.isfinite(d).sum(),'over 1e-4',(d>1e-4).sum()); x=np.argwhere(d>1e-4)[:12]
for p,e in x: print(pn(p),e,d[p,e],N[p,e],T['N'][p,e])
c=np.isfinite(d); print('counts equal',(N[c]==T['N'][c]).mean(),'sum',N[c].sum(),T['N'][c].sum())
