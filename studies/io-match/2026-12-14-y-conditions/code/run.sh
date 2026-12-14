#!/bin/bash
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh); cd -
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 code/y_conditions.py out SingleMuPt10=/ceph/users/yagil/muhlt/probe-v11b-pilot/singlemupt10_numEvent500.root SingleMuPt100=/ceph/users/yagil/muhlt/probe-v11b-pilot/singlemupt100_numEvent500.root ZMM=/ceph/users/yagil/muhlt/probe-v11b-pilot/zmm_numEvent500.root BsToMuMu=/ceph/users/yagil/muhlt/probe-v11b-pilot/bstomumu_numEvent500.root
echo RUN END rc=$?
