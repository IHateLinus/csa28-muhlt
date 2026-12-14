#!/bin/bash
# Question A: accepted second tracks next to real prompt muons, probe-v11b signal pilot files.
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh); cd -
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
P=/ceph/users/yagil/muhlt/probe-v11b-pilot
/usr/bin/time -v python3 code/dup_near_muons.py out/dup_near_muons SingleMuPt10=$P/singlemupt10_numEvent500.root SingleMuPt100=$P/singlemupt100_numEvent500.root ZMM=$P/zmm_numEvent500.root BsToMuMu=$P/bstomumu_numEvent500.root
echo RUN END rc=$?
