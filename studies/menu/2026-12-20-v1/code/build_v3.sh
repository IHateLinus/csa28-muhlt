#!/bin/bash
# Build of menu version 1 with hgcal's tower rho (21 Dec 2026). A. Yagil's decision "keep pf rho, use muhly tower rho, hgcal owner drop unused calo rho",
# plan agreed 07:4x PT (relayed by the HLT menu session). Packages: Muhlt (symlink to the repo), L1Trigger/Phase2L1GMT (copied from menu-v1),
# TOPCLUS package v3-61e32d021dd of the hgcal thread with HgcalTowerRhoProducer (read-only copy from /ceph/users/yagil/shared/topclus).
# Our HLTPileup/TowerRho is left out, so the plugin is defined once. usage: build_v3.sh
S=/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-20-v1/code; B=/ceph/users/yagil/muhlt/menu-v1-v3rho; T=/ceph/users/yagil/shared/topclus/v3-61e32d021dd/src
[ -d $T ] || { echo "missing $T"; exit 1; }
source /cvmfs/cms.cern.ch/cmsset_default.sh; mkdir -p $B; cd $B
[ -d CMSSW_20_1_0_pre5 ] || scram project CMSSW CMSSW_20_1_0_pre5
cd CMSSW_20_1_0_pre5/src
[ -e Muhlt ] || ln -s $S/Muhlt Muhlt
[ -d L1Trigger ] || cp -r /ceph/users/yagil/muhlt/menu-v1/CMSSW_20_1_0_pre5/src/L1Trigger .
for p in CondFormats/HGCalObjects DataFormats/HGCalReco RecoTICL/Geometry RecoTICL/LayerClustering; do [ -d $p ] || { mkdir -p $(dirname $p); cp -r $T/$p $p; chmod -R u+w $p; }; done
echo "TOPCLUS source: $T (copied $(date))" > $B/TOPCLUS_SOURCE.txt
eval $(scramv1 runtime -sh); nice -n 19 scram b -j 4; echo "BUILD rc=$?"
