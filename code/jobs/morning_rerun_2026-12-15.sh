#!/bin/bash
# Morning rerun, 15 Dec 2026 06:00 PT (proposed 14 Dec 17:46 PT, A. Yagil "yes. do those overnight" 17:46 PT).
# Reruns the four post-fix studies on every finished probe v13 file, one after the other, at most 2 python processes.
# Each study's runner writes new output folders and moves or keeps earlier outputs; nothing is deleted.
# Start detached: setsid nohup nice -n 19 bash code/jobs/morning_rerun_2026-12-15.sh > /ceph/users/yagil/muhlt/morning-rerun-2026-12-15.log 2>&1 < /dev/null &
S=/home/users/yagil/csa28/exchange/muhlt/studies
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
target=$(date -d "2026-12-15 06:00" +%s)
while [ $(date +%s) -lt $target ]; do sleep 300; done
T=$(date +%Y%m%d-%H%M)
echo "$(date) start"
cd $S/io-match/2026-12-14-seeded-io-postfix && bash code/run_all.sh > out/runner-$T.log 2>&1; echo "$(date) seeded-io-postfix rc=$?"
cd $S/io-seed/2026-12-14-l1-fix-signal-samples && bash code/run.sh all > out/run-$T.log 2>&1; echo "$(date) l1-fix-signal-samples rc=$?"
cd $S/io-match/2026-12-14-punchthrough-shower && bash code/run.sh build out/v2 > out/run-build-v2.log 2>&1 && bash code/run.sh analyze out/v2 > out/run-analyze-v2.log 2>&1; echo "$(date) punchthrough-shower rc=$?"
cd $S/io-match/2026-12-14-overall-eff && bash code/run_all.sh > out/runner-$T.log 2>&1; echo "$(date) overall-eff rc=$?"
echo "$(date) all done"
