#!/bin/bash
# MinBias, PU200, selected events, 2 threads. usage: runmb.sh <list number>
source /cvmfs/cms.cern.ch/cmsset_default.sh; D=/ceph/users/yagil/muhlt/kfseg-v1; S=$(cd $(dirname $0); pwd); cd $D/CMSSW_20_1_0_pre5/src; eval $(scramv1 runtime -sh)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=; O=/ceph/users/yagil/muhlt/displaced-track-v1/mb
nice -n 19 cmsRun $S/disptrk_cfg.py $O/mb$1.txt $O/mb$1 2 $O/mb$1-ev.txt $(cat $D/runs/minbias/minbias-$1-files.txt) > $O/mb$1.log 2>&1; rc=$?; echo "$(date) mb$1 rc=$rc tracks $(wc -l < $O/mb$1-tracks.txt)"
