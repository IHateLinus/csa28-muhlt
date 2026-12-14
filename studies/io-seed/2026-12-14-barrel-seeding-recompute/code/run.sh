#!/bin/bash
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src; eval $(scramv1 runtime -sh)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
R=/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-14-barrel-seeding-recompute
python3 $R/code/recompute.py /home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-14-barrel-seeding/out/per_muon.csv.gz $R/out
