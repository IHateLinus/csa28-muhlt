#!/bin/bash
# displaced gun, one job per file, 1 thread each. usage: rungun.sh <file name, e.g. pt3-10-1> ...
source /cvmfs/cms.cern.ch/cmsset_default.sh; D=/ceph/users/yagil/muhlt/kfseg-v1; S=$(cd $(dirname $0); pwd); cd $D/CMSSW_20_1_0_pre5/src; eval $(scramv1 runtime -sh)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=; O=/ceph/users/yagil/muhlt/displaced-track-v1/gun; mkdir -p $O
for n in "$@"; do nice -n 19 cmsRun $S/disptrk_cfg.py $D/runs/gun50/$n-slots.txt $O/$n 1 - /ceph/users/yagil/muhlt/displaced-gun-50cm/$n/digi.root > $O/$n.log 2>&1; rc=$?; echo "$(date) $n rc=$rc tracks $(wc -l < $O/$n-tracks.txt)"; done
