#!/bin/bash
# compare-ab v1 (13 Dec 2026): Path A (release hltPhase2L3Muons) against Path B (general tracks in L1 SA windows).
# Reproduction check, per-muon and per-object tables, then tables and plots, into studies/compare-ab/2026-12-13-v1/.
# usage: run_compare_ab_v1.sh  (run detached: setsid nohup ./run_compare_ab_v1.sh > log 2>&1 &). Reads only, deletes nothing.
set -e
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src; eval `scramv1 runtime -sh`
REPO=$HOME/csa28/exchange/muhlt
O=$REPO/studies/compare-ab/2026-12-13-v1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p $O/logs
cd $REPO/code/analysis
nice -n 19 python3 compare_ab_v1.py repro $O > $O/logs/repro.log 2>&1
nice -n 19 python3 compare_ab_v1.py build $O > $O/logs/build.log 2>&1
nice -n 19 python3 compare_ab_v1.py report $O > $O/logs/report.log 2>&1
echo done
