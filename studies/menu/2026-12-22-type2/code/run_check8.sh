#!/bin/bash
# Type 2 larger check, 22 Dec 2026. 8 files (the next ones in name order after the first check: 3 ZMM, 3 BsToMuMu, 2 MinBias).
# Per file one 1-thread C++ menu job (TYPE2=1 T2ALL=1 LOSTFIX=0 fixL1=1, all events) and one python reference (ref_type2.py on the probe ntuple).
# Then compare_type2.py over all 8. usage: run_check8.sh <tag>
TAG=$1; C=/home/users/yagil/csa28/exchange/muhlt/studies/menu; OUT=/ceph/users/yagil/muhlt/menu-v1-type2-pre5/check8-type2-$TAG
R=/ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5; P=/ceph/users/yagil/muhlt/probe-v15-prod-v1; V=GEN-SIM-DIGI-RAW/PU_200X_mcRun4_realistic_v1_STD_D128_RegeneratedGS_PU_20261031_202411_RV37-v1/2830000
L="zmm ZMM_14 04966f16-ed41-4d97-8473-2d57892cbf9b
zmm ZMM_14 06dce689-1f51-4bcf-9805-4222efa76219
zmm ZMM_14 0a6e824d-afbd-4870-9e1e-e04cc0a539b4
bs BsToMuMu_14TeV 01be2cce-a64f-4fb8-b8a8-2afccad24c73
bs BsToMuMu_14TeV 04ab7075-1035-46b1-8cc6-9ef4d90d2ec1
bs BsToMuMu_14TeV 0b990667-3cfc-45b3-a008-50b4614962ff
mb MinBias_14TeV 0076f946-f89a-49c7-97e8-5e750152f450
mb MinBias_14TeV 00b88287-5624-4bfb-aa96-132a5b783fb8"
mkdir -p $OUT; ARGS=""
while read t s u; do
  d=$OUT/${t}_${u:0:8}
  ( BUILD=/ceph/users/yagil/muhlt/menu-v1-type2-pre5/CMSSW_20_1_0_pre5 TYPE2=1 T2ALL=1 LOSTFIX=0 T2DUMP=$d/type2_dump.txt \
      $C/2026-12-20-v1/code/run_menu.sh $d $R/RelVal$s/$V/$u.root 1 -1 > $OUT/${t}_${u:0:8}.cpp.log 2>&1 ) &
  ( source $C/../io-match/2026-12-15-light-standalone-build/code/env.sh; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
    nice -n 19 python3 $C/2026-12-22-type2/code/ref_type2.py $P/RelVal$s/$u.root $OUT/ref_${t}_${u:0:8}.txt > $OUT/ref_${t}_${u:0:8}.log 2>&1; echo "END rc=$?" >> $OUT/ref_${t}_${u:0:8}.log ) &
  ARGS="$ARGS $d/type2_dump.txt $OUT/ref_${t}_${u:0:8}.txt"
done <<< "$L"
wait
echo "$(date) ALL DONE"
source $C/../io-match/2026-12-15-light-standalone-build/code/env.sh
python3 $C/2026-12-22-type2/code/compare_type2.py $ARGS > $OUT/compare.txt 2>&1; echo "compare rc=$?"
