#!/bin/bash
# io-seed fake seeds (14 Dec 2026): build the per-seed table, then the tables and plots. usage: run.sh
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
D=$HOME/csa28/exchange/muhlt/studies/io-seed/2026-12-14-fakeseeds
N=/ceph/users/yagil/muhlt/probe-v11b-pilot
echo "== start $(date)"
if [ "$1" != "report" ]; then
python3 $D/code/fakeseeds.py $D/out SingleMuPt10=$N/singlemupt10_numEvent500.root SingleMuPt100=$N/singlemupt100_numEvent500.root \
  ZMM=$N/zmm_numEvent500.root BsToMuMu=$N/bstomumu_numEvent500.root || { echo "exit $? $(date)"; exit 1; }
fi
python3 $D/code/report.py $D/out
echo "exit $? $(date)"
