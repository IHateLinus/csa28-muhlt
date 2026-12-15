#!/bin/bash
# Remake the slide plots of this draft from the saved overall-efficiency tables. CPU, one process, seconds.
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh); cd - > /dev/null
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
D=$(cd $(dirname $0)/.. && pwd)
nice -n 19 python3 $D/code/make_plots.py /home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-14-overall-eff/out/run-20261214-1743 $D/project/assets
