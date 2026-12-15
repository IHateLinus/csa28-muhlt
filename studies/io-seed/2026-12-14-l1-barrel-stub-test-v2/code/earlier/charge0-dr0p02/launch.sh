#!/bin/bash
# l1-barrel-stub-test-v2: launch one rerun job detached, nice 19. usage: launch.sh <tag> <sample dir name> <file name>
# Inputs: first two files (sorted by name) of each sample directory, 100 events each.
C=/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-14-l1-barrel-stub-test-v2
B=/ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5/$2/GEN-SIM-DIGI-RAW/PU_200X_mcRun4_realistic_v1_STD_D128_RegeneratedGS_PU_20261031_202411_RV37-v1/2830000
echo "$B/$3" > $C/out/input_$1.txt
setsid nohup nice -n 19 $C/code/run_job.sh $1 100 $B/$3 > /dev/null 2>&1 < /dev/null &
echo "launched $1 pid $!"
