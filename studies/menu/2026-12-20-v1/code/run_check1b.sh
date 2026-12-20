#!/bin/bash
# Check 1b: muons and isolation, two 1-thread jobs of 300 events, then compare_v1.py and compare_iso.py. usage: run_check1b.sh
H=/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-20-v1
for s in bs mb; do CFGN=check1b_cfg.py bash $H/code/run_one.sh N $s v1b 300 > $H/out/run-N-$s-v1b.log 2>&1 & done; wait
source /home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-15-two-paths-consistent/code/env.sh
for s in bs mb; do python3 $H/code/compare_v1.py N $s /ceph/users/yagil/muhlt/menu-v1/jobs/N-$s-v1b/out.root 300; python3 $H/code/compare_iso.py $s /ceph/users/yagil/muhlt/menu-v1/jobs/N-$s-v1b/out.root 300; done > $H/out/check1b.txt 2>&1
echo CHECKDONE >> $H/out/check1b.txt
