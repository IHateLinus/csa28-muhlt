#!/bin/bash
# sa-match v7-bypass-dedup (13 Dec 2026): window study on probe-v10 ntuples (bypass with inter-TF stub dedup at 0.001 rad),
# SA list l1sb, per sample, into studies/sa-match/2026-12-13-v7-bypass-dedup/<sample>/, then side-by-side tables against
# v6 (stored l1sa, probe-v9) and v6-bypass (l1sb without dedup, probe-v9) on the same truth muons.
# usage: run_sa_match_v7.sh <sample>. Needs the CMSSW env (uproot, awkward).
set -e
S=$1
N=/ceph/users/yagil/muhlt/probe-v10
REPO=$HOME/csa28/exchange/muhlt
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
FILES=$(ls $N/$S-pre5-pu200-d128-*/probe*.root | paste -sd,)
NEV=$(python3 -c "import uproot,sys; print(sum(uproot.open(f)['probe/t'].num_entries for f in sys.argv[1].split(',')))" $FILES)
case $S in
  singlemupt10) L=SingleMuPt10 ;; singlemupt100) L=SingleMuPt100 ;; zmm) L=ZMM ;; ttbar) L=TTbar ;; bstomumu) L=BsToMuMu ;;
esac
C=$REPO/studies/sa-match/2026-12-13-v7-bypass-dedup/$S
mkdir -p $C
echo "$FILES" | tr ',' '\n' > $C/ntuples.txt
SA_LIST=l1sb nice -n 15 python3 $REPO/code/analysis/sa_match.py $FILES $C "${L}_${NEV}ev bypass l1sb with stub dedup 0.001 rad (probe-v10)" > $C/log.txt 2>&1
python3 $REPO/code/analysis/sa_match_compare.py $REPO/studies/sa-match/2026-12-13-v6-bypass/$S/per_muon.csv $C/per_muon.csv \
  "${L} ${NEV} events" $C/compare_v6bypass.txt "l1sb without dedup (probe-v9)" "l1sb with dedup 0.001 rad (probe-v10)"
python3 $REPO/code/analysis/sa_match_compare.py $REPO/studies/sa-match/2026-12-13-v6/$S/per_muon.csv $C/per_muon.csv \
  "${L} ${NEV} events" $C/compare_v6stored.txt "stored l1sa (probe-v9)" "l1sb with dedup 0.001 rad (probe-v10)"
