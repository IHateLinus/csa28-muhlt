#!/bin/bash
# Overall efficiency with the release HLT muons and fake rates (14 Dec 2026). NOT CHECKED, candidate.
# Copy of studies/io-match/2026-12-14-overall-eff/code/run_all.sh with two changes:
#   - extract_release.py in place of extract_overall.py (same outputs plus release.csv, release_mu.csv, extra track columns)
#   - after analyze_overall.py (unchanged copy), analyze_release.py writes the combined table and plots.
# Usage (from the study folder, detached):
#   cd ~/csa28/exchange/muhlt/studies/io-match/2026-12-14-overall-eff-release-fakes
#   setsid nohup nice -n 19 bash code/run_all.sh [file_list.txt] > out/runner-$(date +%Y%m%d-%H%M%S).log 2>&1 < /dev/null &
# With no argument: every finished probe v13 file (log ends "RUN END rc=0"), as the original runner.
# With a file list (lines "<label> <root file>", e.g. the file_list.txt of an earlier run): exactly those files.
# Each run writes a new folder out/run-<yyyymmdd-HHMMSS>; nothing is overwritten or deleted. At most 2 python processes.
set -u
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh); cd - > /dev/null
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
D=/ceph/users/yagil/muhlt/probe-v13-prod-v1
OUT=out/run-$(date +%Y%m%d-%H%M%S)
if [ -e $OUT ]; then echo "$OUT exists, not overwritten"; exit 1; fi
mkdir -p $OUT/signal $OUT/minbias
SARGS=""; MARGS=""
if [ $# -ge 1 ]; then
  cp $1 $OUT/file_list.txt
  echo "file list given: $1"
else
  # sample folder = label. RelValSinglePiFlatPt0p7To10 is left out (no prompt muon signal).
  SIG="RelValBsToMuMu_14TeV=BsToMuMu RelValZMM_14=ZMM RelValWToMuNu_14TeV=WToMuNu RelValUpsilon1SToMuMu_14=Upsilon1S
RelValEtaBToJpsiJpsi_14TeV=EtaBToJpsiJpsi RelValZpToMM_m6000_14TeV=ZpToMM_m6000 RelValSingleMuPt1000=SingleMuPt1000"
  : > $OUT/file_list.txt
  for x in $SIG RelValMinBias_14TeV=MinBias; do
    dir=${x%%=*}; lab=${x#*=}
    for l in $D/$dir/*.log; do
      [ -e "$l" ] || continue
      if [ "$(tail -1 $l)" == "RUN END rc=0" ]; then
        echo "$lab ${l%.log}.root" >> $OUT/file_list.txt
      else
        echo "SKIP (not finished or failed): $l: $(tail -1 $l)"
      fi
    done
  done
fi
while read lab f; do
  if [ $lab == MinBias ]; then MARGS="$MARGS $lab=$f"; else SARGS="$SARGS $lab=$f"; fi
done < $OUT/file_list.txt
echo "$(date) files: $(wc -l < $OUT/file_list.txt)"; awk '{print $1}' $OUT/file_list.txt | sort | uniq -c
/usr/bin/time -v python3 code/extract_release.py $OUT/signal $SARGS > $OUT/extract_signal.log 2>&1 &
P1=$!
/usr/bin/time -v python3 code/extract_release.py $OUT/minbias $MARGS > $OUT/extract_minbias.log 2>&1 &
P2=$!
wait $P1; R1=$?; wait $P2; R2=$?
echo "$(date) extract rc signal=$R1 minbias=$R2"
if [ $R1 -ne 0 ] || [ $R2 -ne 0 ]; then echo "RUN END rc=1"; exit 1; fi
/usr/bin/time -v python3 code/analyze_overall.py $OUT > $OUT/analyze.log 2>&1
R3=$?
echo "$(date) analyze_overall rc=$R3"
/usr/bin/time -v python3 code/analyze_release.py $OUT > $OUT/analyze_release.log 2>&1
R4=$?
echo "$(date) analyze_release rc=$R4, output $OUT"
if [ $R3 -ne 0 ] || [ $R4 -ne 0 ]; then echo "RUN END rc=1"; exit 1; fi
echo "RUN END rc=0"
