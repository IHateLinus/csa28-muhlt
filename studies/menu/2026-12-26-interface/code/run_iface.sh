#!/bin/bash
# one 1-thread CPU job of iface_cfg.py. usage: run_iface.sh <sample> <outdir name> [extra arguments]
A=/ceph/users/yagil/muhlt/iface-2026-12-26; S=$1; O=$A/$2/$1; shift 2; mkdir -p $O
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd $A/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh); cd $O
export CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
F=$(ls /ceph/users/yagil/hltmenu/muon-default-2026-12-23-v1/run/ours-fixL1_$S/out*.root)
echo "START $(date) $S $*"; nice -n 19 cmsRun /home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-26-interface/code/iface_cfg.py inputFiles=file:$F mode=all rootOut=legs.root "$@"; rc=$?; echo "END $(date) rc $rc"
