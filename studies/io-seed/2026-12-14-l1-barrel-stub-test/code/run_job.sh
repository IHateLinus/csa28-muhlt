#!/bin/bash
# l1-barrel-stub-test job. usage: run_job.sh <tag> <maxEvents> <input file>
# Detach with: setsid nohup nice -n 19 run_job.sh ... &   Output /ceph/users/yagil/muhlt/l1test/out/<tag>.root, log out/<tag>.log
C=/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-14-l1-barrel-stub-test
O=/ceph/users/yagil/muhlt/l1test/out
cd /ceph/users/yagil/muhlt/l1test/CMSSW_20_1_0_pre5/src && source /cvmfs/cms.cern.ch/cmsset_default.sh && eval `scramv1 runtime -sh`
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cd $O
{
date; echo "CMSSW_BASE $CMSSW_BASE"; echo "input $3"
/usr/bin/time -v cmsRun $C/code/rerun_tkmu_cfg.py inputFiles=file:$3 maxEvents=$2 outputFile=$O/$1.root
echo "RUN END rc=$?"
date
} > $C/out/$1.log 2>&1
