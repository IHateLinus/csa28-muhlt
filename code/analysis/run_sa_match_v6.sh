#!/bin/bash
# sa-match v6 (13 Dec 2026): window study on probe-v9 ntuples, per sample, with the stored SA list (l1sa) into
# studies/sa-match/2026-12-13-v6/<sample>/ and with the GMT bypass list (l1sb) into studies/sa-match/2026-12-13-v6-bypass/<sample>/,
# then the side-by-side table into studies/sa-match/2026-12-13-v6-bypass/<sample>/compare.txt.
# usage: run_sa_match_v6.sh <sample> (singlemupt10 singlemupt100 zmm ttbar bstomumu). Needs the CMSSW env (uproot, awkward).
set -e
S=$1
N=/ceph/users/yagil/muhlt/probe-v9
REPO=$HOME/csa28/exchange/muhlt
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
FILES=$(ls $N/$S-pre5-pu200-d128-*/probe*.root | paste -sd,)
NEV=$(python3 -c "import uproot,sys; print(sum(uproot.open(f)['probe/t'].num_entries for f in sys.argv[1].split(',')))" $FILES)
case $S in
  singlemupt10) L=SingleMuPt10 ;; singlemupt100) L=SingleMuPt100 ;; zmm) L=ZMM ;; ttbar) L=TTbar ;; bstomumu) L=BsToMuMu ;;
esac
A=$REPO/studies/sa-match/2026-12-13-v6/$S
B=$REPO/studies/sa-match/2026-12-13-v6-bypass/$S
mkdir -p $A $B
echo "$FILES" | tr ',' '\n' > $A/ntuples.txt; cp $A/ntuples.txt $B/ntuples.txt
SA_LIST=l1sa nice -n 15 python3 $REPO/code/analysis/sa_match.py $FILES $A "${L}_${NEV}ev stored l1sa (probe-v9)" > $A/log.txt 2>&1
SA_LIST=l1sb nice -n 15 python3 $REPO/code/analysis/sa_match.py $FILES $B "${L}_${NEV}ev bypass l1sb (probe-v9)" > $B/log.txt 2>&1
python3 $REPO/code/analysis/sa_match_compare.py $A/per_muon.csv $B/per_muon.csv "${L} ${NEV} events, probe-v9" $B/compare.txt
