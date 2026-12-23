#!/bin/bash
# After the PF isolation test jobs (23 Dec 2026). usage: post_isotest.sh <tag>. At most 3 python processes at once, 1 thread each.
TAG=$1; OUT=/ceph/users/yagil/muhlt/isotest-$TAG; B=/ceph/users/yagil/muhlt/studyB-5744401; C=/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-23-pf-iso
L=/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-22-l3-gaps
source /cvmfs/cms.cern.ch/cmsset_default.sh >/dev/null 2>&1; cd /ceph/users/yagil/hltmenu/demo-dev/CMSSW_20_1_0_pre5/src && eval $(scram runtime -sh) >/dev/null 2>&1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 C OUT TAG
mkdir -p $C/out/isotest $OUT/tables
# rc from /usr/bin/time ("Exit status") in each job.log
for d in $OUT/*/M; do echo "$(basename $(dirname $d)) $(grep -h 'Exit status' $d/job.log) fatal $(grep -c 'Fatal Exception' $d/job.log)"; done > $C/out/isotest/exit_$TAG.txt
ls -d $OUT/*_* | xargs -P 3 -I{} sh -c 'b=$(basename {}); nice -n 19 python3 $C/code/flow_freshagent.py {} M $C/out/isotest/flow_${b}_M.json > $C/logs/post_flow_${b}.log 2>&1; nice -n 19 python3 $C/code/vtx.py {} $C/out/isotest/vtx_${b}.json > $C/logs/post_vtx_${b}.log 2>&1; nice -n 19 python3 /home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-22-l3-gaps/code/ext_studyB.py {}/M $OUT/tables > $C/logs/post_ext_${b}.log 2>&1; echo "$b done"'
python3 $C/code/compare_isotest.py > $C/out/isotest/compare_$TAG.txt 2>&1; echo "compare rc=$?"
# jets, MET, taus: ana_studyB.py with side R = study B side M (isolation off) and side M = this test (isolation on)
T=$OUT/tables_offon; mkdir -p $T
for f in $L/out/studyB-5744401/*_M_*.csv; do b=$(basename $f); cp $f $T/${b/_M_/_R_}; done
cp $OUT/tables/*_M_*.csv $T/
( source /home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-15-light-standalone-build/code/env.sh; python3 $L/code/ana_studyB.py $T > $C/out/isotest/offon_$TAG.md 2>&1; echo "ana rc=$?" )
# size per event, with all thread collections kept (this test) and without (study B side M)
for d in $OUT/*_*; do b=$(basename $d); f1=$(ls $d/M/out*.root); f0=$(ls $B/$b/M/out*.root); echo "$b on_bytes $(stat -c %s $f1) $(edmFileUtil $f1 2>/dev/null | grep -o '[0-9]* events' | head -1) off_bytes $(stat -c %s $f0) $(edmFileUtil $f0 2>/dev/null | grep -o '[0-9]* events' | head -1)"; done > $C/out/isotest/size_$TAG.txt
edmEventSize -v $(ls $OUT/zmm_040171cf/M/out*.root) 2>/dev/null | sort -k3 -g -r | head -40 > $C/out/isotest/eventsize_zmm_040171cf_$TAG.txt
echo "$(date) POST DONE"
