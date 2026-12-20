#!/bin/bash
# one 1-thread FWLite pass over one sample. usage: run.sh <sample> <tag>
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/menu-v1/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh)
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
S=/home/users/yagil/csa28/exchange/muhlt/studies/vertex/2026-12-20-seeded-pv
echo "$(date) START $1"; nice -n 19 python3 $S/code/zpv.py /ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5/$1 $S/out/zpv_$2.csv; echo "$(date) END rc=$?"
