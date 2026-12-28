#!/bin/bash
# muhlt area for the isolation option, 28 Dec 2026. CMSSW_20_1_0_pre7 with the code of the hltmenu pre7 area at c667d364702 (read only there). Local, no push.
set -e
W=/ceph/users/yagil/muhlt/muon-iso-2026-12-28; D=/ceph/users/yagil/hltmenu/pre7-full-2026-12-27/CMSSW_20_1_0_pre7/src
[ -e $W/CMSSW_20_1_0_pre7 ] && { echo "area exists"; exit 1; }
cd $W; source /cvmfs/cms.cern.ch/cmsset_default.sh; export SCRAM_ARCH=el8_amd64_gcc14
scramv1 project CMSSW CMSSW_20_1_0_pre7; cd CMSSW_20_1_0_pre7/src
git init -q .; git remote add origin $D; git remote set-url --push origin disabled
mkdir -p .git/objects/info .git/info; cp $D/.git/objects/info/alternates .git/objects/info/alternates
git fetch -q origin c667d364702 2>/dev/null || git fetch -q origin hltmenu-pre7-full-2026-12-27
git config core.sparsecheckout true; cp $D/.git/info/sparse-checkout .git/info/sparse-checkout
git checkout -q -b muhlt-iso-2026-12-28 c667d364702; git log --oneline -1 | cat; echo "END $(date)"
