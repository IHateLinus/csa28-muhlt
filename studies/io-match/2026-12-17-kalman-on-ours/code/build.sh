#!/bin/bash
# builds the plugin in its own area. usage: build.sh
source /cvmfs/cms.cern.ch/cmsset_default.sh; D=/ceph/users/yagil/muhlt/kfseg-v1; S=$(cd $(dirname $0); pwd); mkdir -p $D; cd $D
[ -d CMSSW_20_1_0_pre5 ] || scramv1 project CMSSW CMSSW_20_1_0_pre5
cd CMSSW_20_1_0_pre5/src; mkdir -p Muhlt; cp -r $S/Muhlt/KFSeg Muhlt/; eval $(scramv1 runtime -sh); nice -n 19 scram b -j 4
