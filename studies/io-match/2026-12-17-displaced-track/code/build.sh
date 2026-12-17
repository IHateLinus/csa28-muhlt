#!/bin/bash
# builds the plugins beside the Kalman one. usage: build.sh
source /cvmfs/cms.cern.ch/cmsset_default.sh; S=$(cd $(dirname $0); pwd); cd /ceph/users/yagil/muhlt/kfseg-v1/CMSSW_20_1_0_pre5/src; mkdir -p Muhlt; cp -r $S/Muhlt/DispTrk Muhlt/; eval $(scramv1 runtime -sh); nice -n 19 scram b -j 4
