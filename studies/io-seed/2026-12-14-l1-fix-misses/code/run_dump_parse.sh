#!/bin/bash
# l1-fix-misses: dump the EDM outputs and parse the TPS logs of both jobs. One python process at a time.
# usage: run_dump_parse.sh     (writes out/<job>/ tables and out/<job>_dump.log, out/<job>_parse.log)
C=/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-14-l1-fix-misses
O=/ceph/users/yagil/muhlt/l1test/out-misses
for j in lost miss; do
  mkdir -p $C/out/$j
  $C/code/run_py.sh $C/out/${j}_dump.log $C/code/dump_misses.py $C/out/$j $j $O/$j/$j.root
  $C/code/run_py.sh $C/out/${j}_parse.log $C/code/parse_tps_log.py $O/$j/tps.log $C/out/$j $j
done
