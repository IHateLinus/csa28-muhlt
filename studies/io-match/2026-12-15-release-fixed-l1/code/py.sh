#!/bin/bash
# run a python script of this study in the CMSSW environment, 1 thread. usage: py.sh <script> <args>
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/v14/CMSSW_20_1_0_pre5/src; eval $(scramv1 runtime -sh)
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
cd /home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-15-release-fixed-l1/code && python3 "$@"
