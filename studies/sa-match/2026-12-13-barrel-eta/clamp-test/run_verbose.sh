#!/bin/bash
# clamp-test verbose KMTF: clamped (ktheta area) then released (plain area), one after the other, one job at a time.
# usage: run_verbose.sh <events list, e.g. 1:11:1028,1:11:1083,1:40:3977,1:83:8254>
C=/home/users/yagil/csa28/exchange/muhlt/studies/sa-match/2026-12-13-barrel-eta/clamp-test
O=/ceph/users/yagil/muhlt/ktheta-clamp-test
S=/ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5/RelValSingleMuPt10/GEN-SIM-DIGI-RAW/PU_200X_mcRun4_realistic_v1_STD_D128_RegeneratedGS_PU_20261031_202411_RV37-v1/2830000
IN=file:$S/006d5f7d-ed8e-4f89-b868-55aed026d67c.root,file:$S/01b6f87e-307c-4130-b090-f9aa94e5a445.root,file:$S/02c5218a-9ea3-43cf-8993-ff946b6167ac.root,file:$S/051d2f88-7b7c-449e-8a63-76edafdcd936.root,file:$S/09bc107e-e194-45f4-b4a4-1334a082fb4f.root
EV=$1
source /cvmfs/cms.cern.ch/cmsset_default.sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for v in clamped released; do
  case $v in
    clamped)  AREA=/ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5-ktheta ;;
    released) AREA=/ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5 ;;
  esac
  (cd $AREA/src && eval `scramv1 runtime -sh` && cd $O && date && echo "variant $v CMSSW_BASE $CMSSW_BASE events $EV" && \
   cmsRun $C/kmtf_verbose_cfg.py inputFiles=$IN eventsToProcess=$EV outputFile=$O/verbose-$v.root; echo "RUN END rc=$?"; date) > $C/verbose-$v.log 2>&1
done
