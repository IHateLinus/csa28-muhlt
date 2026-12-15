#!/bin/bash
# build area of the light matching, separate from the probe areas
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/light
[ -d CMSSW_20_1_0_pre5 ] || scram project CMSSW CMSSW_20_1_0_pre5
cd CMSSW_20_1_0_pre5/src; [ -e Muhlt ] || ln -s /home/users/yagil/csa28/exchange/muhlt/code/light-match/Muhlt Muhlt
eval $(scramv1 runtime -sh); scram b -j 4; echo "BUILD rc=$?"
