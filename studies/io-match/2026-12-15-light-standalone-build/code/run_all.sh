#!/bin/bash
# table from even events, candidates of all events, counts on odd (test) and even (cross-check). 1 process, about 2 minutes
cd "$(dirname "$0")/.."; . code/env.sh; W=/ceph/users/yagil/muhlt/light-standalone-build; mkdir -p out/odd out/even
nice -19 python3 -W ignore code/light_sa.py fit out/full-list.txt out/constants.npz > out/fit.log
nice -19 python3 -W ignore code/light_sa.py run out/full-list.txt out/constants.npz $W/cands-v1.npz > out/run.log
nice -19 python3 -W ignore code/count.py $W/cands-v1.npz out/even 0 > out/even/count.log
