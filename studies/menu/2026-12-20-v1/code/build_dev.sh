#!/bin/bash
# Development build of menu version 1 with the rho producer (20 Dec 2026), separate from menu-v1 so that running jobs keep their libraries.
# Packages: Muhlt and HLTPileup (symlinks to the repo), L1Trigger/Phase2L1GMT (barrel fix, copied from menu-v1), TOPCLUS package v2-fc1e835e62e
# of the hgcal thread (read-only copy from /ceph/users/yagil/shared/topclus). usage: build_dev.sh
S=/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-20-v1/code; B=/ceph/users/yagil/muhlt/menu-v1-dev; T=/ceph/users/yagil/shared/topclus/v2-fc1e835e62e/src
source /cvmfs/cms.cern.ch/cmsset_default.sh; mkdir -p $B; cd $B
[ -d CMSSW_20_1_0_pre5 ] || scram project CMSSW CMSSW_20_1_0_pre5
cd CMSSW_20_1_0_pre5/src
[ -e Muhlt ] || ln -s $S/Muhlt Muhlt; [ -e HLTPileup ] || ln -s $S/HLTPileup HLTPileup
[ -d L1Trigger ] || cp -r /ceph/users/yagil/muhlt/menu-v1/CMSSW_20_1_0_pre5/src/L1Trigger .
for p in CondFormats/HGCalObjects DataFormats/HGCalReco RecoTICL/Geometry RecoTICL/LayerClustering; do [ -d $p ] || { mkdir -p $(dirname $p); cp -r $T/$p $p; }; done
echo "TOPCLUS source: $T (copied $(date))" > $B/TOPCLUS_SOURCE.txt
eval $(scramv1 runtime -sh); nice -n 19 scram b -j 4; echo "BUILD rc=$?"
