#!/bin/bash
# dup_choice.py on finished samples. usage: choice.sh <sample> ...
A=/ceph/users/yagil/muhlt/onemuonperl1-2026-12-26; H=$(dirname $(dirname $(readlink -f $0)))
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd $A/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh)
export CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for s in "$@"; do nice -n 19 python3 $H/code/dup_choice.py $s $A/out-modonly/$s/dup.root > $H/out/choice_$s.txt 2>&1 & done; wait
