# Muons the fixed L1 misses, event by event (14 Dec 2026)

NOT CHECKED. Candidate results. No independent recomputation. Counts are small (23 muons in 20 events).

Request. A. Yagil, 14 Dec 2026 about 17:30 PT, "yes to look at the events missed".
Made 17:30 to 17:50 PT by a sub-agent (Opus 5.5) on cgpu-1, CPU only. Two cmsRun jobs (one thread, nice 19, 2 min, 1.5 GB each).
Conditions. CMSSW_20_1_0_pre5, PU200, D128, RelValBsToMuMu_14TeV GEN-SIM-DIGI-RAW. Area /ceph/users/yagil/muhlt/l1test/CMSSW_20_1_0_pre5
(patch of stub-test-v2, barrelTpsEtaFromZ). Released = (a), fixed = (b), same job, same events.

## Bottom line [M for the counts, I for the reading]
- With the fixed L1 a barrel stub now matches every track that points at it in eta. Several tracks then compete for the same
  stub, and the GMT cleaning keeps only the highest quality. That decides most of the cases here.
- Lost by the fix (all 10 studied).
  3 have no own DT sim hit (2 also no CSC). The released match used another particle's stub. Losing them is correct.
  2 had a released match to a DT stub in a wrong wheel (eta-incompatible, accepted only by the released eta). Their own
  eta-compatible stubs fail the coord1 (phi) window in the fixed L1.
  5 have own eta-compatible stubs that match in the fixed L1, but the premuon is removed in the cleaning by a premuon of
  higher quality on the same stubs. The winner is a hadron track in 4 (pi, pi, pi, p) and a real 9 GeV muon in 1.
- Missed although they reach 2 or more DT stations (13 studied of 52, 11 chosen without regard to cause).
  coord1 window 6, cleaning lost to higher quality 3, cleaning tie 2, no stub near 1, no L1 track 1.
