#!/bin/bash
# sa-match v8-choice (13 Dec 2026): per-muon and per-SA tables (sa_choice_v8.py), validation against v6/v6-bypass/v7
# (sa_choice_v8_validate.py), tables and plots (sa_choice_v8_report.py), into studies/sa-match/2026-12-13-v8-choice/.
# usage: run_sa_choice_v8.sh. Needs the CMSSW env (uproot, awkward, matplotlib, scipy).
set -e
REPO=$HOME/csa28/exchange/muhlt
O=$REPO/studies/sa-match/2026-12-13-v8-choice
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p $O/logs
for S in singlemupt10 singlemupt100 zmm ttbar bstomumu; do
  nice -n 15 python3 $REPO/code/analysis/sa_choice_v8.py $S $O/data > $O/logs/tables-$S.log 2>&1
done
nice -n 15 python3 $REPO/code/analysis/sa_choice_v8_validate.py $O/data > $O/logs/validate.log 2>&1
nice -n 15 python3 $REPO/code/analysis/sa_choice_v8_report.py $O/data $O > $O/logs/report.log 2>&1
nice -n 15 python3 $REPO/code/analysis/sa_choice_v8_edge_report.py $O/data $O > $O/logs/edge_report.log 2>&1
