#!/bin/bash
# Study B, after the jobs: extraction of every job (ext_studyB.py) into <out>/tables, then ana_studyB.py into the repo's out/. usage: post_studyB.sh <tag>
TAG=$1; OUT=/ceph/users/yagil/muhlt/studyB-$TAG; C=/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-22-l3-gaps
source /cvmfs/cms.cern.ch/cmsset_default.sh >/dev/null 2>&1; cd /ceph/users/yagil/hltmenu/demo-dev/CMSSW_20_1_0_pre5/src && eval $(scram runtime -sh) >/dev/null 2>&1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for d in $OUT/*/R $OUT/*/M; do grep -q 'RUN END rc=0' $d/job.log || { echo "SKIP $d (not rc 0)"; continue; }; nice -n 19 python3 $C/code/ext_studyB.py $d $OUT/tables; done
mkdir -p $C/out/studyB-$TAG; cp $OUT/tables/*.csv $C/out/studyB-$TAG/
( source /home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-15-light-standalone-build/code/env.sh; python3 $C/code/ana_studyB.py $OUT/tables > $C/out/studyB_result_$TAG.md 2>&1; echo "ana rc=$?" )
