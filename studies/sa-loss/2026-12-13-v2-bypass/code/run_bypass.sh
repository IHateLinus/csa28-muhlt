#!/bin/bash
# usage: run_bypass.sh <tag> <input edm files comma list>
cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5-gmtbypass/src && source /cvmfs/cms.cern.ch/cmsset_default.sh && eval `scramv1 runtime -sh`
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
D=/tmp/claude-31008/s/599367624097/scratchpad/sa-loss
mkdir -p $D/out-bypass; cd $D/out-bypass
date
/usr/bin/time -v cmsRun $D/code/bypass_cfg.py inputFiles=$2 outputFile=$D/out-bypass/bypass-$1.root
echo "RUN END rc=$?"
date
