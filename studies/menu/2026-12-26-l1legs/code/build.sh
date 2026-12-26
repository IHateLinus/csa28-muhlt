#!/bin/bash
# own area for l1Matched (V5): Muhlt/PromptMuons and Muhlt/TrackIso of our repo. 3 threads. The area of the duplicate test is not touched, its jobs still run.
A=/ceph/users/yagil/muhlt/l1legs-2026-12-26; S=/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-20-v1/code/Muhlt
source /cvmfs/cms.cern.ch/cmsset_default.sh; export SCRAM_ARCH=el8_amd64_gcc14; mkdir -p $A/logs; cd $A
[ -d CMSSW_20_1_0_pre5 ] || scramv1 project CMSSW CMSSW_20_1_0_pre5
cd CMSSW_20_1_0_pre5/src && mkdir -p Muhlt && cp -r $S/PromptMuons $S/TrackIso Muhlt/ && eval $(scramv1 runtime -sh) && nice -n 19 scram b -j 3; echo "BUILD rc $?"
