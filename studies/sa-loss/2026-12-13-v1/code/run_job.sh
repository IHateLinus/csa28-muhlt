#!/bin/bash
# usage: run_job.sh <tag> <maxEvents> <inputFiles comma list> [eventsToProcess list]
cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src && source /cvmfs/cms.cern.ch/cmsset_default.sh && eval `scramv1 runtime -sh`
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
D=/tmp/claude-31008/s/599367624097/scratchpad/sa-loss
cd $D/out
date
EXTRA=""
[ -n "$4" ] && EXTRA="eventsToProcess=$4"
/usr/bin/time -v cmsRun $D/code/rerun_l1mu_cfg.py inputFiles=$3 maxEvents=$2 outputFile=$D/out/rerun-$1.root $EXTRA
echo "RUN END rc=$?"
date
