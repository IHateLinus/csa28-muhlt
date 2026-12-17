#!/bin/bash
# all files, at most 12 processes at once
source /home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-15-two-paths-consistent/code/env.sh
K=/ceph/users/yagil/muhlt/blind-2026-12-17-displaced/check; cd $K/code
awk '{print $1,$2,"'$K'/work/main/" $1 "_" NR ".npz"}' $K/../inputs/files.txt | xargs -P 12 -L 1 nice -n 19 python3 run.py > $K/log/full_main.log 2>&1
awk '{print $1,$2,"'$K'/work/alt_deta/" $1 "_" NR ".npz","deta_hz"}' $K/../inputs/files.txt | xargs -P 12 -L 1 nice -n 19 python3 run.py > $K/log/full_alt.log 2>&1
echo done > $K/log/full_done
