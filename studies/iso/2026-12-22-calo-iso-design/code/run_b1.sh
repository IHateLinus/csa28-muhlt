#!/bin/bash
# B1 calorimeter isolation step 2 (PLAN_B1_v3.md), 23 Dec 2026. Go: messages/to-cc/go-b1-calo-iso-2026-12-23.txt (his "yes, go for the 42 jobs,
# no release run", 07:20 PT). 42 one-thread side M cmsRun jobs of pset_b1.py in the master's build (demo-dev, V6 built 06:57), inputs code/b1_inputs.txt
# (QCD first, the longest). Side M settings as study B plus HM_MUHLTISO=1 and HM_VTX=add.
# Gates before each start (shared machine): all yagil cmsRun threads (threads= argument, else nlwp) + 1 <= 32, all other yagil resident memory + 5 GB per job of this
# script (running and the new one) <= 120 GB, and at most NP=24 of this script's jobs. Otherwise wait 1 minute. Exit status of each job: /usr/bin/time -v in its job.log.
# usage: run_b1.sh <tag>
TAG=$1; NP=24; OUT=/ceph/users/yagil/muhlt/b1-$TAG; PSET=/home/users/yagil/csa28/exchange/muhlt/studies/iso/2026-12-22-calo-iso-design/code/pset_b1.py
IN=/home/users/yagil/csa28/exchange/muhlt/studies/iso/2026-12-22-calo-iso-design/code/b1_inputs.txt
mkdir -p $OUT; cp $IN $OUT/inputs.txt
one() {  # $1 name, $2 maxEvents, $3 input
  d=$OUT/$1/M; mkdir -p $d; cd $d
  source /cvmfs/cms.cern.ch/cmsset_default.sh >/dev/null 2>&1
  cd /ceph/users/yagil/hltmenu/demo-dev/CMSSW_20_1_0_pre5/src && eval $(scram runtime -sh) >/dev/null 2>&1; cd $d
  export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= MENU=switch HM_FIXL1=1
  export HM_MUHLT=switch HM_MUHLTM1=1 HM_MUHLTPF=1 HM_MUHLTISO=1 HM_VTX=add
  echo "$(date) RUN START $1 M $3 branch $(git -C $CMSSW_BASE/src rev-parse --abbrev-ref HEAD) $(git -C $CMSSW_BASE/src rev-parse --short HEAD)" > job.log
  /usr/bin/time -v nice -n 19 cmsRun $PSET threads=1 maxEvents=$2 inputFiles=$3 outputFile=$d/out.root >> job.log 2>&1
  rc=$?; echo "$(date) RUN END rc=$rc" >> job.log; echo "$1 done"
}
export -f one; export OUT PSET
used() { ps -u yagil -o nlwp=,args= | awk '$2 ~ /cmsRun$/ || $2 == "cmsRun" {t=$1; for(i=3;i<=NF;i++) if($i ~ /^threads=/){split($i,a,"="); t=a[2]} s+=t} END{print s+0}'; }
# memory of every other yagil process (this script's jobs are counted as 5 GB each, also while they ramp up)
memgb() { ps -u yagil -o rss=,args= | grep -v pset_b1.py | awk '{s+=$1} END{printf "%d", s/1048576}'; }
while read n m f; do
  while [ $(( $(used) + 1 )) -gt 32 ] || [ $(( $(memgb) + 5 * ($(jobs -rp | wc -l) + 1) )) -gt 120 ] || [ $(jobs -rp | wc -l) -ge $NP ]; do sleep 60; done
  echo "$(date +%H:%M:%S) start $n, yagil cmsRun threads before $(used), other yagil memory $(memgb) GB, own jobs $(jobs -rp | wc -l)"; one $n $m $f &
  sleep 5
done < $OUT/inputs.txt
wait
echo "$(date) ALL DONE"
