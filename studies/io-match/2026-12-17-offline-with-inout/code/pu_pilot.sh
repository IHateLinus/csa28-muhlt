#!/bin/bash
# cost of full offline muons with pileup 200. CPU only. usage: pu_pilot.sh <file> <events>
source /cvmfs/cms.cern.ch/cmsset_default.sh; S=$(cd $(dirname $0); pwd); cd /ceph/users/yagil/muhlt/kfseg-v1/CMSSW_20_1_0_pre5/src; eval $(scramv1 runtime -sh); export CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=1; o=/ceph/users/yagil/muhlt/offmu-v1/pu200/pilot
/usr/bin/time -v nice -n 19 cmsRun $S/offmu_cfg.py $o.root $2 $1 > $o.log 2>&1; echo "$(date) rc=$?"; grep -E "Elapsed|Maximum resident|User time" $o.log
