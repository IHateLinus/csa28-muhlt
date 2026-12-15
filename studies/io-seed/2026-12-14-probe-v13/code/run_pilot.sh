#!/bin/bash
# probe-v13 pilot (14 Dec 2026): one cmsRun of the probe on one file, same arguments as the v12 production (ioMaxAbsDx=50).
# usage: run_pilot.sh <version v13|v12> <tag> <input file> <maxEvents>
# v13 runs from /ceph/users/yagil/muhlt/v13/CMSSW_20_1_0_pre5 with code/probe-v13; v12 (reference for branch identity,
# timing and memory, no rebuild) runs from /ceph/users/yagil/muhlt/v12/CMSSW_20_1_0_pre5 with code/probe-v12.
# Output /ceph/users/yagil/muhlt/probe-v13-pilot/<version>-<tag>_numEvent<N>.root. Peak memory from /usr/bin/time -v.
# Detach with: setsid nohup nice -n 19 run_pilot.sh ... > log 2>&1 < /dev/null &
V=$1; TAG=$2; IN=$3; N=$4
REPO=/home/users/yagil/csa28/exchange/muhlt
OUT=/ceph/users/yagil/muhlt/probe-v13-pilot
if [ "$V" == "v13" ]; then AREA=/ceph/users/yagil/muhlt/v13/CMSSW_20_1_0_pre5; CFG=$REPO/code/probe-v13/Muhlt/Probe/test/probe_cfg.py
elif [ "$V" == "v12" ]; then AREA=/ceph/users/yagil/muhlt/v12/CMSSW_20_1_0_pre5; CFG=$REPO/code/probe-v12/Muhlt/Probe/test/probe_cfg.py
else echo "unknown version $V"; exit 1; fi
export CUDA_VISIBLE_DEVICES=""
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd $AREA/src && eval $(scramv1 runtime -sh)
mkdir -p $OUT && cd $OUT
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
echo "START $(date) CMSSW_BASE $CMSSW_BASE"
/usr/bin/time -v cmsRun $CFG inputFiles=file:$IN maxEvents=$N outputFile=$V-$TAG.root ioMaxAbsDx=50 nThreads=1
echo "RUN END rc=$? $(date)"
