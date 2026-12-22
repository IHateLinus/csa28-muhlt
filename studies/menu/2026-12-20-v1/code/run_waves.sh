#!/bin/bash
# usage: run_waves.sh <job list> <max running> <GB per job> <flag file>. Each line: <outdir> <input URL>. Waits for <flag file> (pilot checked),
# then starts one 1-thread menu job (FIXVAR=1) at a time when fewer than <max running> of this list run and all yagil processes plus <GB per job> fit in 120 GB
# (CLAUDE.md). A. Yagil 21 Dec 2026 "yes, queue the 38 jobs in waves". Running jobs are never stopped.
L=$1; MAX=$2; GB=$3; FLAG=$4; C=/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-20-v1/code
echo "$(date) START $(wc -l < $L) jobs, max $MAX, waiting for $FLAG"
while [ ! -e $FLAG ]; do sleep 60; done
while read D IN; do
  while true; do
    R=$(pgrep -f "fix-variants-fakes/.*RUN|run_menu.sh $(dirname $L)" | wc -l)
    U=$(ps -u yagil -o rss= | awk '{s+=$1} END {printf "%d", s/1e6}')
    [ $R -lt $MAX ] && [ $((U + GB)) -le 120 ] && break; sleep 60
  done
  mkdir -p $D; echo "$(date) start $D ($U GB in use, $R running)"
  FIXVAR=1 setsid nohup nice -n 19 $C/run_menu.sh $D $IN 1 -1 > $D/job.log 2>&1 < /dev/null &
  sleep 90
done < $L
echo "$(date) ALL STARTED"
