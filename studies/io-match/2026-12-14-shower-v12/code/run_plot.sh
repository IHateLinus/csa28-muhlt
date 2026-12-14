#!/bin/bash
# probe-v12 pilot: sanity checks and plot only (14 Dec 2026).
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cd /home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-14-shower-v12/out
python3 /home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-14-shower-v12/code/shower_pilot.py /ceph/users/yagil/muhlt/probe-v12-pilot/v12-bs-00916ac8-n100_numEvent100.root /ceph/users/yagil/muhlt/probe-v12-pilot/v12-mb-001505d3-n100_numEvent100.root /home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-14-shower-v12/out
echo "PLOT END rc=$?"
