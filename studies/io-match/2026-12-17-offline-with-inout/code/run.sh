#!/bin/bash
# usage: run.sh <gun folder> <label> <file name> <events>   4 threads, low priority
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/kfseg-v1/CMSSW_20_1_0_pre5/src; eval $(scramv1 runtime -sh); export CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=1
o=/ceph/users/yagil/muhlt/offmu-v1/$2/$3; nice -n 19 cmsRun $(dirname $0)/offmu_cfg.py $o.root $4 /ceph/users/yagil/muhlt/$1/$3/digi.root > $o.log 2>&1; echo "$(date) $2 $3 rc=$?"
