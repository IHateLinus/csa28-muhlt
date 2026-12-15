#!/bin/bash
# probe-v13 pilot checks (14 Dec 2026). usage: run_checks.sh smu|mb   Detach with setsid nohup nice -n 19, log in out/.
# smu: (a) v12 branches of v13 vs v12 rerun on the same 100 SingleMuPt100 events of file 02de6b58;
#      (b) l1tkfix_* (and, as control, l1tk_*) vs the l1-barrel-stub-test csv (coll b, coll stored).
# mb:  (a) v12 branches of v13 vs the v12 production output and the v12 pilot of MinBias 001505d3 (100 events) and
#      the v12 rerun made here beside the v13 pilot (timing pair).
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd /ceph/users/yagil/muhlt/v13/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
C=/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-14-probe-v13/code
O=/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-14-probe-v13/out
P=/ceph/users/yagil/muhlt/probe-v13-pilot
T=/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-14-l1-barrel-stub-test/out/SingleMuPt100/SingleMuPt100_tkmu.csv
date
if [ "$1" == "smu" ]; then
  python3 $C/compare_v12_v13.py $P/v12-smu100-02de6b58-n100_numEvent100.root $P/v13-smu100-02de6b58-n100_numEvent100.root $O/compare_v12_v13_smu100.txt
  python3 $C/compare_fix_csv.py $P/v13-smu100-02de6b58-n100_numEvent100.root $T $O/compare_l1tkfix_vs_stubtest_b_smu100.txt
elif [ "$1" == "edm" ]; then  # added after the smu run: csv holds p4 values, not phPt/phEta/phPhi (see compare_fix_edm.py)
  python3 $C/compare_fix_edm.py $P/v13-smu100-02de6b58-n100_numEvent100.root /ceph/users/yagil/muhlt/l1test/out/SingleMuPt100-f1-100.root $O/compare_l1tkfix_vs_stubtest_edm_smu100.txt
elif [ "$1" == "mb" ]; then
  python3 $C/compare_v12_v13.py /ceph/users/yagil/muhlt/probe-v12-prod-v1/RelValMinBias_14TeV/001505d3-c952-49ad-821a-d7f30aced04c.root $P/v13-mb-001505d3-n100_numEvent100.root $O/compare_v12prod_v13_mb.txt
  python3 $C/compare_v12_v13.py /ceph/users/yagil/muhlt/probe-v12-pilot/v12-mb-001505d3-n100_numEvent100.root $P/v13-mb-001505d3-n100_numEvent100.root $O/compare_v12pilot_v13_mb.txt
  python3 $C/compare_v12_v13.py $P/v12-mb-001505d3-n100_numEvent100.root $P/v13-mb-001505d3-n100_numEvent100.root $O/compare_v12rerun_v13_mb.txt
  python3 $C/sanity_fix_counts.py $P/v13-smu100-02de6b58-n100_numEvent100.root $P/v13-mb-001505d3-n100_numEvent100.root > $O/sanity_fix_counts.txt
fi
echo "CHECKS END rc=$? $(date)"
