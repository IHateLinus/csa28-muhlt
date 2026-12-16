#!/bin/bash
# 7 variants, at most 4 at once, 1 thread each
cd /home/users/yagil/csa28/exchange/muhlt/reviews/check-standalone-2026-12-15; . code/env.sh; W=/ceph/users/yagil/muhlt/check-standalone
v() { nice -19 python3 -W ignore code/run_variant.py "$@" > out/variant-$1.log 2>&1; CANDS=$W/cands-$1.npz nice -19 python3 -W ignore code/count_mine.py out/var-$1 0.2 0 >> out/variant-$1.log 2>&1; }
v evenonly 10 0 $W/refit-evenonly.npz & v chi5 5 0 & v chi20 20 0 & v chiInf 1e30 0 & wait
v wq99 10 99 & v wq100 10 100 & v wq98 10 98 & wait
echo ALLDONE > out/variants.done
