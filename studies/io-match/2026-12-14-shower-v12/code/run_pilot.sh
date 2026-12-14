#!/bin/bash
# probe-v12 pilot (14 Dec 2026): one cmsRun of the probe on one file, same arguments as the v11b production.
# usage: run_pilot.sh <version v12|v11b> <sample tag> <input file> <maxEvents>
# v12 runs from /ceph/users/yagil/muhlt/v12/CMSSW_20_1_0_pre5 with code/probe-v12; v11b (timing and memory reference
# only, no rebuild) runs from the production area with code/Muhlt. Output /ceph/users/yagil/muhlt/probe-v12-pilot/.
# Peak memory from /usr/bin/time -v.
V=$1; TAG=$2; IN=$3; N=$4
REPO=/home/users/yagil/csa28/exchange/muhlt
OUT=/ceph/users/yagil/muhlt/probe-v12-pilot
if [ "$V" == "v12" ]; then AREA=/ceph/users/yagil/muhlt/v12/CMSSW_20_1_0_pre5; CFG=$REPO/code/probe-v12/Muhlt/Probe/test/probe_cfg.py
elif [ "$V" == "v11b" ]; then AREA=/ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5; CFG=$REPO/code/Muhlt/Probe/test/probe_cfg.py
else echo "unknown version $V"; exit 1; fi
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd $AREA/src && eval $(scramv1 runtime -sh)
mkdir -p $OUT && cd $OUT
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
echo "START $(date)"
/usr/bin/time -v cmsRun $CFG inputFiles=file:$IN maxEvents=$N outputFile=$V-$TAG.root ioMaxAbsDx=50 nThreads=1
echo "RUN END rc=$? $(date)"
