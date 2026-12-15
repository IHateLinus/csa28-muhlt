#!/bin/bash
# ptbinned-windows, 15 Dec 2026. Extraction on the probe-v13-prod-v1 ntuples of overall-eff-coord2 run-20261215-0853
# (same 150 files: 95 signal, 55 MinBias). Two python processes, 1 thread each.
# cd ~/csa28/exchange/muhlt/studies/io-match/2026-12-15-ptbinned-windows
# setsid nohup nice -n 19 bash code/run_extract.sh > out/runner-$(date +%Y%m%d-%H%M).log 2>&1 < /dev/null &
set -u
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh); cd - > /dev/null
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
FL=/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-15-overall-eff-coord2/out/run-20261215-0853/file_list.txt
OUT=out/run-$(date +%Y%m%d-%H%M)
if [ -e $OUT ]; then echo "$OUT exists, not overwritten"; exit 1; fi
mkdir -p $OUT/signal $OUT/minbias; cp $FL $OUT/file_list.txt
SARGS=$(awk '$1!="MinBias"{printf " %s=%s", $1, $2}' $FL); MARGS=$(awk '$1=="MinBias"{printf " %s=%s", $1, $2}' $FL)
echo "$(date) files: $(wc -l < $FL) out $OUT"
/usr/bin/time -v python3 code/extract_ptw.py $OUT/signal $SARGS > $OUT/extract_signal.log 2>&1 &
P1=$!
/usr/bin/time -v python3 code/extract_ptw.py $OUT/minbias $MARGS > $OUT/extract_minbias.log 2>&1 &
P2=$!
wait $P1; R1=$?; wait $P2; R2=$?
echo "$(date) RUN END rc signal=$R1 minbias=$R2"
