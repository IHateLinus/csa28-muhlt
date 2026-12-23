#!/bin/bash
# MD-9 (the master, 22 Dec 23:31 PT, "go, at most 4 threads, under 1 hour, all yagil cmsRun threads within 32"): rerun the 20 IsoMu24
# excess events of study B on side R with the release isolation maps kept. One one-thread job per input file (7), at most 4 at a time,
# each started only when all yagil cmsRun threads plus 1 stay within 32. Inputs and side R environment as run_studyB.sh.
# usage: run_isorerun.sh <tag> <events file: sample event lumi per line>
TAG=$1; EV=$2; OUT=/ceph/users/yagil/muhlt/studyB-isorerun-$TAG; mkdir -p $OUT; cp $EV $OUT/events.txt
PSET=/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-22-l3-gaps/code/pset_isorerun.py
RV=/ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5; V=GEN-SIM-DIGI-RAW/PU_200X_mcRun4_realistic_v1_STD_D128_RegeneratedGS_PU_20261031_202411_RV37-v1/2830000
eval "$(grep "^Q=" /home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-22-l3-gaps/code/run_studyB.sh)"   # the QCD path as study B (23:27 fix: was typed by hand, wrong)
eval "$(sed -n '/^zmm_1245615f/,/^qcd80_04b9fb46/p' /home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-22-l3-gaps/code/run_studyB.sh | awk '{printf "F_%s=\"%s\"\n", $1, $3}')"
used() { ps -u yagil -o nlwp=,args= | awk '$2 ~ /cmsRun$/ || $2 == "cmsRun" {t=$1; for(i=3;i<=NF;i++) if($i ~ /^threads=/){split($i,a,"="); t=a[2]} s+=t} END{print s+0}'; }
one() { s=$1; ev=$2; f=$3; d=$OUT/$s; mkdir -p $d; cd $d
  source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/hltmenu/demo-dev/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh); cd $d
  export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= MENU=switch HM_FIXL1=1 ISO_EVENTS=$ev
  echo "$(date) RUN START $ev" > job.log
  nice -n 19 cmsRun $PSET threads=1 maxEvents=-1 inputFiles=$f outputFile=$d/out.root >> job.log 2>&1; rc=$?; echo "$(date) RUN END rc=$rc" >> job.log; }   # 23:28 fix: $(date) had reset $? to 0
for s in $(awk '{print $1}' $EV | sort -u); do
  ev=$(awk -v s=$s '$1==s {printf "%s1:%s:%s", (n++?",":""), $3, $2}' $EV); eval f=\$F_$s; eval f=$f
  [ -z "$f" ] && { echo "$s: no input file, stop"; exit 1; }
  while [ $(jobs -r | wc -l) -ge 4 ] || [ $(( $(used) + 1 )) -gt 32 ]; do sleep 30; done
  echo "$(date +%H:%M:%S) start $s ($ev), yagil cmsRun threads before $(used)"; ( one $s $ev $f; echo "$s done" ) &
  sleep 5
done
wait; echo "$(date) ALL DONE"
