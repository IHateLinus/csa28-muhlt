"""Fit quality of HLT general tracks for WToMuNu (missing from sa-with-track-v1/trackfit). Reuses one() of 2026-12-17-sa-with-track/code/trackfit.py unchanged.
Also links the existing BsToMuMu, ZMM, MinBias trackfit files into out/trackfit so nol1.one() can read all four samples from one folder. usage: trackfit_w.py <processes>"""
import sys,os,glob; from multiprocessing import Pool; H=os.path.dirname(os.path.abspath(__file__)); O=H+'/../out/trackfit'
sys.path.insert(0,H+'/../../../io-match/2026-12-17-sa-with-track/code'); sys.path.insert(0,H+'/../../../io-match/2026-12-16-standalone-redesign/code')
from trackfit import one; import sa
if __name__=='__main__':
    for q in glob.glob('/ceph/users/yagil/muhlt/sa-with-track-v1/trackfit/*.npz'):
        d=O+'/'+os.path.basename(q)
        if not os.path.exists(d): os.symlink(q,d)
    B='/ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5/RelValWToMuNu_14TeV/GEN-SIM-DIGI-RAW/'; RAW={os.path.basename(p):p for p in glob.glob(B+'*/*/*.root')}
    J=[(RAW[os.path.basename(p)],f'{O}/WToMuNu__{os.path.basename(p)[:-5]}.npz') for l,p in sa.cc.paths() if l=='WToMuNu']
    with Pool(int(sys.argv[1])) as P: n=P.map(one,J,chunksize=1)
    print('files',len(n),'tracks',sum(n),'END ok')
