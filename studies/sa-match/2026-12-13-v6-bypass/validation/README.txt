probe-v9 validation, 13 Dec 2026, 50 events of RelValSingleMuPt10 file 006d5f7d (CMSSW_20_1_0_pre5 PU200 D128).
Ntuples (not in the repo): /ceph/users/yagil/muhlt/probe-v9/validation/s10-f1-50-rel (bypass at release settings,
bypassRelsMin=127 bypassEtaFromZ=0 bypassOmtfMinStubs=2) and s10-f1-50-r120bz (default bypass: rels >= 120, barrel stub
eta from z, OMTF min stubs 2).
Command (CMSSW env of /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5):
  python3 code/analysis/validate_probe_v9.py s10-f1-50-rel/probe_numEvent50.root s10-f1-50-r120bz/probe_numEvent50.root \
    studies/sa-loss/2026-12-13-v2-bypass/tables/singlemu-500-v2.csv
Output: validation.txt. Job logs: log-*.txt.
