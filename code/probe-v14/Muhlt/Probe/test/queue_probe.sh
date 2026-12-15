#!/bin/bash
# queue_probe.sh <joblist> <max parallel>
# joblist: one job per line, "<outdir> <comma-separated input files>". Each job: run_probe.sh <outdir> -1 1 <files>
# (all events, 1 thread), log in <outdir>/log.txt, inputs in <outdir>/inputs.txt. Run detached (setsid nohup).
L=$1; P=$2
R=$(dirname $(readlink -f $0))/run_probe.sh
grep -v '^#' $L | grep . | xargs -P $P -L 1 bash -c 'mkdir -p $0; echo $1 > $0/inputs.txt; echo "$(date) start $0"; bash '$R' $0 -1 1 $1 > $0/log.txt 2>&1; echo "$(date) end rc=$? $0"'
