#!/bin/bash
# l1-patch-test, unselected run: all six variants on the stub-test-v2 inputs (first 100 events of each file).
# usage: run_job_unsel.sh <tag: BsToMuMu-f1-100 | BsToMuMu-f2-100 | MinBias-f1-100>
# Input from studies/io-seed/2026-12-14-l1-barrel-stub-test-v2/out/input_<tag>.txt. Output
# /ceph/users/yagil/muhlt/l1test/out-patch/unselected/<tag>/, log out-unselected/<tag>.log in the study folder.
C=/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-15-l1-patch-test
V2=/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-14-l1-barrel-stub-test-v2
O=/ceph/users/yagil/muhlt/l1test/out-patch/unselected/$1
mkdir -p $O $C/out-unselected
cd /ceph/users/yagil/muhlt/l1test/CMSSW_20_1_0_pre5_patch/src && source /cvmfs/cms.cern.ch/cmsset_default.sh && eval `scramv1 runtime -sh`
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=
cd $O
{
date; echo "CMSSW_BASE $CMSSW_BASE"; echo "input $(cat $V2/out/input_$1.txt)"
/usr/bin/time -v cmsRun $C/code/rerun_variants_cfg.py inputFiles=file:$(cat $V2/out/input_$1.txt) maxEvents=100 outputFile=$O/$1.root
echo "RUN END rc=$?"
date
} > $C/out-unselected/$1.log 2>&1
