#!/bin/bash
# 14 Dec 2026: rerun the analyses of v1 and v2 with DR_CONE = 0.025, charge check and the new BsToMuMu barrel pT bins,
# on the new dumps. One python process at a time. Old outputs are in earlier/dr0p02/. Detach with setsid nohup nice -n 19.
C1=/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-14-l1-barrel-stub-test
C2=/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-14-l1-barrel-stub-test-v2
for s in SingleMuPt100 SingleMuPt10; do
  $C1/code/run_py.sh $C1/out/$s/analyze.log $C1/code/analyze.py $C1/out/$s $s $C1/out/$s/ana $s
done
$C1/code/run_py.sh $C1/out/fake_pairs.txt $C1/code/fake_pairs.py $C1/out/SingleMuPt100 SingleMuPt100
$C1/code/run_py.sh $C1/out/fake_pairs_SingleMuPt10.txt $C1/code/fake_pairs.py $C1/out/SingleMuPt10 SingleMuPt10
for t in BsToMuMu-f1-100 BsToMuMu-f2-100 MinBias-f1-100 MinBias-f2-100; do
  $C2/code/run_py.sh $C2/out/$t/analyze_v1.log $C2/code/analyze.py $C2/out/$t $t $C2/out/$t/ana_v1 $t
done
for s in BsToMuMu MinBias; do
  $C2/code/run_py.sh $C2/out/$s-analyze_v2.log $C2/code/analyze_v2.py $C2/out/$s ${s}_14TeV $C2/out/$s-f1-100:$s-f1-100 $C2/out/$s-f2-100:$s-f2-100
done
echo "REANALYZE END $(date)"
