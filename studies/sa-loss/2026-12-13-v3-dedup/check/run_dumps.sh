#!/bin/bash
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5-gmtbypass/src && eval `scramv1 runtime -sh`
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
D=/tmp/claude-31008/s/599367624097/scratchpad/check-dedup
F=/tmp/claude-31008/s/599367624097/scratchpad/gmt-dedup/out
P=/ceph/users/yagil/muhlt/probe-v7
cd $D



for s in singlemu-500 zmm-260 ttbar-200; do python3 $D/dump_edm.py $F/dedup-$s.root $D/edm-$s.pkl; done
echo DONE
