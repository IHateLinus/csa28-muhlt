"""Fit quality of HLT general tracks for Upsilon1S (missing from sa-with-track-v1/trackfit). Reuses one() of 2026-12-17-sa-with-track/code/trackfit.py unchanged,
as code/trackfit_w.py of 2026-12-17-bdt did for WToMuNu. Also links the BsToMuMu, ZMM, MinBias, WToMuNu trackfit files of 2026-12-17-bdt/out/trackfit into out/trackfit
so nol1.one() reads all five samples from one folder. Columns lumi evt pt eta phi chi2 ndof hits lost pixel dxy dxyerr qoverp_err. usage: trackfit_ups.py <processes>"""
import sys,os,glob; from multiprocessing import Pool; H=os.path.dirname(os.path.abspath(__file__)); O=H+'/../out/trackfit'
sys.path.insert(0,H+'/../../../io-match/2026-12-17-sa-with-track/code'); sys.path.insert(0,H+'/../../../io-match/2026-12-16-standalone-redesign/code')
from trackfit import one; import sa
if __name__=='__main__':
    for q in glob.glob(H+'/../../2026-12-17-bdt/out/trackfit/*.npz'):
        d=O+'/'+os.path.basename(q)
        if not os.path.exists(d): os.symlink(os.path.realpath(q),d)
    B='/ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5/RelValUpsilon1SToMuMu_14/GEN-SIM-DIGI-RAW/'; RAW={os.path.basename(p):p for p in glob.glob(B+'*/*/*.root')}
    J=[(RAW[os.path.basename(p)],f'{O}/Upsilon1S__{os.path.basename(p)[:-5]}.npz') for l,p in sa.cc.paths() if l=='Upsilon1S']
    with Pool(int(sys.argv[1])) as P: n=P.map(one,J,chunksize=1)
    print('files',len(n),'tracks',sum(n),'END ok')
