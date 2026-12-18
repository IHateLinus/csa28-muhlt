#!/bin/bash
# one Kalman pass from our fit, as runmb.sh of 2026-12-17-kalman-on-ours. usage: runsig.sh <sample> <list number>
source /cvmfs/cms.cern.ch/cmsset_default.sh; D=/ceph/users/yagil/muhlt/kfseg-v1; K=~/csa28/exchange/muhlt/studies/io-match/2026-12-17-kalman-on-ours/code; cd $D/CMSSW_20_1_0_pre5/src; eval $(scramv1 runtime -sh)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=; o=/ceph/users/yagil/muhlt/combined-v1/sig/$1-$2
nice -n 19 cmsRun $K/kfseg_cfg.py $o.txt $o-kf1.txt 1 0 0 $(cat $o-files.txt) > $o-kf1.log 2>&1; rc=$?; echo "$(date) $1 $2 rc=$rc lines $(wc -l < $o-kf1.txt) of $(wc -l < $o.txt)"
