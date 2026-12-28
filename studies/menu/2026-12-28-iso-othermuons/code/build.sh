#!/bin/bash
# scram b of my area only, 12 threads. Nothing runs from this area while it builds.
W=/ceph/users/yagil/muhlt/muon-iso-2026-12-28; source $W/env.sh; cd $CMSSW_BASE/src
( echo "BUILD START $(date) $CMSSW_BASE"; nice -n 10 scram b -k -j 12 2>&1; echo "BUILD END rc $? $(date)" ) > $W/build.log 2>&1
