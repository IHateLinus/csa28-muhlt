"""The 312 muons with a good track and no fixed L1 match: do software steps without L1 find them, and is there another L1 muon in the event? Odd events. NOT CHECKED.
Second leg = a muon without L1 match, in an event that has at least one of our tracks matched to the fixed L1. Station rule = one in barrel and overlap, two in the endcap. usage: nol1_recovery.py"""
import sys,os; RO=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,RO+'/../../2026-12-16-standalone-redesign/code')
from ana import *
B,M=[load('odd',s) for s in('BsToMuMu','MinBias')]
def tr(C,rule,l1): t=C['trk']; k=((t[:,5]>0) if rule=='station' else (t[:,4]>=2))&(t[:,3]>3); return t[k&(t[:,7]>0)] if l1 else t[k]
mu=B['mu']; S=tr(B,'station',True); N=tr(B,'station',False); T2=tr(B,'two',False); F=hit(mu,S,.05); L=hit(mu,N,.05)&~F&(mu[:,6]>0); x=cand(B,'sup_free1',5); x=x[hit(x,B['l1'],.2)]; L&=~hit(mu,x,.2)
print('good track, no L1 match, missed',L.sum()); sa=cand(B,'sup_all',3)
print('found by tracks + segments without L1, station rule',(L&hit(mu,N,.05)).sum(),'| two stations',(L&hit(mu,T2,.05)).sum(),'| by our standalone from all segments, pT > 3, no L1',(L&hit(mu,sa,.2)).sum())
ev=mu[:,0].astype(int); has=np.zeros(B['n'],bool); has[S[:,0].astype(int)]=True; tm=np.zeros(B['n'],int); np.add.at(tm,ev[F],1); print('events with another muon of ours matched to L1: any object',(L&has[ev]).sum(),'| a true muon',(L&(tm[ev]>0)).sum(),'of',L.sum())
two=np.bincount(ev,minlength=B['n'])==2; full=lambda f:int((np.bincount(ev[f],minlength=B['n'])[two]==2).sum()); f2=hit(mu,T2,.05); l1ev=tm[ev]>0
print('BsToMuMu events with exactly two true muons',two.sum(),'both found: both with L1',full(F),'| one L1, other station rule',full(F|(L|hit(mu,N,.05))&l1ev),'| one L1, other two stations',full(F|f2&l1ev))
R=M['real']
for rule in('station','two'):
    s=tr(M,'station',True); n=tr(M,rule,False); n=n[n[:,7]<=0]; h=np.zeros(M['n'],bool); h[s[:,0].astype(int)]=True; e=n[:,0].astype(int); k=h[e]; fk=~hit(n,R,.05); nb=np.bincount(s[:,0].astype(int),minlength=M['n'])
    print('MinBias',M['n'],'events, with an L1 matched muon of ours',h.sum(),'| with two or more',(nb>=2).sum(),'| second leg',rule,': extra muons without L1 in those events',k.sum(),'fake',(k&fk).sum(),'| events with two or more then',((nb+np.bincount(e,minlength=M['n']))[h]>=2).sum(),'| all without L1',len(n),'fake',fk.sum())
print('END ok')
