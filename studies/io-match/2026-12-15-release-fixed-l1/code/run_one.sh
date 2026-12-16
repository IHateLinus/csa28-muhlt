#!/bin/bash
# one 1-thread CPU job. usage: run_one.sh <outdir> <dataset> <file id> <fixL1 0|1>. Runs the odd events of the file, writes <id>.root and <id>.npz
D=$1; DS=$2; ID=$3; FIX=$4
S=/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-15-release-fixed-l1
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd /ceph/users/yagil/muhlt/v14/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh)
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p $D; cd $D
IN=$(find /ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5/$DS -name "$ID.root" | head -1)
echo "$(date) RUN START $DS $ID fixL1=$FIX input $IN"
/usr/bin/time -v cmsRun $S/code/release_cfg.py inputFiles=file:$IN maxEvents=-1 fixL1=$FIX rootOut=$ID.root eventsFrom=/ceph/users/yagil/muhlt/probe-v14-prod-v1/$DS/$ID.root && python3 $S/code/to_npz.py $ID.root $ID.npz
RC=$?  # kept before $(date), which resets $?
echo "$(date) RUN END rc=$RC"
