#!/bin/bash
# the 8 timing jobs: 2 paths x 2 samples x 2 repeats, 300 events each, 4 at once, repeat 2 after repeat 1
H=/home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-15-two-paths-consistent; C=/ceph/users/yagil/muhlt/two-paths-consistent/jobs
for r in r1 r2; do
  for s in bs mb; do for p in R N; do nice -n 19 bash $H/code/run_one.sh $p $s $r 300 > $C/$p-$s-$r.log 2>&1 < /dev/null & done; done
  wait
done
echo "$(date) PRODUCTION END"
