#!/bin/bash
# probe-v13: build Muhlt (code/probe-v13) and the patched L1Trigger/Phase2L1GMT in the v13 area. Detach with setsid nohup nice -n 19.
cd /ceph/users/yagil/muhlt/v13/CMSSW_20_1_0_pre5/src && source /cvmfs/cms.cern.ch/cmsset_default.sh && eval `scramv1 runtime -sh`
date; scram b -j4; echo "BUILD END rc=$?"; date
