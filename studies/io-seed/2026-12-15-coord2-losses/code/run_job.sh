#!/bin/bash
# coord2-losses: one job, the 14 events, fix and c1 with verbose TPS log. Output /ceph/users/yagil/muhlt/l1test/coord2-losses/.
C=/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-15-coord2-losses
O=/ceph/users/yagil/muhlt/l1test/coord2-losses; mkdir -p $O
cd /ceph/users/yagil/muhlt/l1test/CMSSW_20_1_0_pre5_patch/src && source /cvmfs/cms.cern.ch/cmsset_default.sh && eval `scramv1 runtime -sh`
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=
cd $O
{ date; /usr/bin/time -v cmsRun $C/code/rerun_fix_c1_verbose_cfg.py inputFiles=$(cat $C/out/inputs.txt) events=$(cat $C/out/events.txt) maxEvents=-1 outputFile=$O/losses.root; echo "RUN END rc=$?"; date; } > $O/job.log 2>&1
