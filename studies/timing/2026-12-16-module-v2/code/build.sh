#!/bin/bash
# own build area of this study, only our one module on top of the release
S=/home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-16-module-v2/code
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/two-paths-v2
[ -d CMSSW_20_1_0_pre5 ] || scram project CMSSW CMSSW_20_1_0_pre5
cd CMSSW_20_1_0_pre5/src; [ -e Muhlt ] || ln -s $S/Muhlt Muhlt
eval $(scramv1 runtime -sh); nice -n 19 scram b -j 4; echo "BUILD rc=$?"
