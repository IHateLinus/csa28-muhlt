#!/bin/bash
# usage: run_full.sh TAG 0|1 INPUTLIST MAXEVENTS. One cmsRun of the full menu from my area, 4 threads, CPU only, nice 19, output full/TAG. Memory of all processes of user yagil counted before the start.
W=/ceph/users/yagil/muhlt/muon-iso-2026-12-28; source $W/env.sh; export CUDA_VISIBLE_DEVICES=
O=$W/full/$1; [ -e $O ] && { echo "$O exists"; exit 2; }
rss=$(ps -u yagil -o rss= | awk '{s+=$1}END{printf "%d", s/1e6+1}'); [ $((rss+12)) -le 95 ] || { echo "memory $rss GB, not started"; exit 3; }
mkdir -p $O; cd $O; cp $W/full/pset_iso.py .; cp /ceph/users/yagil/hltmenu/pre7-full-2026-12-27/env/ours-pre7.env .; cp $3 input.txt; cp /home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-16-z-table/out/tables-scale0.95.txt .
echo "START $(date '+%F %T') skip $2 events $4 rss_before $rss GB $CMSSW_BASE $(git -C $CMSSW_BASE/src rev-parse --short=11 HEAD) load $(cut -d' ' -f1 /proc/loadavg)" > code-version.txt
export ISOSKIP=$2
nice -n 19 /usr/bin/time -v -o time.txt cmsRun pset_iso.py menu=ours role=rate loose=0 threads=4 maxEvents=$4 menuEnv=$O/ours-pre7.env inputFiles_load=input.txt outDir=. > cmsrun.log 2>&1; r=$?
echo "END $(date '+%F %T') rc $r maxRSS_MB $(awk '/Maximum resident/{print int($NF/1000)}' time.txt) exceptions $(grep -c 'Begin Fatal Exception\|An exception of category' cmsrun.log)" >> code-version.txt
exit $r
