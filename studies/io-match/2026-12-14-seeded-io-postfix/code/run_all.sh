#!/bin/bash
# Redo the whole seeded inside-out post-fix study on every finished probe v13 file (log ends "RUN END rc=0").
# Rerun when the production ends. Each run writes a new folder out/run-<yyyymmdd-HHMM>; nothing is overwritten or deleted.
# Start it detached from the study folder:
#   cd ~/csa28/exchange/muhlt/studies/io-match/2026-12-14-seeded-io-postfix
#   setsid nohup nice -n 19 bash code/run_all.sh > out/runner-$(date +%Y%m%d-%H%M).log 2>&1 < /dev/null &
# At most 2 python processes at a time (signal and MinBias extraction), each under 1 GB in the first run.
set -u
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh); cd - > /dev/null
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
D=/ceph/users/yagil/muhlt/probe-v13-prod-v1
OUT=out/run-$(date +%Y%m%d-%H%M)
if [ -e $OUT ]; then echo "$OUT exists, not overwritten"; exit 1; fi
mkdir -p $OUT/signal $OUT/minbias
# sample folder = label. RelValSinglePiFlatPt0p7To10 is left out (no muon signal; not asked).
SIG="RelValBsToMuMu_14TeV=BsToMuMu RelValZMM_14=ZMM RelValWToMuNu_14TeV=WToMuNu RelValUpsilon1SToMuMu_14=Upsilon1S
RelValEtaBToJpsiJpsi_14TeV=EtaBToJpsiJpsi RelValZpToMM_m6000_14TeV=ZpToMM_m6000 RelValSingleMuPt1000=SingleMuPt1000"
SARGS=""; MARGS=""
: > $OUT/file_list.txt
for x in $SIG RelValMinBias_14TeV=MinBias; do
  dir=${x%%=*}; lab=${x#*=}
  for l in $D/$dir/*.log; do
    [ -e "$l" ] || continue
    if [ "$(tail -1 $l)" == "RUN END rc=0" ]; then
      echo "$lab ${l%.log}.root" >> $OUT/file_list.txt
      if [ $lab == MinBias ]; then MARGS="$MARGS $lab=${l%.log}.root"; else SARGS="$SARGS $lab=${l%.log}.root"; fi
    else
      echo "SKIP (not finished or failed): $l: $(tail -1 $l)"
    fi
  done
done
echo "$(date) files: $(wc -l < $OUT/file_list.txt)"; awk '{print $1}' $OUT/file_list.txt | sort | uniq -c
/usr/bin/time -v python3 code/extract_postfix.py $OUT/signal $SARGS > $OUT/extract_signal.log 2>&1 &
P1=$!
/usr/bin/time -v python3 code/extract_postfix.py $OUT/minbias $MARGS > $OUT/extract_minbias.log 2>&1 &
P2=$!
wait $P1; R1=$?; wait $P2; R2=$?
echo "$(date) extract rc signal=$R1 minbias=$R2"
if [ $R1 -ne 0 ] || [ $R2 -ne 0 ]; then echo "RUN END rc=1"; exit 1; fi
/usr/bin/time -v python3 code/analyze_postfix.py $OUT > $OUT/analyze.log 2>&1
R3=$?
echo "$(date) analyze rc=$R3, output $OUT"
echo "RUN END rc=$R3"
