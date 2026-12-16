#!/bin/bash
# run_probe.sh <outdir> <nevents> <nthreads> <file1,file2,...> [extra probe_cfg options, v9, e.g. bypassRelsMin=127]
# Runs the muhlt probe ntuple on CPU, low priority. Called detached (setsid nohup) with a log file.
set -e
OUT=$1; NEV=$2; NTH=$3; FILES=$4
shift 4
export CUDA_VISIBLE_DEVICES=""
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src
eval `scramv1 runtime -sh`
mkdir -p $OUT
cd $OUT
date
/usr/bin/time -v nice -n 15 cmsRun /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src/Muhlt/Probe/test/probe_cfg.py \
  inputFiles=$FILES maxEvents=$NEV nThreads=$NTH outputFile=$OUT/probe.root "$@"
date
