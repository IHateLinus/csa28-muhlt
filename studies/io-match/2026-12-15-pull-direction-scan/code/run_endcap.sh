#!/bin/bash
# endcap_lowpt.py alone, 1 thread. usage: run_endcap.sh <run dir> <log>
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh); cd - > /dev/null
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
/usr/bin/time -v python3 code/endcap_lowpt.py $1 > $2 2>&1; echo "$(date) RUN END rc=$?" >> $2
