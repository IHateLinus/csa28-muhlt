#!/bin/bash
# All jobs of the duplicate test, never more than four 1-thread CPU jobs together: 2 that make inputs, 2 module-only.
A=/ceph/users/yagil/muhlt/onemuonperl1-2026-12-26; H=$(dirname $(readlink -f $0)); S=/ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5
R=/ceph/users/yagil/hltmenu/muon-default-2026-12-23-v1/run
for s in BsToMuMu EtaBToJpsiJpsi; do
  F=$(ls $S/RelVal${s}_14TeV/*/*/*/*.root | head -n 1)
  setsid nohup $H/run_inputs.sh $s 500 $F > $A/logs/$s.log 2>&1 < /dev/null &
done
chain() { for s in "$@"; do $H/run_modonly.sh $s $(ls $R/ours-fixL1_$s/out*.root) > $A/logs/$s.log 2>&1; done; }
export -f chain; export H R A
setsid nohup bash -c "chain zpmm ttbar_p1 zmm" > /dev/null 2>&1 < /dev/null &
setsid nohup bash -c "chain qcdmu80to120 ttbar_p2 wmunu qcdmu50to80" > /dev/null 2>&1 < /dev/null &
