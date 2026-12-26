#!/bin/bash
# one 1-thread module-only job. usage: run_modonly.sh <tag> <input root> [process] [maxEvents]
A=/ceph/users/yagil/muhlt/onemuonperl1-2026-12-26; O=$A/out-modonly/$1; mkdir -p $O
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd $A/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh); cd $O
export CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
echo "START $(date) $*"
/usr/bin/time -v nice -n 19 cmsRun /home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-26-duplicates/code/modonly_cfg.py inputFiles=file:$2 proc=${3:-HLTX} maxEvents=${4:--1} rootOut=dup.root
rc=$?; echo "END $(date) rc $rc"
