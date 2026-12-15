#!/bin/bash
# coord2-sign: one job, 2 BsToMuMu files (00916ac8, 01be2cce, 215 events), fix and c1 with verbose TPS log, in the own area
# /ceph/users/yagil/muhlt/l1test/CMSSW_20_1_0_pre5_signcheck (copy of CMSSW_20_1_0_pre5_patch taken 15 Dec 09:25 after its part-4 build;
# the part-4 switches default to off, so fix and c1 behave as in part 3). Output /ceph/users/yagil/muhlt/l1test/coord2-sign/.
C=/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-15-coord2-sign
O=/ceph/users/yagil/muhlt/l1test/coord2-sign; mkdir -p $O
cd /ceph/users/yagil/muhlt/l1test/CMSSW_20_1_0_pre5_signcheck/src && source /cvmfs/cms.cern.ch/cmsset_default.sh && eval `scramv1 runtime -sh`
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=
cd $O
{ date; echo "CMSSW_BASE $CMSSW_BASE"; /usr/bin/time -v cmsRun $C/code/rerun_fix_c1_verbose_cfg.py inputFiles=$(cat $C/out/inputs.txt) maxEvents=-1 outputFile=$O/sign.root; echo "RUN END rc=$?"
  python3 $C/code/dump_variants.py $O sign $O/sign.root; echo "DUMP END rc=$?"; date; } > $O/job.log 2>&1
