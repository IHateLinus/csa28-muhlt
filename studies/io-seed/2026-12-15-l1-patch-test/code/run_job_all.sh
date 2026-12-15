#!/bin/bash
# l1-patch-test part 3 (15 Dec 2026): all six variants on one whole RelVal pre5 file, then the CSV dump.
# usage: run_job_all.sh <sample short name> <RAW file path>
# EDM to /ceph/users/yagil/muhlt/l1test/out-patch/all/<sample>/<id>.root, dumps beside it, logs in /ceph/users/yagil/muhlt/l1test/out-patch/all/logs/.
C=/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-15-l1-patch-test
S=$1; F=$2; ID=$(basename $F .root)
O=/ceph/users/yagil/muhlt/l1test/out-patch/all/$S; L=/ceph/users/yagil/muhlt/l1test/out-patch/all/logs
mkdir -p $O $L
cd /ceph/users/yagil/muhlt/l1test/CMSSW_20_1_0_pre5_patch/src && source /cvmfs/cms.cern.ch/cmsset_default.sh && eval `scramv1 runtime -sh`
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=
cd $O
{
date; echo "CMSSW_BASE $CMSSW_BASE"; echo "input $F"
/usr/bin/time -v cmsRun $C/code/rerun_variants_cfg.py inputFiles=file:$F maxEvents=-1 outputFile=$O/$ID.root
rc=$?; echo "RUN END rc=$rc"
if [ $rc -eq 0 ]; then python3 $C/code/dump_variants.py $O $ID $O/$ID.root; echo "DUMP END rc=$?"; fi
date
} > $L/$S-$ID.log 2>&1
