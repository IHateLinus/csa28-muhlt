#!/bin/bash
# usage: run_pf.sh <base|patched> <ttbar4|zmm> <events> <threads> [output suffix] [allpaths]
source /home/users/yagil/csa28/hltmenu/rates-2026-12-26/env.sh; export CUDA_VISIBLE_DEVICES= PYTHONDONTWRITEBYTECODE=1
O=/ceph/users/yagil/muhlt/iface-2026-12-26/pf-$2-$1$5; mkdir -p $O; cd $O; echo "START $(date) $*"
nice -n 19 /usr/bin/time -v cmsRun /home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-26-interface/code/pf_cfg.py ver=$1 variant=S7 threads=$4 maxEvents=$3 inputFiles_load=/home/users/yagil/csa28/hltmenu/muon-settings-2026-12-26/$2.txt outDir=. $6 ; rc=$?; echo "END $(date) rc $rc"
