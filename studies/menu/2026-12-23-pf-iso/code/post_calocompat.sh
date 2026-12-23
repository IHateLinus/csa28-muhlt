#!/bin/bash
# After the calo compatibility test jobs (23 Dec 2026, PLAN_calocompat.md section 4). usage: post_calocompat.sh <tag>. 3 python processes at once, 1 thread each.
TAG=$1; OUT=/ceph/users/yagil/muhlt/calocompat-$TAG; I=/ceph/users/yagil/muhlt/isotest-448f04e-vtxadd; C=/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-23-pf-iso
L=/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-22-l3-gaps
source /cvmfs/cms.cern.ch/cmsset_default.sh >/dev/null 2>&1; cd /ceph/users/yagil/hltmenu/demo-dev/CMSSW_20_1_0_pre5/src && eval $(scram runtime -sh) >/dev/null 2>&1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 C OUT TAG
R=$C/out/calocompat; mkdir -p $R $OUT/tables; export R
for d in $OUT/*/M; do echo "$(basename $(dirname $d)) $(grep -h 'Exit status' $d/job.log) fatal $(grep -c 'Fatal Exception' $d/job.log) user_s $(grep -h 'User time' $d/job.log | awk '{print $NF}') ref_user_s $(grep -h 'User time' $I/$(basename $(dirname $d))/M/job.log | awk '{print $NF}')"; done > $R/exit_$TAG.txt
grep -h "MuhltGlobalFit summary" $OUT/*/M/job.log > $R/summary_$TAG.txt
ls -d $OUT/*_* | xargs -P 3 -I{} sh -c 'b=$(basename {}); nice -n 19 python3 $C/code/flow_freshagent.py {} M $R/flow_${b}_M.json > $C/logs/cc_flow_${b}.log 2>&1; nice -n 19 python3 $C/code/calo.py {} $R/calo_${b}.json > $C/logs/cc_calo_${b}.log 2>&1; nice -n 19 python3 /home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-22-l3-gaps/code/ext_studyB.py {}/M $OUT/tables > $C/logs/cc_ext_${b}.log 2>&1; echo "$b done"'
python3 $C/code/compare_calocompat.py $TAG > $R/compare_$TAG.md 2>&1; echo "compare rc=$?"
# jets, MET, taus: ana_studyB.py with side R = the isotest (calo compatibility off) and side M = this test (on)
T=$OUT/tables_offon; mkdir -p $T
for f in $I/tables/*_M_*.csv; do b=$(basename $f); cp $f $T/${b/_M_/_R_}; done
cp $OUT/tables/*_M_*.csv $T/
( source /home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-15-light-standalone-build/code/env.sh; python3 $L/code/ana_studyB.py $T > $R/offon_$TAG.md 2>&1; echo "ana rc=$?" )
echo "$(date) POST DONE"
