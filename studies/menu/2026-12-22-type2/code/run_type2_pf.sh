#!/bin/bash
# Type 2 ZMM PF test (plan agreed by A. Yagil 22 Dec 18:22 PT; 52259 rebuild MD-5 21:58 PT). The V5 full-ZMM PF test
# (/ceph/users/yagil/muhlt/menu-v1-52259/globalfit-v5oc25-zmm15-fixL1-1, 9 one-thread jobs, 15 files) run again with type2=1 only:
# same files, same job split, fixL1=1 chamberSearch=1 outlierChi2=25, build menu-v1-52259 with PromptMuons V3. Compared with pf_same_muons.py.
# Starts after study B has ended (its run.log says ALL DONE), each job only when all yagil cmsRun threads plus 1 stay within 32.
# usage: run_type2_pf.sh <tag> <study B run.log>
TAG=$1; WAITFOR=$2; V5=/ceph/users/yagil/muhlt/menu-v1-52259/globalfit-v5oc25-zmm15-fixL1-1; OUT=/ceph/users/yagil/muhlt/menu-v1-52259/type2-pf-$TAG-zmm15-fixL1-1
used() { ps -u yagil -o nlwp=,args= | awk '$2 ~ /cmsRun$/ || $2 == "cmsRun" {t=$1; for(i=3;i<=NF;i++) if($i ~ /^threads=/){split($i,a,"="); t=a[2]} s+=t} END{print s+0}'; }
until grep -q 'ALL DONE' $WAITFOR 2>/dev/null; do sleep 120; done
for j in $V5/job*/; do n=$(basename $j); mkdir -p $OUT/$n
  sed -e "s|$V5|$OUT|g" -e 's|outlierChi2=25;|outlierChi2=25 type2=1;|' $j/run.sh > $OUT/$n/run.sh
  grep -q 'type2=1' $OUT/$n/run.sh || { echo "$n: type2 not set, stop"; exit 1; }
  while [ $(( $(used) + 1 )) -gt 32 ]; do sleep 120; done
  echo "$(date +%H:%M:%S) start $n, yagil cmsRun threads before $(used)"; ( bash $OUT/$n/run.sh > $OUT/$n/job.log 2>&1; echo "$n done" ) &
  sleep 5
done
wait; echo "$(date) ALL DONE"
