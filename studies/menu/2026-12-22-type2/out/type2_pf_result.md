# Type 2 ZMM PF test. 22 Dec 2026 about 23:30 PT. NOT CHECKED.
The full-ZMM PF muon test of V5 (15 RelValZMM PU200 files, 9 one-thread jobs, fixL1=1 chamberSearch=1 outlierChi2=25, build menu-v1-52259)
run again with type2=1 and nothing else changed (code/run_type2_pf.sh, output /ceph/users/yagil/muhlt/menu-v1-52259/type2-pf-2b2558c-zmm15-fixL1-1).
Generator muons: prompt, pT > 20 GeV, |eta| < 2.4. Per-muon csv: type2_pf_zmm15_fixL1-1_muons.csv (pfprobe_table.py).
Earlier run, type 2 off: 2026-12-20-v1/out/globalfit_probe_v5oc25_zmm15_fixL1-1_muons.csv.

- All 9 jobs ended with rc 0 and no exception.
- The per-muon csv is identical to the type 2 off run in 5004 of 5008 lines (4 lines differ, all for one muon).
- PF muon counts are unchanged (pf_same_muons.py):
  - barrel: release 701 of 845, ours 701 of 845;
  - endcap: release 745 of 747, ours 745 of 747.
- The one muon that changed: event 12992, gen pT 39.5 GeV, eta -0.74.
  - Neither the release nor ours (type 2 off) had a muon there.
  - With type 2 on, muhltL3Muons and muhltGlobalMuons have a muon there, pT 40.1 GeV.
  - It does not become a PF muon. It has no arbitrated chamber match, and is not a global or tracker muon.
- Meaning: on ZMM, type 2 adds 1 muon in 1592, a muon the release does not find. PF is unchanged.
