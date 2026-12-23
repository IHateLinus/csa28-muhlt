#!/bin/bash
# Build of a plain-pre5 area for the type 2 port (22 Dec 2026). His go, relayed by the master 18:22 PT, "yes to muhlt plan, go with first build".
# Same packages as studies/menu/2026-12-20-v1/code/build_v3.sh (menu-v1-v3rho): Muhlt symlinked to the repo, L1Trigger/Phase2L1GMT from menu-v1,
# TOPCLUS v3-61e32d021dd of hgcal (read-only copy). Plain pre5, so hltGeneralTracks equal those of the probe ntuples that the python read. usage: build_type2.sh
S=/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-20-v1/code; B=/ceph/users/yagil/muhlt/menu-v1-type2-pre5; T=/ceph/users/yagil/shared/topclus/v3-61e32d021dd/src
[ -d $T ] || { echo "missing $T"; exit 1; }
source /cvmfs/cms.cern.ch/cmsset_default.sh; mkdir -p $B; cd $B
[ -d CMSSW_20_1_0_pre5 ] || scram project CMSSW CMSSW_20_1_0_pre5
cd CMSSW_20_1_0_pre5/src
[ -e Muhlt ] || ln -s $S/Muhlt Muhlt
[ -d L1Trigger ] || cp -r /ceph/users/yagil/muhlt/menu-v1/CMSSW_20_1_0_pre5/src/L1Trigger .
for p in CondFormats/HGCalObjects DataFormats/HGCalReco RecoTICL/Geometry RecoTICL/LayerClustering; do [ -d $p ] || { mkdir -p $(dirname $p); cp -r $T/$p $p; chmod -R u+w $p; }; done
echo "TOPCLUS source: $T (copied $(date)). Muhlt -> $S/Muhlt" > $B/SOURCE.txt
eval $(scramv1 runtime -sh); nice -n 19 scram b -j 4; echo "BUILD rc=$?"
