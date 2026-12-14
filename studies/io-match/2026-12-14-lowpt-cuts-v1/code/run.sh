#!/bin/bash
# usage: run.sh build | analyze   (detached, nice 19, 1 thread, from the study folder)
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh)
cd /home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-14-lowpt-cuts-v1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
P=/ceph/users/yagil/muhlt/probe-v11b-pilot; MB=/ceph/users/yagil/muhlt/probe-v11b-minbias-v1/RelValMinBias_14TeV
if [ "$1" == "build" ]; then
python3 code/build.py out BsToMuMu=$P/bstomumu_numEvent500.root SingleMuPt10=$P/singlemupt10_numEvent500.root ZMM=$P/zmm_numEvent500.root \
  $(for f in $MB/*.root; do echo MinBias=$f; done)
elif [ "$1" == "analyze" ]; then
python3 code/analyze.py out
fi
echo RUN END rc=$?
