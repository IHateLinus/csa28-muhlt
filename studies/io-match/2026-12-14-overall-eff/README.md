# Overall efficiency of outside-in and inside-out (fixed L1), 14 Dec 2026. NOT CHECKED, candidate

Request, A. Yagil 14 Dec 2026 about 17:39 PT: "construct the overall efficiency and use THAT as a metric. what we need is
the overall performance of out-in & in-out. lets focus on things out-in misses".

## Design note (written before any number was computed)

Question. What fraction of all prompt truth muons does the muon HLT find end to end, when it is the union of outside-in
and inside-out seeded by the fixed L1 tracker muons, and how much background does that union take in MinBias?
Which muons does outside-in miss, how many of those does inside-out recover, and why is the rest lost?

Metric. Overall efficiency = muons found by outside-in OR inside-out (fixed L1) / ALL prompt truth muons.
The denominator does not require a general track, so the tracking loss is inside the metric.
Shown side by side: outside-in alone, inside-out (fixed L1) alone, either.

Denominator. Signal-interaction truth muons (tp_*) with tp_pt > 3 GeV, |tp_eta| < 2.4, production radius
hypot(tp_vx, tp_vy) < 1 cm. 2-3 GeV muons are kept and shown as the underflow bin (the ntuple has no track below
2 GeV, so nothing below 2 GeV is stored). Regions by truth |eta|: barrel < 0.83, overlap 0.83-1.24, endcap 1.24-2.4.
pT bins by truth pT: 3-4, 4-5, 5-10, 10-40, 40-200, over 200 GeV.

Found. A muon is found by a method when its own general track (tp_trk, the ntuple truth link) passes the method.
- outside-in: track pT > 3 and the track inside the windows of an l1sb prompt L1 standalone muon at its station
  (compare_ab_v1.in_windows, 'fallback' surfaces, unchanged).
- inside-out (fixed L1): track pT > 3, track within dR < 0.025 of an l1tkfix object at the origin, and at least
  2 DT/CSC stations with a segment passing the provisional cuts (overlap.cuts()).
Both definitions are copied unchanged from studies/io-match/2026-12-14-seeded-io-postfix, whose numbers were recomputed
independently (studies/io-match/2026-12-14-postfix-recompute; outside-in and the cut values were inputs there).

Samples. BsToMuMu, Upsilon1S, EtaBToJpsiJpsi, ZMM, WToMuNu, ZpToMM_m6000, SingleMuPt1000, all probe v13
(pre5, PU200, D128), files whose log ends "RUN END rc=0". Samples are never merged.

Background. MinBias (probe v13). Objects per event = tracks passing a method, counted once per event, binned in track
pT and track |eta| (extra bin |eta| > 2.4), for outside-in, inside-out (fixed L1) and either. Every MinBias track counts
(as in the minbias-fakes and seeded-io-postfix studies). 68% intervals by bootstrap over events (2000 resamples).
Known limit: pileup is reused across events (studies/io-match/2026-12-14-duplicates-pureuse), so MinBias events are not
fully independent; that study found the same intervals with group bootstrap.

Causes. Every muon of the denominator gets one outside-in reason and one inside-out reason, computed independently:
- tracking: no general track (tp_trk < 0); track pT <= 3 GeV.
- outside-in, given a track above 3 GeV: no L1 standalone muon in reach (truth rule R1 of sa_choice_v8: an l1sb
  prompt SA within dR < 0.1 of the muon's sim position at the SA's reference station); SA in reach but the track has no
  position at the muon surface; SA in reach but the track is outside the windows (split: |deta| fails, dphi fails).
  The windows do not use the SA pT (compare_ab_v1.in_windows), so SA pT saturation or mismeasurement cannot move a track
  out of a window. SA pT of the matched SA is still recorded (saturation 255.97 GeV, ratio to truth pT).
