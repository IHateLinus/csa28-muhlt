#!/bin/bash
cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src && source /cvmfs/cms.cern.ch/cmsset_default.sh && eval `scramv1 runtime -sh`
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
W=/tmp/claude-31008/s/599367624097/scratchpad/check-bypass2
D=/tmp/claude-31008/s/599367624097/scratchpad/sa-loss/out-bypass
cd $W
for s in singlemu-500 zmm-300 ttbar-f2 ttbar-f3; do
  python3 $W/code/dump_sa.py $D/bypass-$s-v2.root $W/data/$s
done
