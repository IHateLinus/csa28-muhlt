#!/bin/bash
# 14 Dec 2026: rerun dump.py (charge = phCharge, new column hwCharge) on the existing EDM files of v1 and v2, one python process at a time.
# Old csv are in out/<tag>/earlier/charge0-dr0p02/. Detach with: setsid nohup nice -n 19 run_redump.sh <log> &
C1=/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-14-l1-barrel-stub-test
C2=/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-14-l1-barrel-stub-test-v2
for t in SingleMuPt100 SingleMuPt10; do
  $C1/code/run_py.sh $C1/out/$t/dump.log $C1/code/dump.py $C1/out/$t $t /ceph/users/yagil/muhlt/l1test/out/$t-f1-100.root
done
for t in BsToMuMu-f1-100 BsToMuMu-f2-100 MinBias-f1-100 MinBias-f2-100; do
  $C2/code/run_py.sh $C2/out/$t/dump.log $C2/code/dump.py $C2/out/$t $t /ceph/users/yagil/muhlt/l1test/out-v2/${t}_numEvent100.root
done
echo "REDUMP END $(date)"
