#!/bin/bash
# MinBias extras, 13 Dec 2026 19:00 PT: our code (compare_ab_v1.py build, sample minbias) and the independent recomputer's code (copy, samples ttbar and minbias).
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src; eval `scramv1 runtime -sh`
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
O=/home/users/yagil/csa28/exchange/muhlt/studies/compare-ab/2026-12-13-v1-minbias
C=/home/users/yagil/csa28/exchange/muhlt/code/analysis
COMPARE_AB_SAMPLES=minbias nice -n 19 python3 $C/compare_ab_v1.py build $O > $O/build.log 2>&1
nice -n 19 python3 $C/recompute_ab_minbias.py > $O/check-recompute/run.log 2>&1
echo done
