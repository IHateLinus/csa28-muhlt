#!/bin/bash
# One 1-thread CPU job. usage: run_one.sh <R|N> <bs|mb> <tag> <events>. R is the unchanged configuration of the two-chains study (today_cfg.py).
set -u
P=$1; S=$2; TAG=$1-$2-$3; N=$4
H=/home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-15-two-paths-consistent; C=/ceph/users/yagil/muhlt/two-paths-consistent/jobs; O=$H/out/timing/$TAG; mkdir -p $O $C/$TAG
B=/ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5; E=GEN-SIM-DIGI-RAW/PU_200X_mcRun4_realistic_v1_STD_D128_RegeneratedGS_PU_20261031_202411_RV37-v1/2830000
if [ $S = bs ]; then D=$B/RelValBsToMuMu_14TeV/$E; F="00916ac8-620f-4370-8ab7-ce7fa6aae2a3 01be2cce-a64f-4fb8-b8a8-2afccad24c73 04ab7075-1035-46b1-8cc6-9ef4d90d2ec1"
else D=$B/RelValMinBias_14TeV/$E; F="001505d3-c952-49ad-821a-d7f30aced04c 0076f946-f89a-49c7-97e8-5e750152f450 00b88287-5624-4bfb-aa96-132a5b783fb8"; fi
IN=$(for f in $F; do printf "file:$D/$f.root,"; done); IN=${IN%,}
if [ $P = R ]; then CFG=/home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-15-two-chains/code/today_cfg.py; else CFG=$H/code/n_cfg.py; fi
cd /ceph/users/yagil/muhlt/two-paths-consistent/CMSSW_20_1_0_pre5/src && source /cvmfs/cms.cern.ch/cmsset_default.sh && eval $(scramv1 runtime -sh)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= PYTHONDONTWRITEBYTECODE=1
cd $C/$TAG
echo "$(date) RUN START $TAG host $(hostname) nice $(nice) arch $SCRAM_ARCH load: $(cat /proc/loadavg)"
/usr/bin/time -v cmsRun $CFG inputFiles=$IN maxEvents=$N jsonOut=$O/timing.json rootOut=$C/$TAG/out.root
echo "$(date) RUN END rc=$? load: $(cat /proc/loadavg)"
