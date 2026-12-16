#!/bin/bash
# Release muon chain with the fixed L1 on BsToMuMu 45, MinBias 55, ZMM 10 files (the files of probe-v14-prod-v1), one 1-thread CPU job per file.
# Go: messages/to-cc/go-release-fixed-l1-v1.txt. Waits first for the timing jobs of 2026-12-15-two-paths-consistent.
# Limits: MAXJ jobs, processes of user yagil below CAP_GB, ours below OUR_GB (3 GB measured per job, 4 GB counted). A file with a .log is not started again.
S=/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-15-release-fixed-l1
OUT=/ceph/users/yagil/muhlt/release-fixed-l1-v1/prod; IN=/ceph/users/yagil/muhlt/probe-v14-prod-v1
TIMING=/ceph/users/yagil/muhlt/two-paths-consistent/jobs/production.log
MAXJ=8; CAP_GB=115; OUR_GB=35; JOB_GB=4  # 8 at once next to the 8 v15 jobs (about 21 GB), this thread below 60 GB
export CUDA_VISIBLE_DEVICES=""
mkdir -p $OUT
until grep -q "PRODUCTION END" $TIMING; do sleep 10; done
echo "$(date) timing jobs ended, production starts"
running() { local n=0; for l in $OUT/*/*.log; do [ -f "$l" ] && ! grep -q "RUN END" "$l" && n=$((n+1)); done; echo $n; }
young() { find $OUT -name '*.log' -newermt '-1 minutes' -size -2k 2>/dev/null | wc -l; }
memgb() { echo $(( $(ps -u yagil -o rss= | awk '{m+=$1}END{printf "%d", m/1e6}') + $(young) * JOB_GB )); }
for ds in RelValBsToMuMu_14TeV RelValMinBias_14TeV RelValZMM_14; do
  mkdir -p $OUT/$ds
  for f in $IN/$ds/*.root; do
    id=$(basename $f .root); [ -f $OUT/$ds/$id.log ] && continue
    while [ $(running) -ge $MAXJ ] || [ $(( ($(running) + 1) * JOB_GB )) -gt $OUR_GB ] || [ $(( $(memgb) + JOB_GB )) -gt $CAP_GB ]; do sleep 5; done
    setsid nohup nice -n 19 bash $S/code/run_one.sh $OUT/$ds $ds $id 1 > $OUT/$ds/$id.log 2>&1 < /dev/null &
    sleep 3
    echo "$(date) started $ds $id (running $(running), yagil memory $(memgb) GB)"
  done
done
while [ $(running) -gt 0 ]; do sleep 5; done
echo "$(date) PRODUCTION END ok $(grep -l 'RUN END rc=0' $OUT/*/*.log | wc -l) failed $(grep -l 'RUN END rc=[1-9]' $OUT/*/*.log | wc -l)"
