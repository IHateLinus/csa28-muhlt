#!/bin/bash
# clamp-test: dump both rerun EDM files, then compare. usage: run_dump_compare.sh
cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src && source /cvmfs/cms.cern.ch/cmsset_default.sh && eval `scramv1 runtime -sh`
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
C=/home/users/yagil/csa28/exchange/muhlt/studies/sa-match/2026-12-13-barrel-eta/clamp-test
O=/ceph/users/yagil/muhlt/ktheta-clamp-test
date
for v in released clamped; do python3 $C/dump_clamp.py $C $v $O/$v-sm10-500.root & done
wait
python3 $C/compare_clamp.py $C $C
echo "END rc=$?"
date
