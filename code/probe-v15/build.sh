#!/bin/bash
# probe-v15 build area: Muhlt from code/probe-v15, L1Trigger/Phase2L1GMT copied from the v13 area, as for v14 (barrel stub eta fix). 4 threads.
source /cvmfs/cms.cern.ch/cmsset_default.sh; export SCRAM_ARCH=el8_amd64_gcc14
cd /ceph/users/yagil/muhlt/v15
[ -d CMSSW_20_1_0_pre5 ] || scramv1 project CMSSW CMSSW_20_1_0_pre5
cd CMSSW_20_1_0_pre5/src && eval `scramv1 runtime -sh`
[ -e L1Trigger ] || cp -r /ceph/users/yagil/muhlt/v13/CMSSW_20_1_0_pre5/src/L1Trigger .
[ -e Muhlt ] || ln -s /home/users/yagil/csa28/exchange/muhlt/code/probe-v15/Muhlt Muhlt
date; scram b -j4; echo "BUILD END rc=$?"; date
