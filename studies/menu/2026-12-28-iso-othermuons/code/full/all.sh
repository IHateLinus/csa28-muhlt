#!/bin/bash
# Four runs one after the other, 4 threads. A run starts only if it can end inside one hour from the start of the first.
F=/ceph/users/yagil/muhlt/muon-iso-2026-12-28/full; t0=$(date +%s)
go() { u=$(( $(date +%s) - t0 )); [ $((u + $5)) -le 3600 ] || { echo "$1 not started, $u s used"; return; }; bash $F/run_full.sh $1 $2 $3 $4; echo "$1 rc $? $(date '+%T')"; }
go etab-off 0 $F/in-etab.txt 800 900
go etab-on 1 $F/in-etab.txt 800 900
go tt-off 0 $F/in-tt.txt 500 600
go tt-on 1 $F/in-tt.txt 500 600
echo ALL DONE $(( $(date +%s) - t0 )) s
