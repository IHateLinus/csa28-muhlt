#!/bin/bash
# l1-fix-misses cmsRun job (from stub-test-v2 run_job.sh; config code/rerun_tkmu_verbose_cfg.py).
# usage: run_job.sh <job name: lost or miss>
# Reads out/inputs_<job>.txt and out/events_<job>.txt (make_event_lists.py).
# Writes /ceph/users/yagil/muhlt/l1test/out-misses/<job>/<job>.root and tps.log there (MessageLogger file); cmsRun log out/<job>.log.
# Detach with: setsid nohup nice -n 19 run_job.sh <job> > /dev/null 2>&1 < /dev/null &
C=/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-14-l1-fix-misses
O=/ceph/users/yagil/muhlt/l1test/out-misses/$1
mkdir -p $O
cd /ceph/users/yagil/muhlt/l1test/CMSSW_20_1_0_pre5/src && source /cvmfs/cms.cern.ch/cmsset_default.sh && eval `scramv1 runtime -sh`
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=
cd $O
{
date; echo "CMSSW_BASE $CMSSW_BASE"; echo "inputs $(cat $C/out/inputs_$1.txt)"; echo "events $(cat $C/out/events_$1.txt)"
/usr/bin/time -v cmsRun $C/code/rerun_tkmu_verbose_cfg.py inputFiles=$(cat $C/out/inputs_$1.txt) events=$(cat $C/out/events_$1.txt) outputFile=$O/$1.root
echo "RUN END rc=$?"
date
} > $C/out/$1.log 2>&1
