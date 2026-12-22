# PF muon ID of muhlt muons with MuhltGlobalFit v3, full ZMM, 22 Dec 2026 12:12 PT. NOT CHECKED.

Asked by A. Yagil 22 Dec 11:13 PT (relayed by the master): "yes to both, efficiencies and PF muons on full ZMM".

Sample: RelValZMM_14 D128 PU200, CMSSW_20_1_0_pre5 + cms-sw#52259, all 15 files, 1288 events, fixed L1 (fixL1=1).
Code: MuhltGlobalFit v3 (commit bed8a58), pfprobe_cfg.py, pfprobe_table.py (commit f379ef0 plus failure counts by chambers).
Jobs: /ceph/users/yagil/muhlt/menu-v1-52259/globalfit-v3-zmm15-fixL1-1/job0..8, 1 thread each, all ended with no exception.
First launch skipped two files (zsh arrays count from 1). They were rerun as job0 (new) and job8. The failed job0 log is in job0/earlier.
Generator muons: prompt, pT > 20 GeV, |eta| < 2.4. Match: nearest muon with dR < 0.01. Barrel |eta| < 1.2, endcap 1.2 to 2.4.
The global fit: 1984 muhlt muons, 1977 with a standalone track, 1984 with a global track.
Per-muon table: out/globalfit_probe_v3_zmm15_fixL1-1_muons.csv. Full counts: out/globalfit_probe_v3_zmm15_fixL1-1.txt.

## Each collection on its own matched muons

| region, collection | matched N | PF muon | PF loose muon | PF muon failures with 2 chambers | with 1 | with 3 or more |
|---|---|---|---|---|---|---|
| barrel, release | 849 | 704 (82.9%) | 708 (83.4%) | 134 | 9 | 2 |
| barrel, muhlt | 867 | 643 (74.2%) | 761 (87.8%) | 182 | 21 | 21 |
| endcap, release | 750 | 747 (99.6%) | 667 (88.9%) | 3 | 0 | 0 |
| endcap, muhlt | 769 | 766 (99.6%) | 739 (96.1%) | 2 | 0 | 1 |

"Chambers" = muon::numberOfMatches(SegmentAndTrackArbitration). PF's GlobalTight for tracker muons needs more than 2 of them (or TM2D, which is never true in the barrel).
All barrel PF muon failures are GlobalTight failures (TrackerTight and Isolated pass nothing extra there).

## Same generator muons, matched in both

| region | N | release PF muon | muhlt PF muon | release only | muhlt only | release PF loose | muhlt PF loose |
|---|---|---|---|---|---|---|---|
| barrel | 845 | 701 (83.0%) | 627 (74.2%) | 77 | 3 | 705 (83.4%) | 745 (88.2%) |
| endcap | 747 | 745 (99.7%) | 744 (99.6%) | 3 | 2 | 665 (89.0%) | 718 (96.1%) |

## Meaning
- Barrel PF muon: muhlt is 8.8 points below the release on the same muons, 77 against 3. That is a real gap. The 81-event result (about 1 sigma) was too small to see it.
- Most of it is the chamber count: 178 muhlt failures with 2 chambers against 134 for the release on the same muons. Also 21 with one chamber (release 9) and 21 with 3 or more (release 2). The 21 with 3 or more must fail the prompt-tight part (global chi2/ndof < 10, valid muon hits > 0). Not yet looked at.
- Endcap PF muon equal. PF loose muon above the release in both regions.
