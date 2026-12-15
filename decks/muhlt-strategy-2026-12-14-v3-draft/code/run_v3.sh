#!/bin/bash
# v3 draft: remake the slide 2 plot and table numbers from the saved release-and-fakes tables. CPU, one process, seconds.
# Slide 3 still uses the v2 plot made by run.sh (unchanged).
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh); cd - > /dev/null
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
D=$(cd $(dirname $0)/.. && pwd)
nice -n 19 python3 $D/code/make_slide2_v3.py /home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-14-overall-eff-release-fakes/out/run-20261214-185144 $D/project/assets
