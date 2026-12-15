#!/bin/bash
# l1-barrel-stub-test-v2 job (copy of the v1 run_job.sh, paths changed only). usage: run_job.sh <tag> <maxEvents> <input file>
# Detach with: setsid nohup nice -n 19 run_job.sh ... &   Output /ceph/users/yagil/muhlt/l1test/out-v2/<tag>.root, log out/<tag>.log
# Config: code/rerun_tkmu_cfg.py, an unchanged copy of the v1 study config ((a) released, (b) barrelTpsEtaFromZ True, same job).
C=/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-14-l1-barrel-stub-test-v2
O=/ceph/users/yagil/muhlt/l1test/out-v2
cd /ceph/users/yagil/muhlt/l1test/CMSSW_20_1_0_pre5/src && source /cvmfs/cms.cern.ch/cmsset_default.sh && eval `scramv1 runtime -sh`
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cd $O
{
date; echo "CMSSW_BASE $CMSSW_BASE"; echo "input $3"
/usr/bin/time -v cmsRun $C/code/rerun_tkmu_cfg.py inputFiles=file:$3 maxEvents=$2 outputFile=$O/$1.root
echo "RUN END rc=$?"
date
} > $C/out/$1.log 2>&1
