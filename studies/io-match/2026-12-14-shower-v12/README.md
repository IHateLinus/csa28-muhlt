# probe-v12 shower measure, pilot (14 Dec 2026), NOT CHECKED

Candidate, not checked. No independent recomputation yet.

## What was asked
A. Yagil, 14 Dec 2026 ~14:04 PT, "these BGs will have a 'shower' of hits not just a segment.. so we may use these." and 14:50 PT, "finish the shower mesaure".
Per io_ch_ row (chamber crossed by a general track in the inside-out matching), count muon rechits near the extrapolated track position. Several roads stored, no road chosen.

## What v12 adds (code/probe-v12/Muhlt, built in /ceph/users/yagil/muhlt/v12/CMSSW_20_1_0_pre5)
- io_ch_nrh: all rechits of the chamber (DT: all three superlayers).
- io_ch_nrh5, io_ch_nrh10, io_ch_nrh20: rechits with |x_hit - io_ch_x| < 5, 10, 20 cm. The hit is taken to the chamber local frame through the geometry (layer, then global, then chamber).
- DT: only phi-superlayer hits (SL1, SL3) enter the x counts. Theta-superlayer (SL2) hits are counted in io_ch_nrhz10 (|y_hit - io_ch_y| < 10 cm).
- CSC: CSCRecHit2D, x as above. io_ch_nrhz10 is -1 for CSC.
- GEM, ME0, RPC rows: all five branches -1.
- Inputs. DT: hltDt1DRecHits, remade in the job from the stored HLT DT digis (already in the v11b cfg, the RAW has no DT 1D rechits). CSC: hltCsc2DRecHits, stored in the RAW (edmDumpEventContent on the MinBias file 001505d3 and the BsToMuMu file 00916ac8, both list `edm::IdToHitRange<CSCDetId,CSCRecHit2D> "hltCsc2DRecHits" "" "HLT"`). No remake needed.
- A missing collection gives a LogWarning and -1 in that event. A failed geometry look-up gives a LogWarning and the hit is not counted. Both carry a FIXME. Neither happened in the pilots (no MuhltProbe warning in any log).
- Diffs against code/Muhlt (v11b): code/diff-MuhltProbeNtuple.cc.txt, code/diff-probe_cfg.py.txt.

## Pilots (output /ceph/users/yagil/muhlt/probe-v12-pilot)
Same command as the production: `cmsRun probe_cfg.py inputFiles=file:<in> maxEvents=N outputFile=<x>.root ioMaxAbsDx=50 nThreads=1` (code/run_pilot.sh).
- v12 BsToMuMu 00916ac8, 20 events, then 100 events.
- v12 MinBias 001505d3, 100 events.
- v11b MinBias 001505d3, 100 events, rerun from the v11b production area at the same time (timing and memory reference, no rebuild there).

## Results [M], NOT CHECKED
1. Pre-existing branches identical to v11b. MinBias 001505d3, 100 common events: 156 of 156 v11b branches identical, array by array, against the v11b production output (out/compare_v11bprod_v12_minbias.txt) and against the v11b rerun (out/compare_v11brerun_v12_minbias.txt). v12 has 5 new branches only.
2. Order nrh5 <= nrh10 <= nrh20 <= nrh holds in every DT and CSC row (BsToMuMu 272 DT + 21037 CSC rows, MinBias 67 + 19989), nrhz10 >= 0 for every DT row and -1 for every CSC row, all GEM/RPC rows -1 (out/pilot_checks.txt).
3. Frame check. BsToMuMu CSC segments owned by a signal muon with |dx| < 2 cm: nrh5 >= the segment's hit count in 143 of 143. DT, 34 such segments: nrh5 median 8 (phi hits), never 0.
4. Plot out/nrh10_me1_pt2to5.png (table out/nrh10_me1_pt2to5.csv). ME1, general tracks 2 < pT < 5 GeV, one entry per chamber row. BsToMuMu tracks matched to a signal muon (trk_tp >= 0), against all MinBias tracks. Left all ME1 rows, right rows with the track inside the chamber (my addition).
   - Inside the chamber: signal-muon rows 107, nrh10 >= 6 in 49 (median 3). MinBias rows 6535, nrh10 >= 6 in 1390 (median 0).
   - Small signal sample (60 tracks, 107 rows). Not a result about separation.
5. Zero rows (out/zero_rows_diag.txt). 48 of 107 signal-muon ME1 inside rows have nrh10 = 0. Two causes seen.
   - ME1/1 is split into ring 1 (ME1/1b) and ring 4 (ME1/1a) chambers that share one surface. The builder makes a row for both (3444 and 3439 inside rows in BsToMuMu), and each rechit belongs to one ring. So one of the two rows is empty by construction. The ME1/1 count of a track is the sum of its ring 1 and ring 4 rows.
   - At 2-5 GeV some muon hits are more than 10 cm from the extrapolated track (e.g. evt 2 trk 821 ME1/2: nrh 5, nrh10 0).
   - Per track (best ME1 inside row): signal 16 of 60 tracks have nrh10 = 0, MinBias 1106 of 3016.

## Timing and memory [M], same machine, same time, nice 19, 1 thread
| run | wall | user CPU | peak RSS |
|---|---|---|---|
| v11b MinBias 100 ev | 6:02 | 222 s | 2.65 GB |
| v12 MinBias 100 ev | 6:02 | 228 s | 2.66 GB |
| v12 BsToMuMu 100 ev | 6:29 | 249 s | 2.60 GB |
| v12 BsToMuMu 20 ev | 2:14 | | 2.64 GB |
About 3.2 s per event in the event loop for both versions on MinBias (first to last event 15:02:45 to 15:08:08 in both logs). v12 adds no visible time or memory. The 1.5 GB quoted for v11b is not what /usr/bin/time measures here: v11b itself peaks at 2.65 GB.

## Choices made here, for him
- DT hit position is the wire position (mean of the left and right hypotheses of the 1D pair). The drift side is not resolved, so a hit can sit up to 2.1 cm from its true position.
- All DT rechits of the chamber are counted, at all times (no BX or time cut). The same for CSC.
- ME1/1a (ring 4) and ME1/1b (ring 1) rows are counted separately, as the builder's chamber ids are. Summing them is left to the analysis.
- io_ch_nrhz10 is -1 for CSC.
- Plot: trk_tp >= 0 as asked (no prompt cut), one entry per row (a track can enter several rows), unit area, extra panel with the track inside the chamber.

## Not done
- No production. No independent recomputation.
- The helper scripts copied in code/probe-v12/Muhlt/Probe/test (run_probe.sh etc.) were not edited and still point to the v11b area.
