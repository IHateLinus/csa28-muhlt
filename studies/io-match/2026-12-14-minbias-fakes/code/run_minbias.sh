#!/bin/bash
# MinBias PU200 probe-v11b ntuples (runner code/jobs/probe_v11b_minbias_v1.sh), only jobs whose log ends "RUN END rc=0".
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh); cd -
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
D=/ceph/users/yagil/muhlt/probe-v11b-minbias-v1/RelValMinBias_14TeV
ARGS=""
for l in $D/*.log; do
  if [ "$(tail -1 $l)" == "RUN END rc=0" ]; then ARGS="$ARGS MinBias=${l%.log}.root"; else echo "SKIP (not rc=0): $l: $(tail -1 $l)"; fi
done
echo "inputs:$ARGS"
/usr/bin/time -v python3 code/minbias_fakes.py out/minbias $ARGS
/usr/bin/time -v python3 code/analyze.py out
echo RUN END rc=$?
