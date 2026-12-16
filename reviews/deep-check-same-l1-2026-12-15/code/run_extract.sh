#!/bin/bash
# 8 single-thread processes, nice 19
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/v14/CMSSW_20_1_0_pre5/src; eval $(scramv1 runtime -sh)
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
D=/home/users/yagil/csa28/exchange/muhlt/reviews/deep-check-same-l1-2026-12-15
cat /home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-15-direction-cut/out/full-list.txt | xargs -P 8 -L 1 sh -c 'nice -n 19 python3 '$D'/code/extract.py $0 $1 '$D'/out/perfile' > $D/logs/extract.log 2>&1
echo END >> $D/logs/extract.log
