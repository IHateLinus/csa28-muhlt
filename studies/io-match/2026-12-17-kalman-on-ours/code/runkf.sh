#!/bin/bash
# Kalman fit on one gun file, one thread. usage: runkf.sh <gun50|prompt> <file name, e.g. pt30-100-1> <slots|all> <iterations> [tag]
source /cvmfs/cms.cern.ch/cmsset_default.sh; D=/ceph/users/yagil/muhlt/kfseg-v1; S=$(cd $(dirname $0); pwd); cd $D/CMSSW_20_1_0_pre5/src; eval $(scramv1 runtime -sh)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=
G=/ceph/users/yagil/muhlt/displaced-gun-50cm; [ $1 = prompt ] && G=/ceph/users/yagil/muhlt/prompt-gun-2to40
W=$D/runs/$1; o=$W/$2-$3-kf$4$5; nice -n 19 cmsRun $S/kfseg_cfg.py $W/$2-$3.txt $o.txt $4 $G/$2/digi.root > $o.log 2>&1; echo "$1 $2 $3 rc=$? lines $(wc -l < $o.txt) of $(wc -l < $W/$2-$3.txt)"
