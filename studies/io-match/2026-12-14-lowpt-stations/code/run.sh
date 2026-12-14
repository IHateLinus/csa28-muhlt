#!/bin/bash
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh); cd /home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-14-lowpt-stations
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 code/stations.py out BsToMuMu=/ceph/users/yagil/muhlt/probe-v11b-pilot/bstomumu_numEvent500.root MinBias=/ceph/users/yagil/muhlt/probe-v11b-minbias-v1/RelValMinBias_14TeV/001505d3-c952-49ad-821a-d7f30aced04c.root MinBias=/ceph/users/yagil/muhlt/probe-v11b-minbias-v1/RelValMinBias_14TeV/0076f946-f89a-49c7-97e8-5e750152f450.root MinBias=/ceph/users/yagil/muhlt/probe-v11b-minbias-v1/RelValMinBias_14TeV/00b88287-5624-4bfb-aa96-132a5b783fb8.root MinBias=/ceph/users/yagil/muhlt/probe-v11b-minbias-v1/RelValMinBias_14TeV/00cea687-4097-4b75-807f-d15f58deee6f.root MinBias=/ceph/users/yagil/muhlt/probe-v11b-minbias-v1/RelValMinBias_14TeV/00d6030b-6372-4749-a8b1-cecb2211c2e9.root
echo RUN END rc=$?
