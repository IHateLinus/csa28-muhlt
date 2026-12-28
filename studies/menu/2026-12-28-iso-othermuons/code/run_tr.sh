#!/bin/bash
# decision tables of the full_tr files, 4 processes with one thread each. Uses the finished pre7 area of hltmenu (read only) for FWLite.
W=/ceph/users/yagil/muhlt/muon-iso-2026-12-28; source /ceph/users/yagil/hltmenu/pre7-full-2026-12-27/env.sh; cd $W; mkdir -p logs
for p in 0 1 2 3; do ( for m in rel ours; do nice -n 19 python3 -B /home/users/yagil/csa28/hltmenu/rates-2026-12-27/extract.py lists/tr-$m-$p.txt evt/$m || echo "FAILED $m $p"; done ) > logs/tr-$p.log 2>&1 & done; wait
echo "TR DONE $(date) $(grep -l FAILED logs/tr-?.log | wc -l) failed" >> logs/tr-done.log
