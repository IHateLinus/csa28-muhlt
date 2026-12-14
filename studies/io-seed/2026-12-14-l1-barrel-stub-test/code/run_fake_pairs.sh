#!/bin/bash
# l1-barrel-stub-test: fake_pairs.py on both samples, output out/fake_pairs.txt. Detach with setsid nohup nice -n 19.
C=/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-14-l1-barrel-stub-test
cd /ceph/users/yagil/muhlt/l1test/CMSSW_20_1_0_pre5/src && source /cvmfs/cms.cern.ch/cmsset_default.sh && eval `scramv1 runtime -sh`
{ date; for s in SingleMuPt100 SingleMuPt10; do python3 $C/code/fake_pairs.py $C/out/$s $s; done; echo "END rc=$?"; } > $C/out/fake_pairs.txt 2>&1
