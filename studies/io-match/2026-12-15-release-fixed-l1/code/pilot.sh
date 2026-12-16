#!/bin/bash
# pilot: first BsToMuMu and first MinBias file, with the L1 as released (fix0) and fixed (fix1), 2 jobs of 1 thread side by side, fix1 after fix0
S=/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-15-release-fixed-l1; O=/ceph/users/yagil/muhlt/release-fixed-l1-v1/pilot; mkdir -p $O
for ds in RelValBsToMuMu_14TeV RelValMinBias_14TeV; do
  id=$(basename $(ls /ceph/users/yagil/muhlt/probe-v14-prod-v1/$ds/*.root | head -1) .root)
  ( for x in ${FIX:-0 1}; do bash $S/code/run_one.sh $O/fix$x/$ds $ds $id $x > $O/fix$x-$ds.log 2>&1 < /dev/null; done ) &
done
wait
echo "$(date) PILOT END"
