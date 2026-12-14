#!/bin/bash
# l1-barrel-stub-test: analyze both samples from their dump csv. Detach with setsid nohup nice -n 19.
C=/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-14-l1-barrel-stub-test
for s in SingleMuPt100 SingleMuPt10; do
  $C/code/run_py.sh $C/out/$s/analyze.log $C/code/analyze.py $C/out/$s $s $C/out/$s/ana $s
done
