#!/bin/bash
# usage: run.sh build <outdir> [pilot] | analyze <outdir>   (start detached: setsid nohup nice -n 19 code/run.sh ... > log 2>&1 &)
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh)
cd /home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-14-punchthrough-shower
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
P=/ceph/users/yagil/muhlt/probe-v13-prod-v1
OUT=$2
if [ "$1" == "build" ]; then
  mkdir -p $OUT
  # only files whose job log ends "RUN END rc=0" (production still running); the list is recorded
  : > $OUT/files.txt
  for s in RelValSinglePiFlatPt0p7To10:Pions RelValMinBias_14TeV:MinBias RelValBsToMuMu_14TeV:BsToMuMu \
           RelValUpsilon1SToMuMu_14:Upsilon1S RelValEtaBToJpsiJpsi_14TeV:EtaBToJpsiJpsi; do
    d=${s%%:*}; l=${s##*:}; n=0
    for log in $P/$d/*.log; do
      if [ "$(tail -1 $log)" == "RUN END rc=0" ] && [ -f ${log%.log}.root ]; then
        if [ "$3" == "pilot" ] && [ $n -ge 1 ]; then continue; fi
        echo "$l=${log%.log}.root" >> $OUT/files.txt; n=$((n+1))
      fi
    done
  done
  python3 code/build.py $OUT $(cat $OUT/files.txt)
elif [ "$1" == "analyze" ]; then
  python3 code/analyze.py $OUT
fi
echo RUN END rc=$?
