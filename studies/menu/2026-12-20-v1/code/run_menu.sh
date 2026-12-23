#!/bin/bash
# one 1-thread menu job (menu_cfg.py). Default since 21 Dec 2026: build menu-v1-v3rho, hgcal tower rho on (RHO=1 RHOHG=1). usage: run_menu.sh <outdir> <input file or root:// URL> <fixL1 0|1> <maxEvents>
D=$1; IN=$2; FIX=$3; N=$4
case $IN in root://*) SRC=$IN ;; *) SRC=file:$IN ;; esac   # an xrootd URL is passed as is
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd ${BUILD:-/ceph/users/yagil/muhlt/menu-v1-v3rho/CMSSW_20_1_0_pre5}/src && eval $(scramv1 runtime -sh)
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p $D; cd $D
echo "$(date) RUN START $IN fixL1=$FIX maxEvents=$N"
/usr/bin/time -v nice -n 19 cmsRun /home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-20-v1/code/menu_cfg.py inputFiles=$SRC maxEvents=$N fixL1=$FIX rootOut=out.root debugKeep=${DBG:-0} testDepthIso=${TDI:-0} keepTopclus=${KTC:-0} rho=${RHO:-1} rhoAll=${RHOALL:-0} rhoHgcal=${RHOHG:-1} skipEvents=${SKIP:-0} fixVariants=${FIXVAR:-0} lostFixes=${LOSTFIX:-1} type2=${TYPE2:-0} type2Dump=${T2DUMP:-} type2All=${T2ALL:-0} morePaths=${MORE:-0}
RC=$?
echo "$(date) RUN END rc=$RC"
