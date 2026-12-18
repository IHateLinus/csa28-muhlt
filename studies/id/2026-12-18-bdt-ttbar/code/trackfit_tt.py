"""Fit quality of HLT general tracks for TTbar (RelValTTbar_14TeV, not in sa.cc.paths()). Reuses one() of 2026-12-17-sa-with-track/code/trackfit.py unchanged,
as trackfit_ups.py of 2026-12-17-bdt-quality did for Upsilon1S. Also links the trackfit files of the five samples of 2026-12-17-bdt-quality/out/trackfit
into out/trackfit, so build.py reads all six samples from one folder. Columns lumi evt pt eta phi chi2 ndof hits lost pixel dxy dxyerr qoverp_err.
usage: trackfit_tt.py <processes> [pilot]"""
import sys,os,glob; from multiprocessing import Pool; H=os.path.dirname(os.path.abspath(__file__)); O=os.path.abspath(H+'/../out/trackfit')
sys.path.insert(0,H+'/../../../io-match/2026-12-17-sa-with-track/code')
from trackfit import one
NT='/ceph/users/yagil/muhlt/probe-v15-prod-v1/RelValTTbar_14TeV/'; RAWD='/ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5/RelValTTbar_14TeV/GEN-SIM-DIGI-RAW/'
if __name__=='__main__':
    for q in glob.glob(H+'/../../2026-12-17-bdt-quality/out/trackfit/*.npz'):
        d=O+'/'+os.path.basename(q)
        if not os.path.exists(d): os.symlink(os.path.realpath(q),d)
    RAW={os.path.basename(p):p for p in glob.glob(RAWD+'*/*/*.root')}
    J=[(RAW[os.path.basename(p)],f'{O}/TTbar__{os.path.basename(p)[:-5]}.npz') for p in sorted(glob.glob(NT+'*.root'))]
    J=[j for j in J if not os.path.exists(j[1])]
    if len(sys.argv)>2: J=J[:1]
    print('files to do',len(J),flush=True)
    with Pool(int(sys.argv[1])) as P: n=P.map(one,J,chunksize=1)
    print('files',len(n),'tracks',sum(n),'END ok')
