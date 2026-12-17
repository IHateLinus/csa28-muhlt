#!/bin/bash
# one Kalman pass started from our fit, MinBias, one thread. usage: runmb.sh <list number>
source /cvmfs/cms.cern.ch/cmsset_default.sh; D=/ceph/users/yagil/muhlt/kfseg-v1; S=$(cd $(dirname $0); pwd); cd $D/CMSSW_20_1_0_pre5/src; eval $(scramv1 runtime -sh)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=
o=$D/runs/minbias/minbias-$1; nice -n 19 cmsRun $S/kfseg_cfg.py $o.txt $o-kf1.txt 1 0 0 $(cat $o-files.txt) > $o-kf1.log 2>&1; echo "$(date) minbias $1 rc=$? lines $(wc -l < $o-kf1.txt) of $(wc -l < $o.txt)"
