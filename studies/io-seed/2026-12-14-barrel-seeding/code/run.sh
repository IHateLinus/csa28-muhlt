#!/bin/bash
# usage: run.sh build|analyze   (run detached, nice 19, 1 thread; from any folder)
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh)
cd /home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-14-barrel-seeding
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
P=/ceph/users/yagil/muhlt/probe-v11b-pilot; Q=/ceph/users/yagil/muhlt/probe-v11b-prod-v1
if [ "$1" == "build" ]; then
  ARGS="BsToMuMu=$P/bstomumu_numEvent500.root SingleMuPt10=$P/singlemupt10_numEvent500.root SingleMuPt100=$P/singlemupt100_numEvent500.root ZMM=$P/zmm_numEvent500.root"
  # production files: only those whose log ends with "RUN END rc=0" (listed in out/prod_files_used.txt)
  : > out/prod_files_used.txt
  for d in RelValWToMuNu_14TeV:WToMuNu RelValZMM_14:ZMM RelValSingleMuPt1000:SingleMuPt1000; do
    for l in $Q/${d%%:*}/*.log; do
      if [ "$(tail -1 $l)" == "RUN END rc=0" ] && [ -f ${l%.log}.root ]; then ARGS="$ARGS ${d##*:}=${l%.log}.root"; echo ${l%.log}.root >> out/prod_files_used.txt; fi
    done
  done
  python3 code/build.py out $ARGS
elif [ "$1" == "analyze" ]; then
  python3 code/analyze.py out
fi
echo RUN END rc=$?
