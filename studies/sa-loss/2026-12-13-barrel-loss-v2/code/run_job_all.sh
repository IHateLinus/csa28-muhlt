#!/bin/bash
# barrel-loss-v2 job on ALL events (denominators). usage: run_job_all.sh <singlemu|zmm>
# Same config as run_job.sh (released code, KMTF verbose); the verbose log goes to /ceph (large), a copy of the job log tail to the study logs.
AREA=/ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5
cd $AREA/src && source /cvmfs/cms.cern.ch/cmsset_default.sh && eval `scramv1 runtime -sh`
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
C=/home/users/yagil/csa28/exchange/muhlt/studies/sa-loss/2026-12-13-barrel-loss-v2/code
O=/ceph/users/yagil/muhlt/barrel-loss-v2
cd $O
case $1 in
  singlemu)
    S=/ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5/RelValSingleMuPt10/GEN-SIM-DIGI-RAW/PU_200X_mcRun4_realistic_v1_STD_D128_RegeneratedGS_PU_20261031_202411_RV37-v1/2830000
    IN=file:$S/006d5f7d-ed8e-4f89-b868-55aed026d67c.root,file:$S/01b6f87e-307c-4130-b090-f9aa94e5a445.root,file:$S/02c5218a-9ea3-43cf-8993-ff946b6167ac.root,file:$S/051d2f88-7b7c-449e-8a63-76edafdcd936.root,file:$S/09bc107e-e194-45f4-b4a4-1334a082fb4f.root ;;
  zmm)
    S=/ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5/RelValZMM_14/GEN-SIM-DIGI-RAW/PU_200X_mcRun4_realistic_v1_STD_D128_RegeneratedGS_PU_20261031_202411_RV37-v1/2830000
    IN=file:$S/005e14a0-d8bf-49dc-9609-3d1c8983653d.root,file:$S/0120e5aa-f334-4ee1-a074-e9819002b2be.root,file:$S/026f9992-2b32-4ad9-ab1e-b60f9570cfe1.root ;;
  *) echo "unknown sample $1"; exit 1 ;;
esac
date; echo "CMSSW_BASE $CMSSW_BASE"
/usr/bin/time -v cmsRun $C/rerun_l1mu_verbose_cfg.py inputFiles=$IN maxEvents=-1 outputFile=$O/$1-all.root > $O/$1-all-verbose.log 2>&1
echo "RUN END rc=$?"
tail -n 40 $O/$1-all-verbose.log
date
