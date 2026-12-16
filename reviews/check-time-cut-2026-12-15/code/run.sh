#!/bin/bash
# 8 processes, 1 thread each, low priority
cd /home/users/yagil/csa28/exchange/muhlt/reviews/check-time-cut-2026-12-15; . code/env.sh
for i in 0 1 2 3 4 5 6 7; do nice -n 19 python3 -W ignore code/perfile.py $i 8 > out/perfile-$i.log 2>&1 & done; wait; echo ALLDONE > out/perfile.done
