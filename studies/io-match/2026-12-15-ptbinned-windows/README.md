# Inside-out station windows per track-pT bin (15 Dec 2026). NOT CHECKED

Request. A. Yagil 15 Dec 2026 12:42-12:50 PT, "this is bad. we already saw that we need diff treatment of 3-4, 4-5, 5-10, 10-200, >200",
"window size will differ a lot", "and later we saw also the need for the really lower pT 3-4, 4-5".
Goal. Replace the single 15 GeV split of the inside-out windows by windows derived per track-pT bin (and per region), and measure signal
efficiency and MinBias objects per event, seeded (l1tkc1, dR < 0.025) and unseeded. No window set is chosen here. That is his decision.

## Inputs and code
- Ntuples: probe-v13-prod-v1, the 150 files of overall-eff-coord2 run-20261215-0853 (out/run-20261215-1259/file_list.txt).
  Signal 7 samples, 8207 events. MinBias 55 files, 5500 events.
- code/extract_ptw.py writes per-segment, per-track, per-muon tables (out/run-20261215-1259/{signal,minbias}/*.csv.gz). Wall time 41 s and 105 s, 0.35 and 0.46 GB.
- code/analyze_ptw.py derives the windows, validates, counts and plots (out/run-20261215-1259/ana/). Definitions are in its header.
- Outputs: ana/summary.txt (all printed tables), windows.csv, efficiency_odd.csv, minbias_objects_odd.csv, windows_dx.png, windows_dy.png, minbias_objects.png.

## Definitions (kept from the present code)
- Residuals |dx|, |dy| of a segment to the track in the chamber (io_seg_dx, io_seg_dy). dy only for segments that measure y (CSC, DT with z).
- Station passes when one segment has |dx| < Wx and (no y measurement or |dy| < Wy). Found inside-out = >= 2 DT/CSC stations pass.
- Window chosen by the track pT and track |eta| (barrel < 0.83, overlap 0.83-1.24, endcap >= 1.24).
- Window sets. present = overlap.cuts() (pT > 15 dx-highpt, else y-conditions-v2 flat). bins = per station and pT bin, regions pooled.
  binsxreg = per station, pT bin and region.
- Derivation on even events of the 7 signal samples pooled. Wx = 99.5% quantile of |dx| of the best own segment (smallest |dx|) of a prompt
  muon's track per station. Wy = 99.5% quantile of |dy| of the best own y-measuring segment passing Wx.
- Counting on odd events. Truth: prompt, r < 1 cm, |eta| < 2.4, tp_pt > 3. Flags as in overall-eff-coord2 and unseeded-io.

## Validation (present windows, all events). PASSED
BsToMuMu > 3 GeV: 7396 muons, IO seeded 5560, IO unseeded 5913. MinBias: 5500 events, IO seeded 1188, IO unseeded 6281. All equal to the references.
Row by row: 118064 MinBias tracks of unseeded-io tracks.csv, 0 differ in nst, io, B, in_l1tkc1_c025. Signal: 13763 prompt muons, nst sum 37395 in both.

## Choices made in the code, for A. Yagil to confirm
1. Cells below 200: barrel or endcap merged with overlap, overlap merged with barrel for DT and endcap for CSC, then all regions pooled, then (>200 only) the 10-200 cell.
2. Where no source reaches 200 the last source is used and flagged: MB2 3-4 (158), MB3 3-4 (22), MB3 4-5 (190), MB4 4-5 (51), MB4 3-4 (0 entries, so no MB4 cut at 3-4 GeV, FIXME).
3. Tracks of 2-3 GeV take the 3-4 window, tracks with |eta| >= 2.4 the endcap window (FIXME). They do not enter the signal counts above 3 GeV.
4. Efficiency is binned in truth pT and truth region, MinBias objects in track pT and track region.

## Caveats
- The ntuple stores segments with |dx| < 50 cm only. The windows of MB1-3 and MB4 4-5 at 3-5 GeV, MB2-4 at 5-10 GeV and ME2-4 at 3-4 GeV are 44-49 cm. These quantiles are truncated, and the true 99.5% may lie above 50 cm.
- With 200-300 entries a 99.5% quantile is set by the 1 or 2 largest values.
- DT dy windows come out at 48-191 cm (MB1 112-178, MB2 88-191, MB3 48-102) against 33-71 cm in the present set. The present set came from the v11b pilot samples. Not understood yet.
- >200 GeV: SingleMuPt1000 only, 205-273 muon-track stations per station except MB4 (177, so the 10-200 window is reused).
- Random-event control (tracks of event i with segments of event i+1): not done. The ntuple keeps segments only relative to a track (io_seg_dx = segment x minus track x in that chamber), and it stores no chamber id (sector, endcap side, chamber number). So a segment of event i+1 cannot be placed in the chamber a track of event i crosses. Doing it needs a probe change that stores the chamber rawId and the segment local position.
