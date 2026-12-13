probe-v10 validation, 13 Dec 2026, 50 events of RelValSingleMuPt10 file 006d5f7d (CMSSW_20_1_0_pre5 PU200 D128).
Ntuples (not in the repo): /ceph/users/yagil/muhlt/probe-v10/validation/s10-f1-50-m1 (bypassInterStubDPhiMax=-1) and
s10-f1-50-d1 (default, 0.001 rad); probe-v9 reference /ceph/users/yagil/muhlt/probe-v9/validation/s10-f1-50-r120bz.
Command (CMSSW env of /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5):
  python3 code/analysis/validate_probe_v10.py <v9 r120bz ntuple> <v10 m1 ntuple> <v10 d1 ntuple> \
    studies/sa-loss/2026-12-13-v3-dedup/tables/dedup-singlemu-500.csv
Output: validation.txt. Job logs: log-*.txt.
Made with check_c of code/analysis/validate_probe_v10.py on the full probe-v9 and probe-v10 SingleMuPt10 ntuples (500 events).
