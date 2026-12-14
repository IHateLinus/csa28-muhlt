#!/bin/bash
# Run both stages of the io |dx| cut-options study (14 Dec 2026). Tables to tables/, results to results/.
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cd /home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-14-cut-options
[ "$1" = "stage2" ] || python3 code/make_tables.py tables SingleMuPt10=/ceph/users/yagil/muhlt/probe-v11b-pilot/singlemupt10_numEvent500.root SingleMuPt100=/ceph/users/yagil/muhlt/probe-v11b-pilot/singlemupt100_numEvent500.root ZMM=/ceph/users/yagil/muhlt/probe-v11b-pilot/zmm_numEvent500.root BsToMuMu=/ceph/users/yagil/muhlt/probe-v11b-pilot/bstomumu_numEvent500.root || exit 1
python3 code/cut_options.py tables results
echo "RUN END rc=$?"
