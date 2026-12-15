#!/bin/bash
# one 1-thread CPU timing job of the light matching. usage: run_timing.sh <tag> <events>
D=/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-15-light-match; O=$D/out/timing/$1; mkdir -p $O
I=/ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5/RelValBsToMuMu_14TeV/GEN-SIM-DIGI-RAW/PU_200X_mcRun4_realistic_v1_STD_D128_RegeneratedGS_PU_20261031_202411_RV37-v1/2830000
IN=file:$I/00916ac8-620f-4370-8ab7-ce7fa6aae2a3.root,file:$I/01be2cce-a64f-4fb8-b8a8-2afccad24c73.root,file:$I/04ab7075-1035-46b1-8cc6-9ef4d90d2ec1.root
cd /ceph/users/yagil/muhlt/light/CMSSW_20_1_0_pre5/src; source /cvmfs/cms.cern.ch/cmsset_default.sh; eval $(scramv1 runtime -sh)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= PYTHONDONTWRITEBYTECODE=1
cd /ceph/users/yagil/muhlt/light
cmsRun /home/users/yagil/csa28/exchange/muhlt/code/light-match/Muhlt/LightMatch/test/light_cfg.py inputFiles=$IN maxEvents=$2 jsonOut=$O/timing.json; echo "RUN END rc=$?"
