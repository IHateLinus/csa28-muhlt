#!/bin/bash
# five jobs of 4 threads, at most three at once (extraction uses 4 more threads)
cd /ceph/users/yagil/muhlt/muon-iso-2026-12-28
printf '%s\n' minbias tt qcdA qcdB qcdC | xargs -P 3 -I{} bash run_iso.sh {} lists/{}.in 4 1
echo "ALL DONE $(date)" > logs/launch.done
