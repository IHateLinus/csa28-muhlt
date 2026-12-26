#!/bin/bash
# seed_legs.py on one 23 Dec sample, 1 thread. usage: run_seed.sh <sample>
H=$(dirname $(dirname $(readlink -f $0)))
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/onemuonperl1-2026-12-26/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh)
export CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
nice -n 19 python3 $H/code/seed_legs.py $1 $(ls /ceph/users/yagil/hltmenu/muon-default-2026-12-23-v1/run/ours-fixL1_$1/out*.root) > $H/out/seed_$1.txt 2>&1; echo "rc $?" >> $H/out/seed_$1.txt
