#!/bin/bash
# After the B1 jobs (23 Dec 2026): exit status per job from /usr/bin/time, ext_b1.py on every job with exit 0 (3 python processes in parallel,
# 1 thread each), then ana_b1.py. usage: post_b1.sh <tag>
TAG=$1; OUT=/ceph/users/yagil/muhlt/b1-$TAG; C=/home/users/yagil/csa28/exchange/muhlt/studies/iso/2026-12-22-calo-iso-design
source /cvmfs/cms.cern.ch/cmsset_default.sh >/dev/null 2>&1; cd /ceph/users/yagil/hltmenu/demo-dev/CMSSW_20_1_0_pre5/src && eval $(scram runtime -sh) >/dev/null 2>&1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 C OUT
mkdir -p $C/out/b1-$TAG
for d in $OUT/*/M; do echo "$(basename $(dirname $d)) $(grep -h 'Exit status' $d/job.log) fatal $(grep -c 'Fatal Exception' $d/job.log)"; done > $C/out/b1-$TAG/exit.txt
for d in $OUT/*/M; do grep -q "Exit status: 0" $d/job.log && echo $d; done | xargs -P 3 -I{} sh -c 'b=$(basename $(dirname {})); nice -n 19 python3 $C/code/ext_b1.py {} $C/out/b1-'$TAG'/${b}.json > $C/logs/ext_${b}.log 2>&1; echo "$b ext rc=$?"'
python3 $C/code/ana_b1.py $C/out/b1-$TAG > $C/out/b1_scan_$TAG.md 2> $C/logs/ana_b1_$TAG.err; echo "ana rc=$?"
echo "$(date) POST DONE"
