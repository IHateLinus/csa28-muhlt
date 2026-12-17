"""does the L1 trigger (gt_*) decide where A has rows? which seed or OR of seeds contains all A events?"""
from lib2 import *
import uproot,collections
def near(a,b): return (dR(a[:,1],a[:,2],b[:,1],b[:,2])<0.05).any(1) if len(a) and len(b) else np.zeros(len(a),bool)
def real(e,x):
    t=e['tp'];p=e['pu']; return near(x,t[t[:,0]>2])|near(x,p[(p[:,0]>2)&(p[:,3]==0)])
G={}
for l in open(W+'inputs/files.txt'):
    s,f=l.split(); a=uproot.open(f)['probe/t'].arrays(['run','lumi','evt','gt_name','gt_pass'],library='np')
    for i in range(len(a['evt'])): G[s,int(a['run'][i]),int(a['lumi'][i]),int(a['evt'][i])]=dict(zip([str(x) for x in a['gt_name'][i]],[int(x) for x in a['gt_pass'][i]]))
names=list(next(iter(G.values()))); print('seeds',len(names),[n for n in names if 'Mu' in n])
EV={s:load(s)[0] for s in SAMP}
for s in SAMP:
    o=[e for e in EV[s] if e['odd']]; A=np.array([e['nA']>0 for e in o]); M=np.array([len(e['M1'])>0 for e in o]); P=np.array([[G[(s,)+e['key']][n] for n in names] for e in o])>0
    mu=np.array(['Mu' in n for n in names]); orr=P.any(1); om=P[:,mu].any(1)
    print('==',s,'odd',len(o),'A row',A.sum(),'| any seed',orr.sum(),'A row among them',(A&orr).sum(),'A row without any seed',(A&~orr).sum(),'| any Mu seed',om.sum(),'A row among',(A&om).sum(),'A row without',(A&~om).sum(),'M1 without Mu seed',(M&~om).sum(),'of them A row',(M&~om&A).sum())
    for i in np.where(mu)[0]: print('   ',names[i],'pass',P[:,i].sum(),'A row | pass',(A&P[:,i]).sum(),'A row | fail',(A&~P[:,i]).sum(),'; M1 events fail',(M&~P[:,i]).sum(),'of them A row',(M&~P[:,i]&A).sum())
