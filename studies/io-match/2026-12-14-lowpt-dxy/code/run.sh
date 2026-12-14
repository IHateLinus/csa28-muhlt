#!/bin/bash
# usage: run.sh   (start detached: setsid nohup nice -n 19 bash code/run.sh > out/run.log 2>&1 &)
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh)
cd /home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-14-lowpt-dxy
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 code/dxy.py /home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-14-lowpt-cuts-v1/out out
echo RUN END rc=$?
