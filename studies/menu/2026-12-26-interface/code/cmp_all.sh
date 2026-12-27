#!/bin/bash
# same_all.py on the seven samples: today's earlier library (duplink) against the one with fillDescriptions and package tables
source /home/users/yagil/csa28/hltmenu/rates-2026-12-26/env.sh; H=$(dirname $(dirname $(readlink -f $0))); B=/ceph/users/yagil/muhlt
for s in zmm wmunu zpmm ttbar_p1 ttbar_p2 qcdmu50to80 qcdmu80to120; do nice -n 19 python3 $H/code/same_all.py $s $B/duplink-2026-12-26/out-all/$s/legs.root $B/iface-2026-12-26/out-all/$s/legs.root > $H/out/same_$s.txt 2>&1 & done; wait; cat $H/out/same_*.txt
