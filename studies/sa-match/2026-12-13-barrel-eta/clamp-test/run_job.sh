#!/bin/bash
# clamp-test job. usage: run_job.sh <released|clamped> <tag> <maxEvents>
# released: plain area CMSSW_20_1_0_pre5 (no L1Trigger changes). clamped: CMSSW_20_1_0_pre5-ktheta (ktheta.diff).
# Inputs: the 5 RelValSingleMuPt10 PU200 D128 files of sa-loss jobs A-f1-f2a and B-f2bcd (the 500 events).
case $1 in
  released) AREA=/ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5 ;;
  clamped)  AREA=/ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5-ktheta ;;
  *) echo "unknown variant $1"; exit 1 ;;
esac
cd $AREA/src && source /cvmfs/cms.cern.ch/cmsset_default.sh && eval `scramv1 runtime -sh`
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
C=/home/users/yagil/csa28/exchange/muhlt/studies/sa-match/2026-12-13-barrel-eta/clamp-test
O=/ceph/users/yagil/muhlt/ktheta-clamp-test
S=/ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5/RelValSingleMuPt10/GEN-SIM-DIGI-RAW/PU_200X_mcRun4_realistic_v1_STD_D128_RegeneratedGS_PU_20261031_202411_RV37-v1/2830000
IN=file:$S/006d5f7d-ed8e-4f89-b868-55aed026d67c.root,file:$S/01b6f87e-307c-4130-b090-f9aa94e5a445.root,file:$S/02c5218a-9ea3-43cf-8993-ff946b6167ac.root,file:$S/051d2f88-7b7c-449e-8a63-76edafdcd936.root,file:$S/09bc107e-e194-45f4-b4a4-1334a082fb4f.root
cd $O
date; echo "area $AREA"; echo "CMSSW_BASE $CMSSW_BASE"
/usr/bin/time -v cmsRun $C/rerun_l1mu_stubs_cfg.py inputFiles=$IN maxEvents=$3 outputFile=$O/$1-$2.root
echo "RUN END rc=$?"
date
