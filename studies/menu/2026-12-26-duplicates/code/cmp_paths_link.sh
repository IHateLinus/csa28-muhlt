#!/bin/bash
# legs_compare.py on finished samples, one process each
A=/ceph/users/yagil/muhlt/duplink-2026-12-26; H=/home/users/yagil/csa28/exchange/muhlt/studies/menu; m=$1; shift
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd $A/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh)
export CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for s in "$@"; do nice -n 19 python3 $H/2026-12-26-l1legs/code/legs_compare.py $s $A/out-$m/$s/legs.root > $H/2026-12-26-duplicates/out/paths_${m}_$s.txt 2>&1 & done; wait
