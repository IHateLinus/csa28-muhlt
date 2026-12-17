#!/bin/bash
# alternatives for the critical look, at most 12 processes at once. main2 repeats main with the extended code.
source /home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-15-two-paths-consistent/code/env.sh
K=/ceph/users/yagil/muhlt/blind-2026-12-17-displaced/check; cd $K/code
for a in "main2 none" "alt_rank rank_u" "alt_phi phicorr" "alt_notime notime"; do set -- $a
awk '{print $1,$2,"'$K'/work/'$1'/" $1 "_" NR ".npz","'$2'"}' $K/../inputs/files.txt | xargs -P 12 -L 1 nice -n 19 python3 run.py > $K/log/full_$1.log 2>&1
done
for a in main2 alt_rank alt_phi alt_notime; do nice -n 19 python3 tables.py $a _$a > $K/log/tables_$a.log 2>&1 & done; wait
echo done > $K/log/alt_done
