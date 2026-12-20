#!/bin/bash
# build area of the menu version 1, our modules on top of the release. usage: build.sh
S=/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-20-v1/code
source /cvmfs/cms.cern.ch/cmsset_default.sh; mkdir -p /ceph/users/yagil/muhlt/menu-v1; cd /ceph/users/yagil/muhlt/menu-v1
[ -d CMSSW_20_1_0_pre5 ] || scram project CMSSW CMSSW_20_1_0_pre5
cd CMSSW_20_1_0_pre5/src; [ -e Muhlt ] || ln -s $S/Muhlt Muhlt
eval $(scramv1 runtime -sh); nice -n 19 scram b -j 4; echo "BUILD rc=$?"
