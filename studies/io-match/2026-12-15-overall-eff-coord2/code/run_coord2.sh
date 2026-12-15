#!/bin/bash
# Overall efficiency with the fixed L1 + coord2 scale (15 Dec 2026). Request A. Yagil 15 Dec "start both 1 & 2".
# Same 150 files as overall-eff run-20261215-0607. Extraction adds two collections from the l1-patch-test dumps:
#   l1tkdfix = dump of the fixed L1 (validation: must equal the ntuple l1tkfix), l1tkc1 = fixed L1 + coord2 scale.
# Then analyze_overall_coll.py three times, inside-out seeded by l1tkfix (must reproduce run-20261215-0607), l1tkdfix, l1tkc1,
# each in its own folder ana-<coll>/ (signal, minbias and file_list.txt linked from the run folder).
# Start detached from the study folder:
#   cd ~/csa28/exchange/muhlt/studies/io-match/2026-12-15-overall-eff-coord2
#   setsid nohup nice -n 19 bash code/run_coord2.sh > out/runner-$(date +%Y%m%d-%H%M).log 2>&1 < /dev/null &
set -u
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh); cd - > /dev/null
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
FL=/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-14-overall-eff/out/run-20261215-0607/file_list.txt
OUT=out/run-$(date +%Y%m%d-%H%M)
if [ -e $OUT ]; then echo "$OUT exists, not overwritten"; exit 1; fi
mkdir -p $OUT/signal $OUT/minbias
cp $FL $OUT/file_list.txt
SARGS=$(awk '$1!="MinBias"{printf " %s=%s", $1, $2}' $FL); MARGS=$(awk '$1=="MinBias"{printf " %s=%s", $1, $2}' $FL)
echo "$(date) files: $(wc -l < $FL)"
X="--l1 l1tk,l1tkfix --dump l1tkdfix=fix,l1tkc1=c1"
/usr/bin/time -v python3 code/extract_overall_dump.py $X $OUT/signal $SARGS > $OUT/extract_signal.log 2>&1 &
P1=$!
/usr/bin/time -v python3 code/extract_overall_dump.py $X $OUT/minbias $MARGS > $OUT/extract_minbias.log 2>&1 &
P2=$!
wait $P1; R1=$?; wait $P2; R2=$?
echo "$(date) extract rc signal=$R1 minbias=$R2"
if [ $R1 -ne 0 ] || [ $R2 -ne 0 ]; then echo "RUN END rc=1"; exit 1; fi
RC=0
for c in l1tkfix l1tkdfix l1tkc1; do
  A=$OUT/ana-$c; mkdir -p $A
  ln -s ../signal $A/signal; ln -s ../minbias $A/minbias; ln -s ../file_list.txt $A/file_list.txt
  /usr/bin/time -v python3 code/analyze_overall_coll.py $A $c > $A/analyze.log 2>&1
  r=$?; echo "$(date) analyze $c rc=$r"; [ $r -eq 0 ] || RC=1
done
echo "RUN END rc=$RC"
