#!/bin/bash
# count_gen.py on up to 25 files of each RelVal pre5 sample, one process each
source /home/users/yagil/csa28/hltmenu/rates-2026-12-26/env.sh; H=$(dirname $(dirname $(readlink -f $0))); S=/ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5
for s in RelValBsToMuMu_14TeV RelValEtaBToJpsiJpsi_14TeV RelValUpsilon1SToMuMu_14 RelValWToMuNu_14TeV RelValZMM_14 RelValZpToMM_m6000_14TeV RelValTTbar_14TeV RelValSingleMuPt1000; do
  setsid nohup nice -n 19 timeout 1500 python3 $H/code/count_gen.py $s $(find $S/$s -name '*.root' | sort | head -25) > $H/out/gen_$s.txt 2>&1 &
done