- inside-out, given a track above 3 GeV: no fixed L1 tracker muon linked to the muon (l1tkfix_tp, the L1 track truth
  link) and none within the cone of the track (split: no L1 track linked to the muon at all, tp_nl1trk == 0); a linked
  L1 tracker muon exists but the track is outside the 0.025 cone; in the cone but fewer than 2 stations with a passing
  segment (split by sim stations reached, tp_nst_dt + tp_nst_csc >= 2).
The one cause per muon missed by both (for the stacked plot) is built from these two reasons in this order:
no general track; track pT <= 3; in the cone but < 2 stations pass; tracker muon outside the cone; no L1 muon of
either kind in reach; no tracker muon, SA in reach, track not in the windows (or no surface position). The full
outside-in reason x inside-out reason table is also written, so the ordering can be changed without rerunning.

What would change a decision.
- If either is close to the tracking efficiency everywhere, the remaining work is tracking, not muon matching.
- If a large class of misses reaches 2 stations in sim and has an L1 tracker muon, the station cuts or the cone are the
  lever. If the misses have no L1 muon of either kind, the HLT cannot recover them without a new seed.
- If inside-out adds many muons in a bin but also much MinBias background in the same bin, its value there is in doubt.

Choices taken here that he must confirm (none changes the found flags, they only label the misses):
1. "In reach" of an L1 SA = rule R1 (dR < 0.1 at the reference station). Of an L1 tracker muon = truth link via its
   L1 track. Alternatives: dR cuts at the vertex.
2. Sim stations reached = tp_nst_dt + tp_nst_csc (distinct DT and CSC stations with sim hits of the muon), as in
   studies/io-seed/2026-12-14-barrel-seeding.
3. The cause ordering above.

## Files
- code/extract_overall.py: copy of seeded-io-postfix/code/extract_postfix.py with extra per-muon cause columns
  (definitions of the found flags unchanged). code/analyze_overall.py: flags, tables, causes, MinBias bootstrap, plots.
  code/run_all.sh: runner, all finished v13 files (log ends "RUN END rc=0"), new folder out/run-<time> each run.
- out/run-20261214-1743/ (76 files, list in file_list.txt; MinBias file 06d0098d skipped, still running at 17:43 PT):
  BsToMuMu 15, Upsilon1S 10, EtaBToJpsiJpsi 10, ZMM 10, WToMuNu 10, ZpToMM_m6000 5, SingleMuPt1000 5, MinBias 11
  (1100 events). Logs: runner out/runner-20261214-1743.log, extract_*.log, analyze.log; analyze-v2.log is a rerun of
  analyze_overall.py only, after the cause plot got full region names (the change touched only plot labels; tables were rewritten by the same deterministic code, seed 1).
  - per_muon_overall.csv: one row per prompt truth muon with flags OI, IO, EI, trk_ok, oi_reason, io_reason, cause.
  - efficiency.csv (sample x region x truth pT bin; k, eff, 68% CP), efficiency_vs_eta.csv.
  - outside_in_misses.csv, causes_neither.csv, recovered_by_inside_out_oi_reason.csv, neither_oi_x_io_reason.csv.
  - minbias_objects.csv (objects per event, 68% bootstrap). summary.txt (all tables).
  - Plots: eff_vs_pt_<sample>.png, eff_vs_eta.png, causes_neither.png, minbias_objects.png.

## Checks done
- [M] The columns shared with seeded-io-postfix (per_muon.csv and MinBias tracks.csv) are identical, row by row, on the
  57 files both runs read (5153 muons, 1293 MinBias track rows).
- No independent recomputation yet. The cause labels and the overall efficiency are a candidate, not checked.

## Odd things seen
- Outside-in finds 4-10% of its muons with no SA within rule R1 (e.g. ZMM 49 of 1185, ZpToMM_m6000 44 of 418): the
  windows are looser than R1. Where an SA is within R1 and the track is above 3 GeV, outside-in finds the muon in
  98-100% of cases (BsToMuMu 1052/1077, ZMM 1136/1137). So "no SA in reach" means no SA within R1 and the track in no
  window of any SA.
