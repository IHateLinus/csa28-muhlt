#!/bin/bash
# l1-patch-test: run a python step in the CMSSW env of the patched area, one thread, with a log.
# usage: run_py.sh <log file> <script> [args...]
LOG=$1; shift
cd /ceph/users/yagil/muhlt/l1test/CMSSW_20_1_0_pre5_patch/src && source /cvmfs/cms.cern.ch/cmsset_default.sh && eval `scramv1 runtime -sh`
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=
cd /home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-15-l1-patch-test
nice -n 19 python3 "$@" > $LOG 2>&1
echo "rc=$?" >> $LOG
