# Overall efficiency with the release as a fourth column, and unmatched objects per event, 14 Dec 2026. NOT CHECKED, candidate

Request, A. Yagil 14 Dec 2026 about 18:42 PT: "need comparison w DF and also add fake rates to eff table".
Correction about 18:44 PT: "sorry, meant the release". DF = the release Phase-2 HLT muon reconstruction.
This folder first held a decays-in-flight draft for a few minutes; that draft extractor is kept in code/earlier/ and was never run on the study files.

## Design note
Question. Per sample, how does the release HLT muon reconstruction compare with outside-in, inside-out (fixed L1) and either,
in efficiency on all prompt truth muons and in objects per event that are not prompt truth muons?

What is compared, and what differs
- release. hltPhase2L3Muons as stored in the RelVal files (CMSSW_20_1_0_pre5, HLT_75e33), branches l3_*. It is seeded by
  the RELEASED L1 tracker muons, which carry the barrel stub eta bug. It builds its own tracks and fits.
- outside-in. General tracks in the windows of an L1 standalone muon (l1sb). It does not use L1 tracker muons.
- inside-out (fixed L1). General track within 0.025 of a FIXED L1 tracker muon (l1tkfix), >= 2 stations pass.
- either. outside-in or inside-out.
- release against inside-out or either changes two things at once: the L1 tracker muon list (buggy against fixed) and the
  reconstruction. release against outside-in changes the seed type and the reconstruction but no L1 tracker muon fix enters,
  so it is the cleaner end-to-end comparison. Neither isolates one change. The barrel L1 bug alone was isolated before
  (l1-fix-signal-samples study).

Denominator. Prompt truth muons of per_muon.csv, unchanged: tp_pt > 3 (2-3 GeV shown as underflow), |tp_eta| < 2.4,
production radius < 1 cm. Same muons for all four.

Found
- outside-in, inside-out, either. Unchanged from studies/io-match/2026-12-14-overall-eff (truth link tp_trk, track pT > 3).
- release. An l3 object with l3_pt > 3 within dR < c of the truth muon, eta and phi at the vertex on both sides.
  c = 0.05 (decision 13 Dec 16:57 and 17:13, compare-ab) and c = 0.025 (his cone of 14 Dec 16:24), side by side.

Objects (all with pT > 3 GeV), each counted once per path
- ours. Tracks passing the path (tracks.csv rows), as in the overall-eff MinBias count.
- release. l3 objects with l3_pt > 3, every l3_type kept.

Object classes
- ours, main rule. The truth link the efficiency uses, tp_trk (sim-to-reco, the track with the highest association quality
  of hltTrackAssociatorByHits). Track k is matched prompt if a truth muon with radius < 1 cm has tp_trk == k (any pT, any
  eta), else matched non-prompt if a truth muon with radius >= 1 cm has tp_trk == k, else other. No dR fallback.
- release. Rule of code/analysis/compare_ab_v1.py build: each object takes the nearest truth muon (any radius, any pT)
  within dR < c; of the objects taking the same muon the nearest is primary and the others are duplicates; primary on a
  radius < 1 cm muon is matched prompt, else matched non-prompt; no muon within c is other.
- side rule for ours: the release dR rule applied to our tracks (c = 0.05 and 0.025), for a like-for-like check.
- unmatched = matched non-prompt + other. Duplicates are counted apart.
- tp_* rows are muons of the signal interaction only (tpPtMin 0.5 GeV). Pileup muons and all hadrons have no truth row, so
  objects from them are "other" for every path.

Intervals. 68% Clopper-Pearson for efficiencies, 68% bootstrap over events (2000 resamples, seed 1) for objects per event.

Differences from compare-ab (2026-12-13-v1)
- compare-ab kept every l3 object (no pT cut); here l3_pt > 3 for objects and for found, as for our tracks.
  Without the pT cut the release finds 4 more BsToMuMu muons (1774 against 1770) and 1 more WToMuNu, no change elsewhere.
- compare-ab called a radius < 1 cm muon with a b or c hadron mother "nonprompt-or-bc". Here prompt is radius only, as in
  the overall-eff denominator (decision 13 Dec 17:13, prompt = radius < 1 cm).
- compare-ab used 68% Garwood for objects per event; here bootstrap over events.
- Same dR at the vertex, same nearest-muon assignment, same duplicate rule.

## Runs
- out/run-20261214-184823: reproduction, exactly the 76 files of overall-eff out/run-20261214-1743
  (out/file_list_repro_run-20261214-1743.txt). analyze_release-v3.log is a rerun of analyze_release.py after two plot
  fixes (hollow marker offset, y range); the first attempt failed on a wrong input path (analyze_release.log).
- out/run-20261214-185144: every finished v13 file at 18:51 PT (91 files: BsToMuMu 19, Upsilon1S 10, EtaBToJpsiJpsi 10,
  ZMM 10, WToMuNu 10, ZpToMM_m6000 5, SingleMuPt1000 5, MinBias 22 = 2200 events). List in its file_list.txt.
- After the 06:00 rerun: `setsid nohup nice -n 19 bash code/run_all.sh > out/runner-$(date +%Y%m%d-%H%M%S).log 2>&1 < /dev/null &`
  from this folder. Give a file list as first argument to rerun exactly those files.

## Reproduction checks [M]
On the 76 files of run-20261214-1743, byte-identical (cmp) to the original: per_muon_overall.csv, efficiency.csv,
efficiency_vs_eta.csv, minbias_objects.csv, causes_neither.csv, outside_in_misses.csv, summary.txt, signal/ and minbias/
per_muon.csv and per_event.csv; tracks.csv identical in all 17 original columns. MinBias 1100 events: outside-in 58
objects 0.0527, inside-out 227 0.2064, either 246 0.2236, from both the original code and analyze_release.py.
Outside check of the release rate: compare-ab MinBias (probe-v10, other 500 events) has 84 release objects above 3 GeV,
0.168 per event, against 0.151 (166/1100) here; consistent within the counts.

## Files
- code/extract_release.py (copy of extract_overall.py plus release.csv, release_mu.csv, extra tracks.csv columns),
  code/analyze_overall.py (unchanged copy), code/analyze_release.py (table, classes, bootstrap, plots), code/run_all.sh.
- out/run-*/combined_table.csv, summary_release.txt, efficiency_four.csv (sample x region x truth pT, five columns),
  objects_per_event.csv (sample x rule x path x region x object pT bin x class), per_muon_four.csv, per_object.csv.
- Plots: table_four_paths.png, eff_vs_pt_four_BsToMuMu.png, eff_vs_pt_four_ZMM.png.
