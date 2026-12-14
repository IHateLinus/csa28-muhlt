#!/bin/bash
# io-seed v1 (14 Dec 2026): run io_seed.py on the four probe-v11b-pilot samples, one after the other.
# usage: run.sh   (writes out/<sample>/ and out/run.log)
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
D=$HOME/csa28/exchange/muhlt/studies/io-seed/2026-12-14-v1
N=/ceph/users/yagil/muhlt/probe-v11b-pilot
for S in singlemupt10 singlemupt100 zmm bstomumu; do
  case $S in singlemupt10) L=SingleMuPt10 ;; singlemupt100) L=SingleMuPt100 ;; zmm) L=ZMM ;; bstomumu) L=BsToMuMu ;; esac
  echo "== $S $(date)"
  python3 $D/code/io_seed.py $N/${S}_numEvent500.root $D/out/$S "$L (probe-v11b-pilot)" > $D/out/$S.log 2>&1
  echo "exit $? $(date)"
done
