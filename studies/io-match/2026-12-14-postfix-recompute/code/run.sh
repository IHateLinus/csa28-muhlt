#!/bin/bash
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd /ceph/users/yagil/muhlt/v13/CMSSW_20_1_0_pre5/src; eval $(scramv1 runtime -sh)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
D=/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-14-postfix-recompute
python3 $D/code/extract.py $D/out/file_list.txt $D/out/cuts.csv $D/out
