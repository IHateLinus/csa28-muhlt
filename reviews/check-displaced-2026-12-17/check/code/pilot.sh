#!/bin/bash
# pilot: one file per sample (two of GUN1), vector against slow version
source /home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-15-two-paths-consistent/code/env.sh
K=/ceph/users/yagil/muhlt/blind-2026-12-17-displaced/check; cd $K/code; B=/ceph/users/yagil/muhlt
MB=$(awk '$1=="MinBias"{print $2;exit}' $K/../inputs/files.txt)
go(){ nice -n 19 python3 run.py $1 $2 $K/work/pilot_$3.npz compare > $K/log/pilot_$3.log 2>&1 & }
go GUN1 $B/displaced-gun-50cm/pt3-10-1/probe.root g1
go GUN1 $B/displaced-gun-50cm/pt30-100-1/probe.root g1h
go GUN2 $B/prompt-gun-2to40/pt2-40-1/probe.root g2
go MinBias $MB mb
wait; echo done > $K/log/pilot_done
