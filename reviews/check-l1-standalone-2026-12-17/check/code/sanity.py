"""Duplicates, gating and alternative readings."""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from load import *
from collections import Counter
for s in ['BsToMuMu','ZMM','MinBias']:
    ev=read(s); c=Counter(); junk=Counter()
    for e in ev.values():
        M,cd=build(e,junk); M0,_=build(e,junk,l1=False); tp,pu,T=e['tp'],e['pumu'],e['trk']
        L=(e['l1tkfix']['pt']>=3.5).any(); SA=len(e['l1sa']['eta'])>0
        c['events with l1tkfix>=3.5']+=L; c['events with any l1sa']+=SA
        for m in('M1','M3'):
            n=len(M[m]['pt']); c[m+' muons']+=n; c[m+' in events with l1tkfix>=3.5']+=n*L; c[m+' in events with any l1sa']+=n*SA
            for i in range(n):
                c[m+' with l1tkfix>=3.5 within 0.2']+=bool(((e['l1tkfix']['pt']>=3.5)&(dr(M[m]['eta'][i:i+1],M[m]['phi'][i:i+1],e['l1tkfix']['eta'],e['l1tkfix']['phi'])[0]<.2)).any())
        for m in('M1','M3','M4'):
            d=dr(M[m]['eta'],M[m]['phi'],M[m]['eta'],M[m]['phi']); n=len(d)
            c[m+' pairs dR<0.05']+=int((np.triu(d<.05,1)).sum()); c[m+' pairs dR<0.2']+=int((np.triu(d<.2,1)).sum())
        add=np.where(M['M4']['cand']>=0)[0]; tr=[cd[int(M['M4']['cand'][i])]['trk'] for i in add]; tr=[x for x in tr if x>=0]
        c['additions']+=len(add); c['additions sharing one track (extra copies)']+=len(tr)-len(set(tr)); c['used cand with >1 track in window']+=sum(x['use'] and x['ntrk']>1 for x in cd)
        if len(M['M3']['pt']) and len(add):
            d=dr(M['M4']['eta'][add],M['M4']['phi'][add],M['M3']['eta'],M['M3']['phi']).min(1); c['additions within 0.05 of an M3 muon']+=int((d<.05).sum()); c['additions within 0.2 of an M3 muon']+=int((d<.2).sum())
        if s!='MinBias':
            t=(tp['pt']>3)&(np.abs(tp['eta'])<2.4)&(np.hypot(tp['vx'],tp['vy'])<1); te,tf=tp['eta'][t],tp['phi'][t]; c['true']+=len(te)
            F=lambda o,r=None:(dr(te,tf,o['eta'],o['phi'])<(o['rad'] if r is None else r)).any(1)
            f3,f4=F(M['M3']),F(M['M4']); c['M4 found']+=f4.sum(); c['M4 found, all S without L1 match']+=F(M0['M4']).sum(); c['M4 found, 0.05 for every object']+=F(M['M4'],.05).sum()
            c0=[x for x in cd if x['use']]; near=dr(te,tf,[x['eta'] for x in c0],[x['phi0'] for x in c0])<.2
            w=np.array([x['trk']>=0 for x in c0],bool); c['not found, used cand within 0.2 but has other track']+=int((~f4&(near&w).any(1)).sum())
            g=(tp['pt'][t][:,None]<0); c['M3 found in events with l1tkfix>=3.5']+=f3.sum()*L; c['M4 found in events with l1tkfix>=3.5']+=f4.sum()*L
            for m in('M1','M3','M4'): c[m+' true muons matched by >1 object']+=int(((dr(te,tf,M[m]['eta'],M[m]['phi'])<M[m]['rad']).sum(1)>1).sum())
        else:
            a=tp['pt']>2;b=(pu['pt']>2)&(pu['bx']==0);G=(np.r_[tp['eta'][a],pu['eta'][b]],np.r_[tp['phi'][a],pu['phi'][b]])
            a1=np.ones(len(tp['pt']),bool); b1=pu['bx']==0; G1=(np.r_[tp['eta'],pu['eta'][b1]],np.r_[tp['phi'],pu['phi'][b1]]); GO=(pu['eta'][~b1],pu['phi'][~b1])
            c['pumu min pt x1000']=min(c.get('pumu min pt x1000',10**9),int(1000*pu['pt'].min()) if len(pu['pt']) else 10**9)
            for nm,o in (('M1',M['M1']),('M3',M['M3']),('M4',M['M4']),('M4 no L1 match',M0['M4'])):
                if not len(o['pt']): continue
                D_=dr(o['eta'],o['phi'],*G); r=(D_<o['rad'][:,None]); real=r.any(1); c[nm+' real']+=real.sum(); c[nm+' fake']+=(~real).sum()
                c[nm+' fake, 0.05 for every object']+=(~(D_<.05).any(1)).sum(); c[nm+' true muons matched by >1 object']+=int((r.sum(0)>1).sum())
                c[nm+' fakes near any-pT bx0 muon']+=(~real&(dr(o['eta'],o['phi'],*G1)<o['rad'][:,None]).any(1)).sum(); c[nm+' fakes near other-bx muon']+=(~real&(dr(o['eta'],o['phi'],*GO)<o['rad'][:,None]).any(1)).sum()
                if nm in('M1','M3','M4'): c[nm+' fakes in events with l1tkfix>=3.5']+=(~real).sum()*L
    for k,v in c.items(): print('  ',k,int(v))
