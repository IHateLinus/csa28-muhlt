#!/bin/bash
# The 8 runs, CPU only, 8 threads each (Z to mumu 16), no more than 3 of ours together. Before each start: RSS of all yagil processes + what running full-menu jobs may
# still grow (to 12 GB each) + 12 GB within 95 GB, and threads of all yagil cmsRun + the new job within 128 (32 if other users use 32 cores or more). Waits otherwise, never stops a running job.
C=$(dirname $(readlink -f $0)); A=/ceph/users/yagil/muhlt/sigeff-2026-12-27; L=$A/queue.log
mem() { ps -u yagil -o rss= | awk '{s+=$1} END {printf "%d", s/1e6+0.5}'; }
grow() { ps -u yagil -o rss=,args= | awk '$2=="cmsRun" && /pset_allon.py|pset_release.py/ {g=12-$1/1e6; if (g>0) s+=g} END {printf "%d", s+0.5}'; }
others() { top -bn1 -w 512 | awk 'NR>7 && $2!="yagil" {c+=$9} END {printf "%d", c/100}'; }
thr() { ps -u yagil -o comm=,nlwp= | awk '$1=="cmsRun" {t=$2-4; s+=(t>1?t:1)} END {print s+0}'; }
echo "QUEUE START $(date +%F_%T)" >> $L
for j in zpmm:ours zpmm:release etab:ours etab:release wmunu:ours wmunu:release zmm:ours zmm:release; do
  T=8; [ ${j%%:*} = zmm ] && T=16
  while :; do m=$(mem); g=$(grow); t=$(thr); x=$(others); lim=128; [ $x -ge 32 ] && lim=32; n=$(jobs -rp | wc -l); [ $n -lt 3 ] && [ $((m+g+12)) -le 95 ] && [ $((t+T)) -le $lim ] && break; sleep 20; done
  echo "START $j $(date +%T) rssGB $m reserve $g threads $t others $x mine $n" >> $L
  ( bash $C/run_one.sh ${j%%:*} ${j#*:} $T; echo "DONE $j $(date +%T) $(tail -n 2 $A/${j%%:*}-${j#*:}/code-version.txt | tr '\n' ' ')" >> $L ) &
  sleep 15
done
wait; echo "QUEUE END $(date +%F_%T)" >> $L
