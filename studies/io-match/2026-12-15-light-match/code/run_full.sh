#!/bin/bash
# after the direction cut, run the light matching on all BsToMuMu and MinBias files of the v14 production (1 thread)
cd /home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-15-light-match
until grep -q 'DIRCUT END' ../2026-12-15-direction-cut/out/full.log; do sleep 30; done
grep 'BsToMuMu \|MinBias ' ../2026-12-15-direction-cut/out/full-list.txt > out/full-list.txt; wc -l out/full-list.txt
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/v14/CMSSW_20_1_0_pre5/src; eval $(scramv1 runtime -sh); cd - >/dev/null
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 code/light_match.py out/full out/full-list.txt; echo "LIGHT END rc=$?"
