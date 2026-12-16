"""One or two stations, by region and pT of the track. Even events (derive) and odd (test). NOT CHECKED. usage: rule_pt.py"""
import os,pandas as pd,numpy as np; O=os.path.dirname(os.path.abspath(__file__))+'/../out/'; PN=['3-4','4-5','5-10','>10']; pb=lambda x:pd.cut(x,[3,4,5,10,1e9],labels=PN,right=False)
for par,d in (('EVEN',O+'even/'),('ODD',O)):
    m=pd.read_csv(d+'muons.csv',keep_default_na=False); o=pd.read_csv(d+'objects.csv',keep_default_na=False); m=m[m['sample']=='BsToMuMu']; q=o[(o.chain=='ours')&(o.real==0)].copy(); q['b']=pb(q.pt); R=o[(o.chain=='release')&(o.real==0)].copy(); R['b']=pb(R.pt)
    e1=(m.ntrk>0)&(m.ours_nst>=1)&(m.l1_dr<.025); tp=pd.to_numeric(m.trk_pt,errors='coerce'); ad=e1&(m.ours==0); tb=pb(tp)
    print('\n',par,'true muons',len(m),'two stations everywhere',m.ours.sum(),'fakes',(q.nst>=2).sum(),'| release',m.release.sum(),len(R))
    print('region  track pT  muons added  fakes added  fakes with two stations  release fakes')
    for g in ['barrel','overlap','endcap']:
        for b in PN: print('%-8s %-5s %5d %5d %5d %5d'%(g,b,(ad&(m.region==g)&(tb==b)).sum(),((q.region==g)&(q.b==b)&(q.nst==1)).sum(),((q.region==g)&(q.b==b)&(q.nst>=2)).sum(),((R.region==g)&(R.b==b)).sum()))
    for nm,reg,hi in (('one station, barrel+overlap, all pT',['barrel','overlap'],1e9),('one station, barrel+overlap, pT<5',['barrel','overlap'],5),('one station, barrel+overlap, pT<10',['barrel','overlap'],10),('one station, everywhere, pT<5',['barrel','overlap','endcap'],5),('one station, barrel, pT<5',['barrel'],5)):
        n=(m.ours==1)|(ad&m.region.isin(reg)&(tp<hi)); k=(q.nst>=2)|((q.nst==1)&q.region.isin(reg)&(q.pt<hi)); print('%-40s muons %d fakes %d'%(nm,n.sum(),k.sum()))
print('END ok')
