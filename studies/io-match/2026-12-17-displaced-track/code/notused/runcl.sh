#!/bin/bash
# tracker clusters of one displaced and one prompt gun file. usage: runcl.sh
source /cvmfs/cms.cern.ch/cmsset_default.sh; D=/ceph/users/yagil/muhlt/kfseg-v1; S=$(cd $(dirname $0); pwd); cd $D/CMSSW_20_1_0_pre5/src; eval $(scramv1 runtime -sh)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=; O=/ceph/users/yagil/muhlt/displaced-track-v1/clusters; mkdir -p $O
nice -n 19 cmsRun $S/clusters_cfg.py $D/runs/gun50/pt30-100-1-slots.txt $O/displaced 1 - /ceph/users/yagil/muhlt/displaced-gun-50cm/pt30-100-1/digi.root > $O/displaced.log 2>&1; echo "displaced rc=$?"
nice -n 19 cmsRun $S/clusters_cfg.py $D/runs/prompt/pt2-40-1-slots.txt $O/prompt 1 - /ceph/users/yagil/muhlt/prompt-gun-2to40/pt2-40-1/digi.root > $O/prompt.log 2>&1; echo "prompt rc=$?"
