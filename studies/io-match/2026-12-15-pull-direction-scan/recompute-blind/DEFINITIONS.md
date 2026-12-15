# Definitions for the recomputation

Four cut sets K, M, R, T decide whether a track is confirmed by the muon system. Compute the numbers below for each.
Files in signal/ (7 simulated muon samples) and minbias/ (one background sample). One row of events.csv.gz is one event, key (sample, file, ev). evt is the event number. Even means evt % 2 == 0.

## Files
- segments.csv.gz. One row per (track, segment) pair. Key of a track is (sample, file, ev, trk). det 1 or 2, st 1 to 4, so 8 stations. u, v first quantity pair (all >= 0). s, t second pair (>= 0, empty means undefined, and then every cut on it fails). has_v = 1 when the segment measures the second coordinate, so v and t are cut on only when has_v = 1. own = 1 when the segment belongs to the muon of the track. is_true_muon_track = 1 for the track of a prompt true muon.
- tracks.csv.gz. Tracks with at least one listed segment or otherwise relevant. in_tag = 1 for tracks with a nearby external seed.
- muons.csv.gz. Prompt true muons. trk is its track (may be missing, then it is not found). tp_pt, tp_eta, region of the true muon.
- cut_K.csv. The cut values of set K per det and station, table chosen by track pT.

## Common rules
- Track pT bins 3-4 (includes pT below 4 down to 2), 4-5, 5-10, 10-200, above 200 GeV. Lower edges inclusive. Track regions by |eta|. barrel < 0.83, overlap 0.83-1.24, endcap >= 1.24.
- A station passes when at least one of its segments has x < Cx and (has_v == 0 or y < Cy), with (x, y) = (u, v) for K, M, R and (s, t) for T.
- A track is found when at least 2 of the 8 stations pass and track pT > 3. "Tagged" additionally needs in_tag = 1.

## Deriving the cuts of M, R, T. Even signal events only, 7 samples pooled
- Use segments with own = 1 and is_true_muon_track = 1. For each (track, station) take the segment with the smallest x.
- Cx(q) = quantile q of x of those best segments in the cell. numpy linear interpolation.
- Cy(q) = quantile q of y of the best (smallest x) segment among those with has_v = 1 and x < Cx(q), one per (track, station).
- Cell. M = (pT bin, station), all regions. R and T = (pT bin, region, station).
- A cell with fewer than 200 entries takes the next source. For R and T the sources are the cell, then the region pooled with its neighbour, then all regions. The neighbour of barrel and of endcap is overlap. The neighbour of overlap is barrel for det 1 and endcap for det 2. For M only all regions. For the bin above 200 GeV the same list for the 10-200 bin follows. If no source reaches 200 use the last one. Cx and Cy look for their source separately. No measuring entries at all means no y cut.
- M and R use q = 0.995.

## Working points for T
q grid 0.5 0.6 0.7 0.8 0.85 0.9 0.92 0.94 0.95 0.96 0.97 0.975 0.98 0.985 0.99 0.9925 0.995 0.9965 0.998 0.999.
For each (pT bin, region) the reference sample is BsToMuMu below 10 GeV, ZMM for 10-200, SingleMuPt1000 above 200. Take the smallest q whose EVEN-event efficiency in that cell is at least f times the even-event efficiency of R in the same cell, with f = 1, 0.99, 0.98, 0.95. If none reaches it use q = 0.999. Muons are put in cells by true pT (tp_pt, same edges) and true region. When counting efficiency in a cell for one q, all cells use that same q. Choose the points separately for all tracks and for tagged tracks (with the tagged R as reference).
Then each track gets the cuts of its own cell (track pT, track region) at the q chosen for that cell.

## Numbers to report. ODD events only
1. For K, M, R (q 0.995) and T at f = 1, 0.99, 0.98, 0.95. BsToMuMu muons found and total, tp_pt > 3. Background tracks found with pT > 3, and per event. Same for tagged.
2. The same split by the 5 pT bins and 3 regions (true values for muons, track values for background), for all tracks.
3. Other 6 signal samples, muons found and total, tp_pt > 3, same cut sets, all tracks.
4. Endcap stations det 2, true muon tracks with track pT < 5 and track |eta| >= 1.24, ALL signal events. Best own segment per station by smallest u. Let p = tp_pt * cosh(tp_eta) of its muon. In p bins 0-7, 7-10, 10-14, 14-20, above 20, give entries, the 99.5% quantile of u, and the 99% quantile of s of that same segment.
5. 68% intervals. Clopper-Pearson for efficiencies, bootstrap over events for background per event.
