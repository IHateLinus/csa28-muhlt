#!/bin/bash
# probe-v14 pilot: one cmsRun. usage: run_pilot.sh <tag> <input file> <maxEvents> <ioMaxAbsDx> <ioMinMatches>
OUT=/ceph/users/yagil/muhlt/probe-v14-pilot; mkdir -p $OUT
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/v14/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh); cd $OUT
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
echo "START $(date)"
/usr/bin/time -v cmsRun /home/users/yagil/csa28/exchange/muhlt/code/probe-v14/Muhlt/Probe/test/probe_cfg.py inputFiles=file:$2 maxEvents=$3 outputFile=$1.root ioMaxAbsDx=$4 ioMinMatches=$5 nThreads=1
echo "RUN END rc=$? $(date)"