- Two candidate emulator issues show up, not tested by a fix.
  (1) Barrel coord2 (bending) of the tps stubs is on a scale about 21 times coarser than the propagation (median ratio 21,
  16 stub pairs on the studied muons' tracks). The coord2 match therefore never fires for a true low-pT barrel muon, while other tracks get it
  by chance. coord2 is not needed for a barrel match, but it adds about 30 to the quality and so decides the cleaning.
  (2) In the cleaning, two premuons of equal quality that share their stubs remove each other (strict ">"), so neither
  survives. Seen in 2 of 13.
- Expected physics. No L1 track (1), no stub near (1), no own DT hits (3 of the lost). The coord1 window misses (6 muons)
  are the usual reach of multiple scattering and energy loss at 3-5 GeV. But in 5 of 6 the stub is further in the bending
  direction than predicted, by 14-29 units on both stations, and 5 of 6 are beyond 15 units, the largest window the 4-bit
  sigma allows. Whether the propagation is biased at low pT is open (5/6 is not significant).

## What the GMT does (L1Trigger/Phase2L1GMT, CMSSW_20_1_0_pre5, read in the l1test area, identical to the release)
- Input tracks. pt >= 2.0 GeV and >= 4 stubs (plugins/Phase2L1TGMTTkMuonProducer.cc lines 65-71, minTrackStubs 4 in gmtTkMuons_cfi).
- Stubs are split by nonant (src/TPS.cc lines 137-155). Every track is tested against every stub of its nonant (src/TPSAlgorithm.cc 597-610).
- Propagation (TPSAlgorithm.cc 211-431). coord1 = (phi + dphi_c1) >> 3, units 2 pi / 1024 = 0.00614 rad. Barrel coord2 = dphi_c2 >> 3 (line 381),
  endcap coord2 = (phi + dphi_c2) >> 3 (383). Windows sigma_coord = res0 + res1 |k|, clamped to [2, 15] (385-403, SIGMAMAX 4 bits).
  Track eta in stub units = eta / 32 (405-406), window sigma_eta (408-412).
- Match (454-563). coord1 passes if |delta| <= sigma_coord1 and quality bit 1 (464). coord2 likewise with bit 2 (476).
  eta1 passes if |delta| <= sigma_eta1, +6 when etaQuality = 0 (491-501). eta2 needs etaQuality bit 2 (511-515).
  Barrel (527-537). valid = coord1 and (eta1 or eta2). Quality 32 - dcoord1/4, plus 32 - dcoord2/4 when coord2 also matches.
  Endcap branch (540-558). valid = (coord1 and eta1) or (coord2 and eta2) or a third case.
- Station requirement. There is none. A premuon is valid with one matched stub (628-631). numberOfMatches and the quality
  bits (164-175) are set but do not cut. Quality = sum of the best match per layer + pt / 32 (612, 630).
- Cleaning (TPS.cc 78, TPSAlgorithm.cc 55-96, cleanMuon 721-771). For each premuon, every other premuon that uses the same stub
  address on a layer removes that layer from it, unless its own quality is strictly higher (767-770). A premuon with no layer
  left is discarded. Equal qualities remove each other.
- Output. Sorted by pt, at most 12 (TPS.cc 91). Never reached here (at most 9 kept).

## How it was done
1. code/select_muons.py. From the signal-samples study out/truth.csv.gz, the 10 lost muons (rel_found 1, fix_found 0) and the 52
   BsToMuMu prompt barrel 3-5 GeV muons with >= 2 sim DT stations and fix_found 0 (out/selected.csv). The 4 lost of the inside-out
   postfix study (per_muon_flags.csv lost_IO) are among the 10 (evt 174720 tp1, 26698, 103403, 251701).
2. code/make_event_lists.py. 20 events. All 9 events of the 10 lost muons. The 5 misses in the first 100 events of the two v2 files.
   6 misses drawn at random (seed 20261214) among the 31 misses in the 6 files of the lost group. Two lost muons are also misses.
3. code/rerun_tkmu_verbose_cfg.py. The tested stub-test config, plus eventsToProcess, TPS and trackMatching verbose = 1 into a
   MessageLogger file, and the L1 tracks kept. Jobs code/run_job.sh via code/launch.sh. Outputs /ceph/users/yagil/muhlt/l1test/out-misses/<job>/.
4. code/dump_misses.py (the v2 dump plus L1 tracks and the tk muon's L1 track key), code/parse_tps_log.py (every propagation and
   match, premuons, cleaning), code/analyze_misses.py (per muon), code/classify.py (cause per muon), code/run_dump_parse.sh.
   Checks code/check_parse.py, check_stub_address.py, check_coord2.py, check_eta2.py, winners_truth.py.
The muon's L1 track = the L1 track with momentum().perp() equal to the ntuple tp_l1trk_pt (truth-matched by TTTrackAssociationMap).
For evt 179803 two L1 tracks have that pt. The one at dR 0.002 from the truth muon is taken (the other is at 2.3).

## Validation [M] (out/validation.txt, out/check_parse.log)
- Rerun (a) equals the stored L1 tracker muons in all 20 events (hwPt, hwEta, hwPhi, hwQual, nStations). 20 of 20.
- Rerun (a) and (b) give the ntuple l1tk and l1tkfix pT lists in all 20 events. 40 of 40.
- Parsed log. Valid premuons = premuons in the cleaning, and kept = output tk muons, output inside kept, in all 40 (event, collection).
- The verbose printout repeats the match of each matched stub (TPSAlgorithm.cc 699-713). These repeats are dropped in the parser.

## Per muon [M, NOT CHECKED] (full table out/summary_per_muon.md, every stub test out/detail.txt)
Units. coord in 0.00614 rad, eta in 0.0246. "d/w" = |stub - propagated| / window. "sim DT" = stations with own DT sim hits.
"seg" = stations with own reco DT segments. Released match = what the released L1 found it with.

| group | evt | pT | eta | q | sim DT | seg | L1 track pT, eta | released match | fixed L1 | cause |
|---|---|---|---|---|---|---|---|---|---|---|
| lost | 166074 | 2.62 | -1.43 | + | 0 (CSC 3) | - | 2.64, -1.43 | DT wh-1 sec4 st3 via endcap branch, coord2 and wrapped eta | no match | released match spurious |
| lost | 174108 | 2.64 | -0.92 | + | 0 | - | 2.60, -0.92 | DT wh-2 sec7 st1 + EC | valid q94, discarded, winner real muon 3.67 GeV q122 | no own hits, stubs belong to the winner |
| lost | 105216 | 2.64 | +0.35 | - | 0 | - | 2.63, +0.35 | DT wh2 sec0 st1 | valid q33, discarded, winner K q35 | no own hits |
| lost, miss | 166484 | 4.16 | +0.16 | + | 2 | 1 | 4.15, +0.16 | DT wh-1 sec4 st2, fixed eta 22/10 fails | own wh0 st1, st2: eta 1/10, 2/10, coord1 19/12, 22/13 | coord1 window |
| lost, miss | 103403 | 3.30 | +0.37 | + | 2 | 12 | 3.28, +0.37 | DT wh-2 sec1 st1 etaQ0, fixed eta fails | own wh1 st1, st2: eta 4/11, 4/15, coord1 21/15, 18/15 | coord1 window |
| lost | 174720 | 3.83 | +0.56 | + | 1 | 1 | 3.81, +0.56 | DT wh1 sec4 st1, fixed eta passes | valid q33, discarded, winner pi 2.59 GeV q93 | cleaning, higher |
| lost | 174720 | 4.24 | +0.91 | - | 2 (CSC 1) | 12 | 4.19, +0.92 | EC st1 | valid q127 (EC + DT st1, st2), discarded, winner pi 3.53 q157 | cleaning, higher |
| lost | 26698 | 5.62 | +0.92 | - | 2 (CSC 1) | 12 | 5.61, +0.92 | EC st1 | valid q65 (EC + DT st2), discarded, winner pi 2.59 q93 | cleaning, higher |
| lost | 119815 | 3.35 | -0.81 | + | 1 | 1 | 3.41, -0.82 | DT wh-2 sec9 st1, fixed eta passes | valid q34, discarded, winner p 3.75 q35 | cleaning, higher |
| lost | 251701 | 5.51 | +0.54 | + | 4 | 123 | 5.54, +0.54 | DT st1 + st4, fixed eta passes | valid q95, discarded, winner real muon 9.19 GeV q199; own st2, st3 coord1 11-12/9-10 | cleaning, higher |
| miss | 268178 | 3.42 | -0.77 | - | 2 | - | 3.42, -0.77 | none | own wh-2 st1, st2: eta 5/15, 6/14, coord1 20/15, 20/15 | coord1 window |
| miss | 250803 | 3.76 | -0.39 | - | 3 | - | 3.77, -0.39 | none | own wh-1 st2, st3: eta 0/15, 2/15, coord1 25/14, 29/15 | coord1 window |
| miss | 251788 | 4.24 | +0.43 | + | 2 | 1 | 4.30, +0.43 | none | own wh1 st1, st2: eta 0/9, 1/15, coord1 14/12, 15/12 | coord1 window |
| miss | 252842 | 4.03 | +0.39 | + | 2 | - | 4.05, +0.39 | none | own wh1 st1, st2: eta 3/9, 3/15, coord1 23/13, 23/13 | coord1 window |
| miss | 179803 | 3.24 | +0.51 | - | 2 | - | 3.24, +0.51 | none | valid q34 (st2), discarded, winner pi 6.0 q37; st1 coord1 27/15 | cleaning, higher |
| miss | 180671 | 3.76 | +0.41 | - | 3 | 123 | 3.79, +0.41 | none | valid q99 (st1, st2, st3), discarded, winner K 2.97 q128 | cleaning, higher |
| miss | 121030 | 3.87 | -0.33 | + | 2 | 1 | 3.81, -0.33 | none | valid q33 (st1), discarded, winner pi 2.66 q34; st2 coord1 15/14 | cleaning, higher |
| miss | 268666 | 3.89 | -0.07 | + | 2 | 12 | 3.89, -0.07 | none | valid q66 (st1, st2), discarded, other premuon q66 shares both, also discarded | cleaning, tie |
| miss | 180306 | 3.38 | +0.43 | + | 2 | 12 | 3.38, +0.43 | none | valid q63 (st1, st2), discarded, other premuon q63 shares both, also discarded | cleaning, tie |
| miss | 252974 | 3.39 | +0.37 | + | 2 | - | 3.33, +0.38 | none | no stub within 31 units in coord1 | no stub near |
| miss | 121708 | 4.89 | -0.52 | - | 3 | 234 | none | none | no L1 track (ntuple tp_nl1trk 0) | no L1 track |
Winner truth from the ntuple l1tkfix_tp_pdg of the kept premuon (out/cleaning_winners_truth.csv). Tie partners are not in the output,
so their truth is not in the ntuple. Their tracks have no truth muon within dR 0.05 (nearest 0.24 and 0.48).

## Causes with counts [M counts, I classes]
Lost by the fix (10 of 10 studied).
| cause | n | expected physics or issue |
|---|---|---|
| no own DT sim hit, released match spurious | 3 | correct to lose |
| released matched a wrong-wheel stub, own stubs fail coord1 | 2 | as the coord1 window class below |
| own stubs match, removed in cleaning by higher quality | 5 | cleaning ranking, candidate issue (1) |
Missed with >= 2 sim DT stations (13 studied, of which 11 chosen without regard to cause).
| cause | all 13 | the 11 | expected physics or issue |
|---|---|---|---|
| coord1 window on own eta-compatible stubs | 6 | 4 | mostly physics, see the bias note |
| cleaning, lost to higher quality | 3 | 3 | candidate issue (1) |
| cleaning, tie, both removed | 2 | 2 | candidate issue (2) |
| no stub near in coord1 | 1 | 1 | no DT trigger primitive near, physics or DT TP |
| no L1 track | 1 | 1 | tracker |
With 11 muons the shares carry wide intervals (for example 5 cleaning of 11, 68% CP 0.28 to 0.64). Counts only.

## Evidence for the two candidate issues [M, NOT CHECKED]
(1) Barrel coord2 scale (out/check_coord2.log). Barrel tps coord2 = phiBend / 256 (plugins/Phase2L1TGMTStubProducer.cc, convertToHybrid,
"stub.coord2() / 256"). One unit is then 256 x 0.49e-3 = 0.125 rad (offline_coord2 = phiBend x 0.49e-3,
src/L1TPhase2GMTBarrelStubProcessor.cc setOfflineQuantities), while the propagated coord2 unit is 0.00614 rad. Expected ratio 20.4.
On the 16 matched DT stub pairs on the studied muons' tracks (fixed L1) with stub coord2 not 0, prop_c2 / stub_c2 has median 21, and 14 of 16 have the same sign.
In units of 0.00614 rad the stub bend is of the size of the prediction (median ratio 0.92, 102 pairs passing coord1 and eta).
Stub coord2 values are -5 to +5, predictions -105 to +143. coord2 matched in 1 of these 20 pairs.
Winners with coord2 matched on a layer (layer quality 58-64) in 5 of the 10 cleaning losses.
(2) Ties. evt 268666 both premuons quality 66, evt 180306 both 63, each pair shares all its stubs, all four discarded.

## Anything odd
- The released L1 tests DT stubs also in the endcap branch (track |eta| above the layer's barrelLimit, TPSAlgorithm.cc 281, 540-558).
  There a DT stub's coord2 (bend, about 0) is compared with a phi position (line 383). evt 166074 matched this way, with the released
  eta -9009 wrapped to 8 bits (-49) passing. The fix removes it here, but the coord2 comparison of DT stubs in the endcap branch
  stays (candidate).
- Fixed eta2 from the slope k is wrong in wheels +-2 (out/check_eta2.log). eta2 differs from eta1 by more than 3 units in 15 of 17
  etaQuality-3 stubs of wheels +-2 (10 of opposite sign), and in 7 of 31 of wheels +-1, 0 of 11 in wheel 0. The values fit a wrap of k
  at +-1 (16-bit k, LSB 2 / 2^16, so |dz/dr| <= 1, |eta| <= 0.88). Example evt 174720, wheel 2 station 1, z / R gives 1.09, stored k -0.925 = 1.075 - 2.
  The barrel match accepts eta1 or eta2, so eta1 carries it, but a wrapped eta2 can also let a wrong track pass.
- The muon's own DT stubs are present in all coord1-window cases, often without an own reco DT segment in that station ("seg" column).
- MuonStub addresses are unique per (event, layer) here (out/check_stub_address.log), so the cleaning overlaps are real stub sharing.
- Low-pT tracks of opposite charge from phi up to 2 rad apart propagate onto the same MB1 stub (evt 174108, 174720). This is what
  makes stubs shared at PU200.

## Choices for A. Yagil to confirm
1. Which events. All lost, the 5 misses already in the v2 files, 6 random misses from the lost-group files (20 events, the limit).
   The random 6 come from 6 of the 11 BsToMuMu files only.
2. Muon's L1 track by exact pT to tp_l1trk_pt, tie broken by dR to the truth muon (1 case).
3. Cause classes and their order (code/classify.py header). "Own" stub = eta-compatible in the fixed eta and in the expected
   wheel and station. No stub-level sim truth exists in the dump, so "own" is inferred [I].
4. Hadron or muon for the winners from the L1 track truth in the ntuple.

## Not done
- No independent recomputation. The key numbers can be recomputed from out/summary_per_muon.csv, out/per_muon_stubs.csv,
  out/cleaning_competitors.csv and the per-job tables in out/lost/, out/miss/.
- Only 13 of 52 misses and none of the 3-5 GeV misses with fewer than 2 stations. No other sample.
- The two candidate issues are not tested by changing the code (coord2 scale, tie rule). A test is cheap: same 20 events with a
  patched stub coord2 (offline bend in coord units) and/or ">=" ties, compare found and fakes.
- The low-pT coord1 bias is not measured on found muons (would need the same verbose rerun on more events).
- No git commit or push. STATE.md not updated. No plots (no histogram was asked or needed).
