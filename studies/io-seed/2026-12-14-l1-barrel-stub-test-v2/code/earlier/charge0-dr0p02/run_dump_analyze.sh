#!/bin/bash
# l1-barrel-stub-test-v2: dump (v1 dump.py, unchanged copy), v1 analyze.py per file (validation, unchanged copy),
# then analyze_v2.py per sample over both files. Detach with: setsid nohup nice -n 19 run_dump_analyze.sh &
C=/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-14-l1-barrel-stub-test-v2
O=/ceph/users/yagil/muhlt/l1test/out-v2
for t in BsToMuMu-f1-100 BsToMuMu-f2-100 MinBias-f1-100 MinBias-f2-100; do
  mkdir -p $C/out/$t
  $C/code/run_py.sh $C/out/$t/dump.log $C/code/dump.py $C/out/$t $t $O/${t}_numEvent100.root
  $C/code/run_py.sh $C/out/$t/analyze_v1.log $C/code/analyze.py $C/out/$t $t $C/out/$t/ana_v1 $t
done
for s in BsToMuMu MinBias; do
  $C/code/run_py.sh $C/out/$s-analyze_v2.log $C/code/analyze_v2.py $C/out/$s ${s}_14TeV $C/out/$s-f1-100:$s-f1-100 $C/out/$s-f2-100:$s-f2-100
done
echo "ALL END" > $C/out/run_dump_analyze.done
