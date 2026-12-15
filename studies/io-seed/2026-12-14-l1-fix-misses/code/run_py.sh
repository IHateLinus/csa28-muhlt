#!/bin/bash
# l1-fix-misses: run a python step in the l1test CMSSW environment (copy of stub-test v1 run_py.sh, unchanged).
# usage: run_py.sh <log> <script> [args...]   Detach with: setsid nohup nice -n 19 run_py.sh ... &
LOG=$1; shift
cd /ceph/users/yagil/muhlt/l1test/CMSSW_20_1_0_pre5/src && source /cvmfs/cms.cern.ch/cmsset_default.sh && eval `scramv1 runtime -sh`
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
{ date; echo "python3 $*"; python3 "$@"; echo "PY END rc=$?"; date; } > $LOG 2>&1
