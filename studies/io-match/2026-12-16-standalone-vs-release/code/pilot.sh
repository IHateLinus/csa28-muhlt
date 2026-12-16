#!/bin/bash
# pilot for the release standalone muon, 1-thread CPU jobs on the first BsToMuMu files by name, odd events. usage: pilot.sh <fixL1> <first file number> <last file number>
# job 1 = file 1 with the L1 as released (validation). jobs 2 to 10 = files 1 to 9 with the fixed L1. 10 jobs in total, the limit given for the pilot
S=/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-16-standalone-vs-release; O=/ceph/users/yagil/muhlt/standalone-vs-release-v1/pilot; DS=RelValBsToMuMu_14TeV
FIX=$1; mkdir -p $O/fix$FIX
for f in $(ls /ceph/users/yagil/muhlt/probe-v15-prod-v1/$DS/*.root | sed -n "$2,$3p"); do
  id=$(basename $f .root); [ -f $O/fix$FIX/$id.log ] && continue
  while [ $(jobs -rp | wc -l) -ge 5 ]; do sleep 2; done
  nice -n 19 bash $S/code/run_l2.sh $O/fix$FIX $DS $id $FIX > $O/fix$FIX/$id.log 2>&1 < /dev/null &
  sleep 2
done
wait
echo "$(date) PILOT END fix$FIX"
