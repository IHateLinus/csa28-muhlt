#!/bin/bash
# wait_copy_then_queue.sh <copy log> <joblist> <max parallel>
# Waits until the copy log's last line contains "all done", then runs queue_probe.sh <joblist> <max parallel>. Run detached.
LOG=$1; L=$2; P=$3
echo "$(date) waiting for $LOG"
until tail -n 1 $LOG | grep -q "all done"; do sleep 60; done
echo "$(date) copy done"; grep "done rc" $LOG
bash $(dirname $(readlink -f $0))/queue_probe.sh $L $P
echo "$(date) queue finished"
