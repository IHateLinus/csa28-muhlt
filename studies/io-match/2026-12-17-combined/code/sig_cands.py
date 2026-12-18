"""Displaced candidates in BsToMuMu and ZMM, as mb_cands.py of 2026-12-17-kalman-on-ours does for MinBias. usage: sig_cands.py <processes> <lists per sample>
Writes /ceph/users/yagil/muhlt/combined-v1/sig/<sample>-<i>.txt and -files.txt for the Kalman fit (runsig.sh), and <sample>.npz."""
import sys,os,glob; H0=os.path.dirname(os.path.abspath(__file__)); NP,NL=int(sys.argv[1]),int(sys.argv[2]); sys.argv=['x']; sys.path.insert(0,H0+'/../../2026-12-17-kalman-on-ours/code')
import mb_cands as MB; from multiprocessing import Pool; import numpy as np
O='/ceph/users/yagil/muhlt/combined-v1/sig/'; os.makedirs(O,exist_ok=True); RAW={os.path.basename(x):x for s in('RelValBsToMuMu_14TeV','RelValZMM_14') for x in glob.glob(f'/ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5/{s}/**/*.root',recursive=True)}
if __name__=='__main__':
    for lab in('BsToMuMu','ZMM'):
        P_=[p for l,p in MB.cc.paths() if l==lab]
        with Pool(NP) as P: Q=P.map(MB.one,P_,chunksize=1)
        np.savez_compressed(f'{O}{lab}.npz',T=np.concatenate([q[1] for q in Q]),ev=np.concatenate([q[3] for q in Q]))
        for i in range(NL): open(f'{O}{lab}-{i}.txt','w').write('\n'.join(l for q in Q[i::NL] for l in q[2])+'\n'); open(f'{O}{lab}-{i}-files.txt','w').write('\n'.join(RAW[q[0]] for q in Q[i::NL])+'\n')
        print(lab,'files',len(Q),'events',sum(len(q[3]) for q in Q),'candidates',sum(len(q[1]) for q in Q))
    print('END ok')
