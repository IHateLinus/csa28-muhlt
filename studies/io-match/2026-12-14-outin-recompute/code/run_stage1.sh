#!/bin/bash
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd /ceph/users/yagil/muhlt/v13/CMSSW_20_1_0_pre5/src; eval $(scramv1 runtime -sh)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cd /home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-14-outin-recompute/out
python3 /home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-14-outin-recompute/code/make_tables.py /home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-14-seeded-io-postfix/out/run-20261214-1656/file_list.txt /home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-14-seeded-io-postfix/out/cuts-for-recompute/cuts.csv /home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-14-outin-recompute/out
