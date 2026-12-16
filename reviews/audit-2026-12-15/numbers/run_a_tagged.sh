#!/bin/bash
# stage 2: same extraction on v13 with their cut table chosen for tagged (L1-seeded) tracks
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/v14/CMSSW_20_1_0_pre5/src; eval $(scramv1 runtime -sh)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= PYTHONDONTWRITEBYTECODE=1
cd /home/users/yagil/csa28/exchange/muhlt/reviews/audit-2026-12-15/numbers
export AUDIT_CUTS=/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-15-pull-direction-scan/recompute-blind/out/cuts_T_f0.99_tagged.csv
O=/ceph/users/yagil/muhlt/audit-2026-12-15/numbers/tagged
python3 code/a_extract.py 13 $O/v13; echo "RUN END rc=$?"
