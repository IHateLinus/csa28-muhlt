"""Chosen setup, chi2 cut 20 in the barrel (pairs below 10 GeV, |eta| cell 0-0.8), 10 elsewhere, against 10 everywhere. NOT CHECKED. usage: barrel20.py <processes>
A. Yagil, 16 Dec 2026, "agree w 20 in barrel." Counting and definitions of chi2_cut.py, not changed."""
import sys,csv,numpy as np; from multiprocessing import Pool
from chi2_cut import paths,count,O,reg,RG
V={'cut 10':(10,10),'barrel 20':(20,10)}
if __name__=='__main__':
    with Pool(int(sys.argv[1])) as P: Q=P.map(count,[(l,p,par,V) for l,p in paths() if l in('BsToMuMu','ZMM','MinBias') for par in(0,1)],chunksize=1)
    w=csv.writer(open(O+'barrel20.csv','w')); hd='half,segments,region,sample,muons,found cut 10,found barrel 20,gained,lost,fakes cut 10,fakes barrel 20'.split(','); w.writerow(hd); print(*hd,sep=' | ')
    for par,pn in((1,'odd'),(0,'even')):
        for form in('all','free'):
            B=[np.concatenate([o[v,form] for o in Q if o['lab']=='MinBias' and o['par']==par]) for v in V]
            for l in('BsToMuMu','ZMM'):
                R=[o for o in Q if o['lab']==l and o['par']==par]; M=np.concatenate([o['mu'] for o in R]); a,b=[np.concatenate([o[v,form]&(~o['track'] if form=='free' else True) for o in R]) for v in V]
                for g in range(-1,3):
                    h=(reg(M[:,1])==g)|(g<0); fk=[int((((reg(x[:,0])==g)|(g<0))&(x[:,2]==0)).sum()) for x in B]; row=[pn,form,RG[g] if g>=0 else 'all',l,int(h.sum()),int((a&h).sum()),int((b&h).sum()),int((b&~a&h).sum()),int((a&~b&h).sum()),*fk]; w.writerow(row); print(*row,sep=' | ')
    print('END ok')
