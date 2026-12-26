#!/bin/bash
# one 1-thread CPU job of legs_cfg.py with mode=seed. usage: run_seedfilter.sh <sample>
A=/ceph/users/yagil/muhlt/l1seed-2026-12-26; O=$A/out/$1; H=$(dirname $(readlink -f $0)); mkdir -p $O
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd $A/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh); cd $O
export CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
F=$(ls /ceph/users/yagil/hltmenu/muon-default-2026-12-23-v1/run/ours-fixL1_$1/out*.root)
echo "START $(date) $1"; /usr/bin/time -v nice -n 19 cmsRun $H/legs_cfg.py inputFiles=file:$F mode=seed rootOut=legs.root maxEvents=${2:--1}; rc=$?; echo "END $(date) rc $rc"
