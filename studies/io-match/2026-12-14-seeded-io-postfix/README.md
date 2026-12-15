# Seeded inside-out after the barrel L1 fix (14 Dec 2026). NOT CHECKED, candidate

Request: redo the L1-tracker-muon-seeded inside-out results on the probe v13 ntuples, with A. Yagil's choices of 14 Dec 2026.
- about 16:24 PT "Dr<0.025 cone." L1 tracker muon cone dR < 0.025 at the origin (was 0.02). Constant A_DR in code/analyze_postfix.py.
- 16:30 PT "yes" to "Is the lower edge of the low-pT region 3 GeV?". Track pT > 3 GeV (was 2). Constant PT_MIN. 2-3 GeV shown as underflow.
- 15:54 PT fixed L1 in the ntuple. l1tk_* = released L1 tracker muons, l1tkfix_* = barrel stub eta fix. Both are evaluated.

## Definitions (kept from studies/io-match/2026-12-14-seeded-io and 2026-12-14-minbias-fakes)
- outside-in: track inside the windows of an l1sb prompt L1 SA muon at its station (Path B, compare_ab_v1.in_windows, fallback).
- inside-out, released L1 / fixed L1: track within dR < 0.025 of an l1tk / l1tkfix object at the origin, and >= 2 DT/CSC
  stations with a segment passing the provisional cuts (overlap.cuts: pT > 15 tentative cuts, below 15 loose flat 99.5%).
- either = outside-in or inside-out. both = outside-in and inside-out. Track pT > 3 GeV for every step.
- prompt muon: signal-interaction truth muon, pT > 2, |eta| < 2.4, production radius < 1 cm. Found when its own track passes.
  Binned in truth pT and truth |eta| (barrel < 0.83, overlap 0.83-1.24, endcap 1.24-2.4).
- object: a track passing a step, counted once per event. MinBias all tracks. Signal samples tracks with trk_tp < 0.
  Binned in track pT and track |eta| (extra bin |eta| > 2.4).
- Intervals: 68% Clopper-Pearson for muons. 68% bootstrap over events for objects (2000 resamples, seed 1; same resamples
  for released and fixed, so the fixed minus released difference is paired). The pileup-reuse groups live in
  studies/io-match/2026-12-14-duplicates-pureuse, not in the minbias-fakes code, and are not used here.
- The ntuple gives no track below 2 GeV to either method (release inside-out builder pT > 2, trkPtMinOTS 2).
  So the "under 3" bin holds truth muons of 2-3 GeV. For objects it holds the 2-3 GeV tracks the 3 GeV threshold removes.

## Files
- code/extract_postfix.py (ntuple to per_muon.csv, tracks.csv, per_event.csv; --l1 chooses l1tk, l1tkfix or both),
  code/analyze_postfix.py (tables, plots), code/run_all.sh (runner: all finished v13 files, new folder out/run-<time>),
  code/check_reproduce.py (pre-fix definitions on the 5 MinBias files of minbias-fakes), code/copied/ (old code, unchanged copies).
- out/run-20261214-1656/: file_list.txt (57 files), muons_found.csv, per_muon_flags.csv, objects_per_event.csv,
  decomposition.csv, summary.txt (all tables), eff_<sample>.png, objects_<sample>_<truth>.png, paired_gained_lost.png,
  signal/ and minbias/ (extraction tables), logs (analyze-v4.log is the run behind the plots; plot layout only changed).
- Inputs: /ceph/users/yagil/muhlt/probe-v13-prod-v1/<sample>/<id>.root whose log ends "RUN END rc=0" at 16:56 PT.
  BsToMuMu 11 files 1171 events, ZMM 8/685, WToMuNu 10/1000, Upsilon1S 5/152, EtaBToJpsiJpsi 10/206, ZpToMM_m6000 3/150,
  SingleMuPt1000 1/100, MinBias 9/900. No SingleMuPt10 or SingleMuPt100 in v13. SinglePiFlatPt0p7To10 left out.
- Rerun when production ends: see the header of code/run_all.sh.

## Check done
- [M] Pre-fix definitions (released L1, cone 0.02, pT > 2) on the 5 MinBias files of minbias-fakes, from the v13 ntuples:
  B 29, IOa 341, IOb 21, IOab 343 tracks, the same tracks one by one as the v11b study (check_reproduce.log, CHECK OK).
- No independent recomputation yet.
