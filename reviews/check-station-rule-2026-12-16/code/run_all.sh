B=/ceph/users/yagil/muhlt/blind-2026-12-16-stations/check
source $B/code/env.sh
seq 0 109 | nice -n 19 xargs -P 8 -n 7 python3 $B/code/extract.py
echo ALLDONE $(date)
