#!/bin/bash
# l1-barrel-stub-test: build the patched L1Trigger/Phase2L1GMT in the separate area. Detach with setsid nohup nice -n 19.
cd /ceph/users/yagil/muhlt/l1test/CMSSW_20_1_0_pre5/src && source /cvmfs/cms.cern.ch/cmsset_default.sh && eval `scramv1 runtime -sh`
date; scram b -j4; echo "BUILD END rc=$?"; date
