#!/bin/bash
# One 1-thread CPU timing job. usage: bash run_one.sh <today|new> <tag> <maxEvents>
set -u
CHAIN=$1; TAG=$2; N=$3
H=/home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-15-two-chains
C=/ceph/users/yagil/muhlt/timing-two-chains
O=$H/out/$TAG; mkdir -p $O $C/$TAG
D=/ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5/RelValBsToMuMu_14TeV/GEN-SIM-DIGI-RAW/PU_200X_mcRun4_realistic_v1_STD_D128_RegeneratedGS_PU_20261031_202411_RV37-v1/2830000
IN=file:$D/00916ac8-620f-4370-8ab7-ce7fa6aae2a3.root,file:$D/01be2cce-a64f-4fb8-b8a8-2afccad24c73.root,file:$D/04ab7075-1035-46b1-8cc6-9ef4d90d2ec1.root
cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src && source /cvmfs/cms.cern.ch/cmsset_default.sh && eval $(scramv1 runtime -sh)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= PYTHONDONTWRITEBYTECODE=1
cd $C/$TAG
echo "$(date) RUN START $CHAIN $TAG host $(hostname) nice $(nice) cpu: $(grep -m1 'model name' /proc/cpuinfo) load: $(cat /proc/loadavg)"
/usr/bin/time -v cmsRun $H/code/${CHAIN}_cfg.py inputFiles=$IN maxEvents=$N jsonOut=$O/timing.json rootOut=$C/$TAG/out.root
RC=$?
echo "$(date) RUN END rc=$RC load: $(cat /proc/loadavg)"
