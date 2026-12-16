#!/bin/bash
# wait_and_run_probe.sh <copy log> <input files, comma-separated> <outdir> <max running probe jobs> <queue log> <jobs in the queue>
# Waits until the copy log ends with a line containing "all done" and all input files exist, then until fewer than
# <max> probe_cfg cmsRun jobs of this user run and the queue (queue_probe.sh) has started all its jobs, so the two
# never start jobs together, then runs run_probe.sh <outdir> -1 1 file:<input>. Run detached.
LOG=$1; IN=$2; OUT=$3; MAX=$4; QLOG=$5; QN=$6
R=$(dirname $(readlink -f $0))/run_probe.sh
echo "$(date) waiting for copy of $IN"
allthere() { for x in ${IN//,/ }; do [ -f $x ] || return 1; done; }
until tail -n 1 $LOG | grep -q "all done" && allthere; do sleep 60; done
for x in ${IN//,/ }; do echo "$(date) copy done: $(grep $(basename $x) $LOG | grep done | tail -n 1)"; done
until [ $(grep -c " start " $QLOG) -ge $QN ] && [ $(pgrep -u $(id -u) -f "^cmsRun .*probe_cfg" | wc -l) -lt $MAX ]; do sleep 30; done
FILES=$(for x in ${IN//,/ }; do echo file:$x; done | paste -sd,)
mkdir -p $OUT; echo $FILES > $OUT/inputs.txt
echo "$(date) start $OUT"
bash $R $OUT -1 1 $FILES > $OUT/log.txt 2>&1
echo "$(date) end rc=$? $OUT"
