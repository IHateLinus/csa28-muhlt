#!/bin/bash
# usage: run_iso.sh TAG LISTFILE THREADS LOOSE. One cmsRun of iso_cfg.py on the files of the list, then read_iso.py. CPU only, nice 19. Output iso/TAG.root, iso/TAG.pkl.
W=/ceph/users/yagil/muhlt/muon-iso-2026-12-28; source $W/env.sh; cd $W; mkdir -p iso logs; T=$1
while true; do rss=$(ps -u yagil -o rss= | awk '{s+=$1}END{printf "%d", s/1e6+1}'); [ $((rss+6)) -le 95 ] && break; sleep 15; done
sed 's/^/file:/' $2 > iso/$T.in
( echo "START $(date '+%F %T') rss_before $rss GB $CMSSW_BASE"
nice -n 19 /usr/bin/time -v -o logs/iso-$T.time cmsRun iso_cfg.py inputFiles_load=iso/$T.in outputFile=iso/$T.root threads=$3 loose=$4 maxEvents=-1; echo "END rc $? $(date '+%F %T')" ) > logs/iso-$T.log 2>&1
nice -n 19 python3 -B read_iso.py iso/$T.pkl iso/$T.root > logs/read-$T.log 2>&1; echo "READ rc $? $(date '+%F %T')" >> logs/read-$T.log
