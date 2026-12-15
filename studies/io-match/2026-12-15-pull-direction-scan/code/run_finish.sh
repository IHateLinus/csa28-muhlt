#!/bin/bash
# Finish the scan after the 13:31 restart (15 Dec 2026): endcap part (crashed on a label type in plab, fixed) and plots. 1 thread each.
# cd <study folder>; setsid nohup nice -n 19 bash code/run_finish.sh out/run-20261215-1320 > out/finish-<time>.log 2>&1 < /dev/null &
set -u
R=$1
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh); cd - > /dev/null
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
echo "$(date) START"
/usr/bin/time -v python3 code/endcap_lowpt.py $R > $R/endcap-v4.log 2>&1 & P1=$!
/usr/bin/time -v python3 code/plots_pd.py $R > $R/plots-v2.log 2>&1 & P2=$!
wait $P2; R2=$?; echo "$(date) plots rc=$R2"
wait $P1; R1=$?; echo "$(date) endcap rc=$R1"
