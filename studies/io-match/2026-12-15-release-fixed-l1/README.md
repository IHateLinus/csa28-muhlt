# Release HLT muon chain with the L1 barrel eta fix. 15 Dec 2026, 18:17 PT. NOT CHECKED
Question: what the release HLT muon chain finds, and how many fakes it makes, when its L1 input has the barrel eta fix. Nothing else in the chain changes.
Go: messages/to-cc/go-release-fixed-l1-v1.txt. BsToMuMu 45, MinBias 55, ZMM 10 files, odd events, CMSSW_20_1_0_pre5, menu HLT_75e33, PU 200, D128.

Muon: prompt, pT > 3, |eta| < 2.4, r < 1 cm. Found: HLT muon with pT > 3 within dR 0.05. Rules of 2026-12-15-proper-comparison/code/compare.py.

| | BsToMuMu found of 3720 | ZMM found of 649 | fakes in 2750 MinBias events | fakes per event | real muons in MinBias |
|---|---|---|---|---|---|
| release, L1 as released | 2176, 58.5% | 446, 68.7% | 218 | 0.079 +- 0.006 | 145 |
| release, L1 fixed | 2927, 78.7% | 620, 95.5% | 259 | 0.094 +- 0.006 | 199 |
| ours, L1 fixed | 2794, 75.1% | 607, 93.5% | 128 | 0.047 +- 0.004 | 232 |
| ours, no L1 | 3015, 81.0% | 628, 96.8% | 398 | 0.145 +- 0.007 | 250 |

- With the same fixed L1 the release finds more BsToMuMu muons than ours (2927 against 2794) and makes about twice the fakes (259 against 128). The two are at different working points, so neither number alone ranks them.
- Ours is the chain with the direction cut, taken from proper-comparison, not rerun here.
- Modules pointed to the fixed L1: hltL2MuonSeedsFromL1TkMuon (inputObjects), hltPhase2L3FromL1TkMuonPixelTracksTrackingRegions (RegionPSet.input), hltIter2Phase2L3FromL1TkMuonPixelSeedsFiltered (L1TkMu), hltPhase2L3MuonFilter (l1TkMuons).
- Validation: with the L1 as released our job gives the stored HLT muons bit for bit (54 BsToMuMu and 50 MinBias events). The fixed L1 equals l1tkfix_* in all 5734 odd events.
- The L1 filter of the path is not applied, as in the stored collection. Release cuts and the seed classifier are unchanged, not retuned for the fixed L1.

Files: code/ (release_cfg.py, run_one.sh, pilot.sh, production.sh, validate.py, count.py), out/found.csv (region and pT), out/minbias.csv, out/count.log, out/validate.log, out/production.log.
Job outputs: /ceph/users/yagil/muhlt/release-fixed-l1-v1 (pilot, prod, one .npz and one small .root per file).
