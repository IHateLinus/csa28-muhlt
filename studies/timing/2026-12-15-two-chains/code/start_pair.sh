#!/bin/bash
# Start both chains together, same nice level (19), wait for both. Logs on /ceph (the per-event tables are large).
# usage: setsid nohup bash start_pair.sh <tag> <maxEvents>
H=/home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-15-two-chains
C=/ceph/users/yagil/muhlt/timing-two-chains
for c in today new; do
  nice -n 19 bash $H/code/run_one.sh $c $c-$1 $2 > $C/$c-$1.log 2>&1 < /dev/null &
done
wait
