#!/bin/bash
# One 1-thread CPU job making the inputs, then the module-only job on them. usage: run_inputs.sh <tag> <maxEvents> <file> [<file> ...]
T=$1; N=$2; shift 2; A=/ceph/users/yagil/muhlt/onemuonperl1-2026-12-26; O=$A/inputs/$T
H=/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-26-duplicates/code; mkdir -p $O
( source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/menu-v1-type2-pre5/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh); cd $O
export CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
F=(); for f in "$@"; do F+=("inputFiles=file:$f"); done
echo "INPUTS START $(date) $T $N ${F[*]}"
/usr/bin/time -v nice -n 19 cmsRun $H/inputs_cfg.py "${F[@]}" maxEvents=$N fixL1=1 type2=1 type2All=1 rootOut=in.root; rc=$?
echo "INPUTS END $(date) rc $rc"; exit $rc ) || exit 1
$H/run_modonly.sh $T $O/in.root MUHLT
