#!/bin/bash
# legs_compare.py on finished samples, one process each
A=/ceph/users/yagil/muhlt/l1seed-2026-12-26; H=$(dirname $(dirname $(readlink -f $0)))
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd $A/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh)
export CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for s in "$@"; do nice -n 19 python3 $H/code/legs_compare.py $s $A/out/$s/legs.root > $H/out/seedfilter_$s.txt 2>&1 & done; wait
