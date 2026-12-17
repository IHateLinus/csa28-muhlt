#!/bin/bash
# all files of one sample in one job. usage: runall.sh <gun50|prompt> <slots|all> <iterations>
source /cvmfs/cms.cern.ch/cmsset_default.sh; D=/ceph/users/yagil/muhlt/kfseg-v1; S=$(cd $(dirname $0); pwd); cd $D/CMSSW_20_1_0_pre5/src; eval $(scramv1 runtime -sh)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=
G=/ceph/users/yagil/muhlt/displaced-gun-50cm; [ $1 = prompt ] && G=/ceph/users/yagil/muhlt/prompt-gun-2to40
W=$D/runs/$1; mkdir -p $W/v2; o=$W/v2/$2-kf$3; cat $W/pt*-$2.txt > $o-in.txt; nice -n 19 cmsRun $S/kfseg_cfg.py $o-in.txt $o.txt $3 $G/pt*/digi.root > $o.log 2>&1; echo "$(date) $1 $2 $3 rc=$? lines $(wc -l < $o.txt) of $(wc -l < $o-in.txt)"
