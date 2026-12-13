#!/bin/bash
# barrel-loss-v2 job. usage: run_job.sh <singlemu|zmm>
# Reruns GMT stubs, KMTF, forward translator and SA cleaner (released code, CMSSW_20_1_0_pre5) with KMTF verbose,
# on the events with a lost prompt barrel muon (lists from studies/sa-loss/2026-12-13-barrel-loss/barrel_<sample>.csv).
AREA=/ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5
cd $AREA/src && source /cvmfs/cms.cern.ch/cmsset_default.sh && eval `scramv1 runtime -sh`
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
C=/home/users/yagil/csa28/exchange/muhlt/studies/sa-loss/2026-12-13-barrel-loss-v2/code
O=/ceph/users/yagil/muhlt/barrel-loss-v2
mkdir -p $O; cd $O
case $1 in
  singlemu)
    S=/ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5/RelValSingleMuPt10/GEN-SIM-DIGI-RAW/PU_200X_mcRun4_realistic_v1_STD_D128_RegeneratedGS_PU_20261031_202411_RV37-v1/2830000
    IN=file:$S/006d5f7d-ed8e-4f89-b868-55aed026d67c.root,file:$S/01b6f87e-307c-4130-b090-f9aa94e5a445.root,file:$S/02c5218a-9ea3-43cf-8993-ff946b6167ac.root,file:$S/051d2f88-7b7c-449e-8a63-76edafdcd936.root,file:$S/09bc107e-e194-45f4-b4a4-1334a082fb4f.root
    EV=1:11:1016,1:11:1023,1:11:1061,1:11:1067,1:11:1068,1:11:1070,1:11:1094,1:40:3901,1:40:3946,1:40:3961,1:40:3971,1:40:3983,1:42:4103,1:42:4118,1:42:4126,1:42:4138,1:42:4141,1:42:4160,1:42:4198,1:80:7903,1:80:7918,1:80:7970,1:80:7973,1:80:7997,1:83:8216,1:83:8255,1:83:8260,1:83:8278 ;;
  zmm)
    S=/ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5/RelValZMM_14/GEN-SIM-DIGI-RAW/PU_200X_mcRun4_realistic_v1_STD_D128_RegeneratedGS_PU_20261031_202411_RV37-v1/2830000
    IN=file:$S/005e14a0-d8bf-49dc-9609-3d1c8983653d.root,file:$S/0120e5aa-f334-4ee1-a074-e9819002b2be.root,file:$S/026f9992-2b32-4ad9-ab1e-b60f9570cfe1.root
    EV=1:114:11310,1:114:11311,1:114:11312,1:114:11314,1:114:11321,1:114:11329,1:114:11337,1:114:11388,1:114:11398,1:116:11505,1:116:11514,1:116:11525,1:116:11582,1:116:11586,1:116:11589,1:117:11605,1:117:11632,1:117:11644,1:117:11650,1:117:11668,1:117:11697 ;;
  *) echo "unknown sample $1"; exit 1 ;;
esac
date; echo "CMSSW_BASE $CMSSW_BASE"
/usr/bin/time -v cmsRun $C/rerun_l1mu_verbose_cfg.py inputFiles=$IN eventsToProcess=$EV maxEvents=-1 outputFile=$O/$1-lost.root
echo "RUN END rc=$?"
date
