#!/bin/bash
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/v14/CMSSW_20_1_0_pre5/src; eval $(scramv1 runtime -sh)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= PYTHONDONTWRITEBYTECODE=1
cd /home/users/yagil/csa28/exchange/muhlt/reviews/audit-2026-12-15/numbers
O=/ceph/users/yagil/muhlt/audit-2026-12-15/numbers
python3 code/a_extract.py 13 $O/v13 && python3 code/a_extract.py 14 $O/v14; echo "RUN END rc=$?"
