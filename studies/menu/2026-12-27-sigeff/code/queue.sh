#!/bin/bash
# The 8 runs, CPU only, 16 threads each, no more than 3 of ours together. Before each start: RSS of all yagil processes + what running jobs may
# still grow (to 12 GB each) + 12 GB within 95 GB, and threads of all yagil cmsRun + 16 within 128. Waits otherwise, never stops a running job.
C=$(dirname $(readlink -f $0)); A=/ceph/users/yagil/muhlt/sigeff-2026-12-27; L=$A/queue.log
mem() { ps -u yagil -o rss= | awk '{s+=$1} END {printf "%d", s/1e6+0.5}'; }
grow() { ps -u yagil -o comm=,rss= | awk '$1=="cmsRun" {g=12-$2/1e6; if (g>0) s+=g} END {printf "%d", s+0.5}'; }
thr() { ps -u yagil -o comm=,nlwp= | awk '$1=="cmsRun" {t=$2-4; s+=(t>1?t:1)} END {print s+0}'; }
echo "QUEUE START $(date +%F_%T)" >> $L
for j in zmm:ours zmm:release wmunu:ours wmunu:release zpmm:ours zpmm:release etab:ours etab:release; do
  while :; do m=$(mem); g=$(grow); t=$(thr); n=$(jobs -rp | wc -l); [ $n -lt 3 ] && [ $((m+g+12)) -le 95 ] && [ $((t+16)) -le 128 ] && break; sleep 20; done
  echo "START $j $(date +%T) rssGB $m reserve $g threads $t mine $n" >> $L
  ( bash $C/run_one.sh ${j%%:*} ${j#*:} 16; echo "DONE $j $(date +%T) $(tail -n 2 $A/${j%%:*}-${j#*:}/code-version.txt | tr '\n' ' ')" >> $L ) &
  sleep 15
done
wait; echo "QUEUE END $(date +%F_%T)" >> $L
