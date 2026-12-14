#!/bin/bash
# Question B: pileup reuse. MinBias probe-v11b (5 files) and the 4 probe-v11b signal pilot files.
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh); cd -
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
D=/ceph/users/yagil/muhlt/probe-v11b-minbias-v1/RelValMinBias_14TeV
P=/ceph/users/yagil/muhlt/probe-v11b-pilot
ARGS=""
for f in $D/*.root; do ARGS="$ARGS MinBias=$f"; done
/usr/bin/time -v python3 code/pileup_reuse.py out/pileup_reuse $ARGS SingleMuPt10=$P/singlemupt10_numEvent500.root SingleMuPt100=$P/singlemupt100_numEvent500.root ZMM=$P/zmm_numEvent500.root BsToMuMu=$P/bstomumu_numEvent500.root
echo RUN END rc=$?
