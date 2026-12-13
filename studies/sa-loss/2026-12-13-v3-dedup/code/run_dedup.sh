#!/bin/bash
# gmt-dedup: usage run_dedup.sh <tag> <input edm files comma list>
cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5-gmtbypass/src && source /cvmfs/cms.cern.ch/cmsset_default.sh && eval `scramv1 runtime -sh`
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
D=/tmp/claude-31008/s/599367624097/scratchpad/gmt-dedup
cd $D/out
date
/usr/bin/time -v cmsRun $D/code/dedup_cfg.py inputFiles=$2 outputFile=$D/out/dedup-$1.root
echo "RUN END rc=$?"
date
