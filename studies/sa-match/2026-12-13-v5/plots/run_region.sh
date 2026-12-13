#!/bin/bash
# usage: ./run_region.sh   (cmsenv python, CPU, about 1 to 2 minutes)
cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src && source /cvmfs/cms.cern.ch/cmsset_default.sh && eval `scramv1 runtime -sh`
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cd /home/users/yagil/csa28/exchange/muhlt/studies/sa-match/2026-12-13-v5/plots
nice -n 19 python3 sa_window_plots_region.py /home/users/yagil/csa28/exchange/muhlt/studies/sa-match/2026-12-13-v5/plots barrel,overlap,endcap
