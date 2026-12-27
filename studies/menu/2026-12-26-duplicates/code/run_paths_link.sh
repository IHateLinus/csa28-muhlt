#!/bin/bash
# one 1-thread CPU job of legs_cfg.py with mode=$2. usage: run_paths_link.sh <sample> <all or dup>
A=/ceph/users/yagil/muhlt/duplink-2026-12-26; O=$A/out-$2/$1; H=/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-26-l1legs/code; mkdir -p $O
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd $A/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh); cd $O
export CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
F=$(ls /ceph/users/yagil/hltmenu/muon-default-2026-12-23-v1/run/ours-fixL1_$1/out*.root)
echo "START $(date) $1 $2"; /usr/bin/time -v nice -n 19 cmsRun $H/legs_cfg.py inputFiles=file:$F mode=$2 rootOut=legs.root maxEvents=-1; rc=$?; echo "END $(date) rc $rc"
