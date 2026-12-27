#!/bin/bash
# usage: run.sh dumps | run.sh <ttbar4|zmm> <one: 0|1> <events> <threads>. Area demo-int (muhlt library ffb6fe4), read only
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/hltmenu/demo-int/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh)
export CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
C=/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-26-dupswitch/code; A=/ceph/users/yagil/muhlt/dupswitch-2026-12-26
if [ $1 = dumps ]; then mkdir -p $A/dumps; for x in "base unset" "patched unset" "patched 0" "patched 1"; do set -- $x; nice -n 19 python3 -B $C/dup_cfg.py ver=$1 one=$2 dump=$A/dumps/$1_$2.py variant=S7 > $A/dumps/$1_$2.log 2>&1 & done; wait; exit; fi
O=$A/$1-one$2; mkdir -p $O; cd $O; echo "START $(date) $*"
nice -n 19 /usr/bin/time -v cmsRun $C/dup_cfg.py ver=patched one=$2 variant=S7 threads=$4 maxEvents=$3 inputFiles_load=/home/users/yagil/csa28/hltmenu/muon-settings-2026-12-26/$1.txt outDir=.; rc=$?; echo "END $(date) rc $rc"
