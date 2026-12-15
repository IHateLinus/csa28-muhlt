# Rechit counts near the track against punch-through hadrons, low pT (14 Dec 2026). NOT CHECKED, candidate

## Design note (written before the results)
Question. A. Yagil 14 Dec 2026, "the main BG for these are punch through pions", "these BGs will have a 'shower' of hits not just a segment..", "so we may use these."
Can the number of muon-chamber rechits near the extrapolated track separate real low-pT muons (track pT 3-10 GeV, 16:31 PT) from punch-through hadrons that pass the inside-out selection?

Selection [D]. General track, |eta| < 2.4, within dR < 0.025 (16:24 PT) of an L1 tracker muon of the fixed-L1 collection (l1tkfix_*), with at least 2 DT/CSC stations having a segment that passes the provisional cuts (overlap.cuts(), track pT < 15 GeV, flat 99.5% |dx| and |dy|). Same code path as seeded_io (imported unchanged).

Populations.
- Real muons. Signal samples BsToMuMu, Upsilon1S to mu mu, EtaB to J/psi J/psi. Track of a prompt muon of the main interaction (tp_pt > 2, |tp_eta| < 2.4, production radius < 1 cm, its tp_trk).
- Background samples. SinglePiFlatPt0p7To10 (one pion gun event plus PU200) and MinBias. Each selected track is classed by truth.
  - Punch-through hadrons. The truth particle of the seed's L1 track is a pion, kaon or proton.
  - Decays in flight. The track is a non-prompt muon of the main interaction, or the seed's L1 track truth is a muon (this includes pileup muons, which the ntuple cannot tell from decays in flight).
  - Real muons in background samples (prompt muon of the main interaction), shown apart.
  - No truth (no truth particle for the seed's L1 track), other pdg.

What differs between the populations besides the label.
- Truth source. The ntuple stores truth (tp_) only for muons of the main interaction. A hadron track has no truth of its own. The class comes from the truth of the L1 track of the seed (l1tkfix_tp_pdg). This assumes the L1 track and the general track are the same particle. Checked where possible (tracks of muons of the main interaction, log).
- "Hadron" from the L1 track truth contains true punch-through and hadrons that decay to a muon after the tracker (in the calorimeter). The ntuple cannot separate them. A late decay gives a muon in the chambers, which looks like a real muon. This dilutes any separation.
- pT spectrum. Signal muons fall steeply. Pion gun flat in pT. MinBias falls steeply. Compared in the same pT bin (3-4, 4-5, 5-10) and region. Inside a bin the spectra still differ (shown).
- Eta. Compared per region (barrel < 0.83, overlap 0.83-1.24, endcap 1.24-2.4). Station crossings depend on eta.
- Environment. All PU200. Signal events have more activity in the main interaction (Bs, Upsilon, EtaB) than single-pion events. Rechits from other particles near the track add to both.

Result that would change a decision. If a rechit measure removes a large part of the hadrons (say half or more) at 95% or more real-muon efficiency in the endcap 3-5 GeV bins, it enters the low-pT selection or the planned small BDT. If the hadron rechit counts look like the muon ones, the shower idea is dropped for this region and the selection stays on station count and pull.

Measures [P]. Per station (MB1-4, ME1-4): nrh5, nrh10, nrh20, nrhz10 (DT theta, |y| < 10 cm), all rows of the station summed (ME1/1a and ME1/1b included). Per track: sums over crossed stations, the largest station value, the innermost crossed station value, far hits (nrh20 - nrh5) and the ratio nrh20 / nrh5.
Cuts and the choice of the best measures are derived on even events and tested on odd events.

## Data [M]
CMSSW_20_1_0_pre5, PU200, D128, probe v13 ntuples /ceph/users/yagil/muhlt/probe-v13-prod-v1, read 17:02 PT 14 Dec while the production runs. Only files whose .log ends "RUN END rc=0". List: out/v1/files.txt (37 files).
Events: Pions 100 (1 file, the only pion file copied and produced so far), MinBias 900 (9 files), BsToMuMu 1171 (11), Upsilon1S 182 (6), EtaBToJpsiJpsi 206 (10).
Even/odd split by evt (evt % 2).

## Truth labels, how good [M]
- Proxy check. For every candidate track (in the cone, before the station requirement) that is a muon of the main interaction (trk_tp >= 0), the seed's L1 track truth points to the same muon in 2321 of 2324, and has no truth in 3. Never to a different particle (out/run-build-v1.log). The proxy is good for muons. It cannot be checked for hadrons.
- In the pion sample the gun pion cannot be told from pileup hadrons (tp_ holds muons only). Its selected hadrons (8 at 3-10 GeV) are almost all pileup by rate (50 selected candidates per 100 pion events against 68 per 100 MinBias events in the pilot) [I]. In effect the background here is PU200 pileup hadrons, from both samples.
- Cross-check population. Hadrons (same label) in the signal samples, also pileup. Listed as "hadx" in the tables, never mixed into the background.

## Populations, selected candidates (out/v1/counts_populations.csv) [M]
| population | region | 2-3 (underflow) | 3-4 | 4-5 | 5-10 | >10 |
|---|---|---|---|---|---|---|
| real muons | barrel | 0 | 35 | 114 | 317 | 198 |
| real muons | overlap | 0 | 27 | 49 | 155 | 78 |
| real muons | endcap | 190 | 221 | 162 | 380 | 160 |
| punch-through hadrons | barrel | 0 | 1 | 5 | 0 | 0 |
| punch-through hadrons | overlap | 0 | 0 | 1 | 0 | 0 |
| punch-through hadrons | endcap | 302 | 78 | 16 | 8 | 0 |
| decays in flight | barrel | 0 | 4 | 7 | 9 | 0 |
| decays in flight | overlap | 1 | 4 | 0 | 7 | 0 |
| decays in flight | endcap | 91 | 31 | 8 | 5 | 4 |
Background samples only (Pions + MinBias, 1000 events). Hadrons in the signal samples (cross-check): endcap 3-4 120, 4-5 25, 5-10 19.
- The hadron background is an endcap 3-4 GeV problem. 302 of 406 selected hadrons are below 3 GeV and leave with the new 3 GeV edge.
- Barrel and overlap have 7 hadrons in all. No separation can be measured there.
- Spectra differ inside the endcap. Hadrons sit at higher |eta| (median 2.04 against 1.73 for real muons) and lower pT (median 3.43 against 4.99 GeV, 3-10 GeV) (summary.txt). Plot out/v1/plots/spectra.png.

## What the rechit counts show [M], NOT CHECKED
Endcap, 3-10 GeV, medians, same |eta| bin (out/v1/medians_endcap_etabins.csv):
| |eta| | population | n | hits within 20 cm | within 10 cm | 20 cm / 5 cm | passing stations |
|---|---|---|---|---|---|---|
| 1.6-2.0 | real muons | 269 | 41 | 31 | 1.76 | 4 |
| 1.6-2.0 | punch-through hadrons | 33 | 30 | 19 | 3.45 | 2 |
| 2.0-2.4 | real muons | 214 | 51 | 43 | 1.55 | 4 |
| 2.0-2.4 | punch-through hadrons | 55 | 33 | 20 | 2.85 | 2 |
| 2.0-2.4 | decays in flight | 14 | 42 | 34.5 | 1.54 | 4 |
1. No shower in the plain counts. The hadrons have FEWER rechits near the track than real muons, because they reach fewer stations. Per station they look like a muon. The ME1, ME2 and ME3 counts within 20 cm peak at 6 (one hit per CSC layer) for hadrons as for real muons (stations_n20_pt3-10.png). The ME1 overflow (> 40 hits) is 12/103 for hadrons and 88/911 for real muons. They differ in reach: 0 hits in ME4 for 57/99 hadrons crossing it, 104/787 real muons.
2. A shower-like signature appears in where the hits sit. At the same number of passing stations, hadrons have more hits 5-20 cm from the track relative to those within 5 cm. Ratio (20 cm / 5 cm) medians, endcap 3-10 GeV (medians_endcap_npass.csv): 3 stations hadrons 2.75 (24) against real muons 1.82 (191). 4 stations 3.25 (24) against 1.64 (543).
3. Decays in flight look like real muons in every rechit measure (ratio 1.54 against 1.55 at |eta| 2.0-2.4). No rechit cut removes them.

## Efficiency against rejection, cuts set on even events, quoted on odd events [M], NOT CHECKED
68% Clopper-Pearson. "Removed" = fraction of the background population that fails the cut. Endcap only (out/v1/working_points*.csv, summary.txt, plots/roc_odd*.png).
On the present selection (>= 2 stations), endcap 3-10 GeV. Best measure chosen on even events: hits within 20 cm, summed (keep high).
- Cut 16 hits: real muons 372/385 = 0.97 [0.95, 0.98]. Hadrons removed 6/44 = 0.14 [0.08, 0.21]. Decays in flight removed 0/24. Cross-check hadrons in signal samples 8/85 = 0.09 [0.06, 0.14].
- Cut 20 hits: real muons 360/385 = 0.94 [0.92, 0.95]. Hadrons removed 11/44 = 0.25 [0.18, 0.33]. Cross-check 14/85 = 0.16 [0.12, 0.21].
This measure mostly re-measures station reach, which the earlier cut study (lowpt-cuts-v1) already uses through station count and outermost station.
In addition to >= 3 passing stations (the measure that adds to station count), endcap 3-10 GeV. Best measure on even events: ratio 20 cm / 5 cm (keep low).
- Cut 13: real muons 349/372 = 0.94 [0.92, 0.95]. Hadrons removed 5/24 = 0.21 [0.12, 0.32]. Decays in flight 0/23. Cross-check 10/51 = 0.20 [0.14, 0.27].
- Cut 5.33: real muons 327/372 = 0.88 [0.86, 0.90]. Hadrons removed 9/24 = 0.38 [0.26, 0.50]. Cross-check 14/51 = 0.27 [0.21, 0.35].
Endcap 3-4 GeV alone (>= 3 stations), ratio cut 16: real 92/100 = 0.92 [0.88, 0.95], hadrons removed 5/22 = 0.23 [0.13, 0.35].

## Bottom line [I], candidate, not checked
The rechit counts separate punch-through hadrons from real low-pT muons weakly. At about 94% real-muon efficiency a cut removes about a fifth to a quarter of the selected hadrons, with or without the 3-station cut. The decision criterion of the design note (half the hadrons at 95% efficiency) is not met.
The expected "shower" is not a large hit count. The hadrons that pass the selection look like muons that range out early, with a modest excess of hits away from the track.
Decays in flight are untouched by any rechit measure.
The background statistics are small (24-44 odd hadrons). Hadrons labelled from the L1 track truth also contain hadrons that decay to a muon after the tracker. They would look like muons and limit any rechit cut.

## Choices made here, for him to confirm
1. Hadron label from the seed's L1 track truth (l1tkfix_tp_pdg in 211/321/2212). No general-track truth for hadrons in the ntuple.
2. "Decays in flight" includes pileup muons (L1 track truth is a muon, not a muon of the main interaction).
3. Per-station count = sum over all chamber rows of that station for the track (ME1/1a + ME1/1b, and overlapping neighbour chambers).
4. DT theta count (nrhz10) used as is. CSC rows have no theta count.
5. Ratio = hits within 20 cm / max(hits within 5 cm, 1).
6. Background = Pions + MinBias. Hadrons in the signal samples are a cross-check only.
7. Best measure ranked on even events, endcap 3-10 GeV pooled, at 95% even real-muon efficiency. Real muons with pT > 10 GeV and 2-3 GeV are not used for cuts.
8. Selection uses the existing provisional cuts and >= 2 stations. The 3-station variant is the "in addition" test.

## Files
- code/build.py (per-candidate table), code/analyze.py (tables, plots, working points), code/run.sh (build | analyze, detached, nice 19, 1 thread).
- out/v1/candidates.csv.gz (all candidates, every station variable; the source of every number), out/v1/selected.csv.gz (>= 2 stations, with the measures), out/v1/events.csv, out/v1/files.txt.
- out/v1/counts_*.csv, medians*.csv, working_points.csv, working_points_npass3.csv, summary.txt.
- out/v1/plots: dist_<measure>.png (11 measures, 3 regions x 4 pT bins), stations_<n5|n10|n20|nz10>_pt<bin>.png, spectra.png, roc_odd.png, roc_odd_npass3.png.
- Logs out/run-build-v1.log, out/run-analyze-v1{,b,c,d}.log (each rerun added a table; the numbers of earlier tables did not change). Pilot (one file per sample) out/pilot, out/run-build-pilot.log.

## Not done
- No independent recomputation. All numbers are candidates.
- Only 1 pion file (100 events). Rerun when more pion and MinBias files are produced (code/run.sh build out/v2).
- Barrel and overlap: too few hadrons to measure.
- No combination of measures (BDT). No per-event background rate after the cut.
- Hadrons that decay after the tracker cannot be separated from true punch-through with this ntuple. That needs sim-hit truth for all particles in the muon chambers (a probe change).
