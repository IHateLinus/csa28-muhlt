#!/bin/bash
# Type 2 check of the last two steps on the 8 files of check8 (22 Dec 2026): python reference with the final list, then final_compare.py.
O=/ceph/users/yagil/muhlt/menu-v1-type2-pre5/check8-type2-7a365db; C=/home/users/yagil/csa28/exchange/muhlt/studies/menu; P=/ceph/users/yagil/muhlt/probe-v15-prod-v1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
( source $C/../io-match/2026-12-15-light-standalone-build/code/env.sh
for d in $O/*_*/; do t=$(basename $d); s=${t%%_*}; u8=${t#*_}
  case $s in zmm) S=ZMM_14; L=ZMM;; bs) S=BsToMuMu_14TeV; L=BsToMuMu;; mb) S=MinBias_14TeV; L=MinBias;; esac
  f=$(ls $P/RelVal$S/$u8*.root); nice -n 19 python3 $C/2026-12-22-type2/code/ref_type2.py $f $O/refB_$t.txt $O/final_$t.txt $L > $O/refB_$t.log 2>&1; echo "$t rc=$?"
  cmp -s $O/refB_$t.txt $O/ref_$t.txt && echo "$t main output unchanged" || echo "$t main output DIFFERS"
done )
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/menu-v1-type2-pre5/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh)
A=""; for d in $O/*_*/; do t=$(basename $d); A="$A $d/out.root $O/final_$t.txt"; done
python3 $C/2026-12-22-type2/code/final_compare.py $A > $O/final_compare.txt 2>&1; echo "compare rc=$?"
