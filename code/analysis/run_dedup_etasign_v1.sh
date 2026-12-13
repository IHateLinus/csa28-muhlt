#!/bin/bash
# sa-loss v4-dedup-etasign (13 Dec 2026): per-muon, per-SA and per-pair tables (dedup_etasign_v1.py), validation of B and C
# against sa-match v8-choice (dedup_etasign_v1_validate.py), report and plot (dedup_etasign_v1_report.py).
# usage: run_dedup_etasign_v1.sh. Needs the CMSSW env (uproot, awkward, matplotlib, scipy). Deletes nothing.
set -e
REPO=$HOME/csa28/exchange/muhlt
O=$REPO/studies/sa-loss/2026-12-13-v4-dedup-etasign
V8=$REPO/studies/sa-match/2026-12-13-v8-choice/data
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p $O/logs $O/data
for S in singlemupt10 singlemupt100 zmm ttbar bstomumu; do
  nice -n 15 python3 $REPO/code/analysis/dedup_etasign_v1.py $S $O/data > $O/logs/tables-$S.log 2>&1
done
nice -n 15 python3 $REPO/code/analysis/dedup_etasign_v1_validate.py $O/data $V8 > $O/logs/validate.log 2>&1
if [ -f $REPO/code/analysis/dedup_etasign_v1_report.py ]; then
  nice -n 15 python3 $REPO/code/analysis/dedup_etasign_v1_report.py $O/data $O > $O/logs/report.log 2>&1
fi
echo done $(date) >> $O/logs/run.log
