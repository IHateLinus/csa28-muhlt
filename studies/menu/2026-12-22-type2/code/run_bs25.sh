#!/bin/bash
# Type 2 check on 25 more BsToMuMu files (22 Dec 2026): per file one 1-thread C++ menu job (TYPE2=1 T2ALL=1 LOSTFIX=0 fixL1=1, all events,
# as check8) and one python reference with the final list. At most NP C++ jobs at once (default 20); the python runs one at a time beside them.
# Then compare_type2.py (standalones) and final_compare.py (type 2 muons). usage: run_bs25.sh <tag> [NP]
TAG=$1; NP=${2:-20}; C=/home/users/yagil/csa28/exchange/muhlt/studies/menu; OUT=/ceph/users/yagil/muhlt/menu-v1-type2-pre5/bs25-type2-$TAG
R=/ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5/RelValBsToMuMu_14TeV/GEN-SIM-DIGI-RAW/PU_200X_mcRun4_realistic_v1_STD_D128_RegeneratedGS_PU_20261031_202411_RV37-v1/2830000
P=/ceph/users/yagil/muhlt/probe-v15-prod-v1/RelValBsToMuMu_14TeV; L=$C/2026-12-22-type2/code/bs25_files.txt
mkdir -p $OUT; export OUT R C
cpp() { u=$1; d=$OUT/bs_${u:0:8}; BUILD=/ceph/users/yagil/muhlt/menu-v1-type2-pre5/CMSSW_20_1_0_pre5 TYPE2=1 T2ALL=1 LOSTFIX=0 T2DUMP=$d/type2_dump.txt \
  $C/2026-12-20-v1/code/run_menu.sh $d $R/$u.root 1 -1 > $OUT/bs_${u:0:8}.cpp.log 2>&1; echo "cpp ${u:0:8} done"; }
export -f cpp
( source $C/../io-match/2026-12-15-light-standalone-build/code/env.sh; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
  while read u; do nice -n 19 python3 $C/2026-12-22-type2/code/ref_type2.py $P/$u.root $OUT/ref_bs_${u:0:8}.txt $OUT/final_bs_${u:0:8}.txt BsToMuMu > $OUT/ref_bs_${u:0:8}.log 2>&1; echo "py ${u:0:8} rc=$?"; done < $L ) &
xargs -P $NP -I{} bash -c 'cpp {}' < $L
wait
echo "$(date) ALL DONE"
A=""; B=""; while read u; do t=bs_${u:0:8}; A="$A $OUT/$t/type2_dump.txt $OUT/ref_$t.txt"; B="$B $OUT/$t/out.root $OUT/final_$t.txt"; done < $L
( source $C/../io-match/2026-12-15-light-standalone-build/code/env.sh; python3 $C/2026-12-22-type2/code/compare_type2.py $A > $OUT/compare.txt 2>&1; echo "compare rc=$?" )
( source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/menu-v1-type2-pre5/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh); python3 $C/2026-12-22-type2/code/final_compare.py $B > $OUT/final_compare.txt 2>&1; echo "final compare rc=$?" )
