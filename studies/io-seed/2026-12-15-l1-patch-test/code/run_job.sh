#!/bin/bash
# l1-patch-test cmsRun job. All variants (released, fixed, c1, c2, c3, c4) run in the same job on the same events.
# usage: run_job.sh <job: lost | miss | minbias>
#   lost, miss: the 20 BsToMuMu events of studies/io-seed/2026-12-14-l1-fix-misses (out/inputs_<job>.txt, out/events_<job>.txt)
#   minbias:    the first 20 events of RelValMinBias_14TeV 001505d3-c952-49ad-821a-d7f30aced04c (first file by name, as stub-test-v2 f1)
# Output /ceph/users/yagil/muhlt/l1test/out-patch/<job>/<job>.root, log out/<job>.log in the study folder.
# Detach with code/launch.sh. One thread, OMP/OPENBLAS/MKL 1, CUDA_VISIBLE_DEVICES empty.
C=/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-15-l1-patch-test
M=/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-14-l1-fix-misses
O=/ceph/users/yagil/muhlt/l1test/out-patch/$1
mkdir -p $O
cd /ceph/users/yagil/muhlt/l1test/CMSSW_20_1_0_pre5_patch/src && source /cvmfs/cms.cern.ch/cmsset_default.sh && eval `scramv1 runtime -sh`
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=
cd $O
if [ "$1" == "minbias" ]; then
  ARGS="inputFiles=file:/ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5/RelValMinBias_14TeV/GEN-SIM-DIGI-RAW/PU_200X_mcRun4_realistic_v1_STD_D128_RegeneratedGS_PU_20261031_202411_RV37-v1/2830000/001505d3-c952-49ad-821a-d7f30aced04c.root maxEvents=20"
else
  ARGS="inputFiles=$(cat $M/out/inputs_$1.txt) events=$(cat $M/out/events_$1.txt)"
fi
{
date; echo "CMSSW_BASE $CMSSW_BASE"; echo "args $ARGS"
/usr/bin/time -v cmsRun $C/code/rerun_variants_cfg.py $ARGS outputFile=$O/$1.root
echo "RUN END rc=$?"
date
} > $C/out/$1.log 2>&1
