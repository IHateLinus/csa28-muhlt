# Why barrel muons have no L1 tracker muon in the dR < 0.02 cone (14 Dec 2026)

NOT CHECKED. Candidate results. No independent recomputation yet.

Request. A. Yagil, approved 14 Dec ~15:08 PT, "do all as suggested" (item 3 of the 14:57 list, barrel L1 tracker muon missing).
Starting point. BsToMuMu barrel 2-5 GeV, 19 of 202 prompt muons have an L1 tracker muon within dR < 0.02 of their own track
(studies/io-match/2026-12-14-lowpt-cuts-v1/out/seeding_eff.csv). Reproduced exactly here (out/repro_seeding_eff.csv).

## Inputs
- probe-v11b pilot ntuples, 500 events each. BsToMuMu, SingleMuPt10, SingleMuPt100, ZMM (/ceph/users/yagil/muhlt/probe-v11b-pilot).
- probe-v11b-prod-v1 files whose .log ended with "RUN END rc=0" when the build ran at 15:13 PT (out/prod_files_used.txt).
  WToMuNu 7 files, ZMM 5 files (other RAW files than the pilot, counted together with the pilot as ZMM), SingleMuPt1000 4 files.
- All CMSSW_20_1_0_pre5, PU200, D128. The L1 tracker muons are the release l1tTkMuonsGmt as stored in the RAW.

## Definitions (code/build.py and code/analyze.py headers)
- Prompt muon. Signal muon TrackingParticle, pT > 2, |eta| < 2.4, production radius < 1 cm. Denominator is those with an
  own general track (tp_trk). Region and pT bin from the own track (barrel |eta| < 0.83, overlap 0.83-1.24, endcap 1.24-2.4).
- In cone. Any L1 tracker muon within dR < 0.02 of the own track, both at the origin.
- Own L1 tracker muon. One whose L1 track has this muon as truth (l1tk_tp).
- L1 track. tp_nl1trk > 0, an L1 track from l1tTTTracksFromTrackletEmulation:Level1TTTracks (the exact input of the GMT
  tracker-muon producer, gmtTkMuons_cfi.py) whose truth is this muon. The L1 tracks themselves are not stored, only this count
  and the highest pT. The GMT also requires 4 tracker stubs (minTrackStubs). The stub count is not stored.
- Muon system reached. Own sim hits (PSimHits of the muon itself) in DT and CSC stations, tp_nst_dt + tp_nst_csc.
  MB1 and MB2 sim means the mean position of own DT sim hits in station 1 or 2 exists.
- Own reco segments. io_seg rows on the own track's chambers whose segment is owned by this muon (io_seg_tp), no dx cut.
- L1 SA found. The decided truth rule (dR at the SA's own station < 0.1, compare_ab_v1.truth_dr) for the GMT bypass list l1sb.
- Exclusive cause, first that applies. in_cone. own_out (own L1 tracker muon outside 0.02). other_near (another one within
  0.1). no_l1trk. no_mu_hits (L1 track, no own DT/CSC sim hit). one_station. two_plus (2 or more stations).
- Intervals are 68% Clopper-Pearson.

## Main numbers [M, NOT CHECKED] (out/table_main.csv)
BsToMuMu, prompt muons with own track.

| region | pT | in cone 0.02 | L1 track | reaches DT/CSC | >=2 stations (sim) | own reco segs >=2 st | L1 SA (l1sb) |
|---|---|---|---|---|---|---|---|
| barrel | 2-3 | 0/80 | 78/80 | 0/80 | 0/80 | 0/80 | 0/80 |
| barrel | 3-5 | 19/122 [0.12,0.20] | 119/122 | 91/122 | 72/122 | 54/122 | 14/122 |
| barrel | 5-10 | 36/98 [0.32,0.42] | 96/98 | 98/98 | 98/98 | 94/98 | 71/98 |
| overlap | 2-3 | 7/33 | 32/33 | 12/33 | 4/33 | 2/33 | 0/33 |
| overlap | 3-5 | 42/69 | 68/69 | 64/69 | 55/69 | 45/69 | 25/69 |
| endcap | 2-3 | 62/77 | 73/77 | 77/77 | 77/77 | 70/77 | 0/77 |
| endcap | 3-5 | 149/163 | 156/163 | 163/163 | 162/163 | 158/163 | 18/163 |

Barrel at higher pT, same quantity (in cone 0.02).
SingleMuPt10 5-10 GeV 40/149 [0.23,0.31], 10-20 GeV 39/133 [0.25,0.34]. SingleMuPt100 119/346 [0.32,0.37]. SingleMuPt1000 79/220.
ZMM above 20 GeV 125/414 [0.28,0.33]. WToMuNu above 20 GeV 37/121. In the same bins the endcap is 0.95-0.98 and the overlap 0.71-0.90.
In all these barrel bins the muon has an L1 track (0.98 or more) and own sim hits in 2 or more stations (0.96 or more).

## Answers to the four questions
1. Cone too tight? No. The own L1 tracker muon, when it exists, is within dR 0.009 of the own track for 99% of muons in
   every region (largest 0.022 in the barrel). BsToMuMu barrel 2-5 GeV has 19 in 0.02, 20 within 0.1, 23 within 0.3. The own one
   is outside the cone for 1 of 202. A looser cone does not help.
2. L1 track. It exists for 197 of 202 BsToMuMu barrel 2-5 GeV muons, and for 0.95 or more in every bin. It is not the cause.
3. Muon system. BsToMuMu barrel 2-3 GeV, 0 of 80 have any own sim hit in a DT station. They range out before MB1.
   3-5 GeV, 91 of 122 reach a DT station, 72 reach 2 or more, 78 have MB1 sim hits, 76 MB2. Overlap 2-3 GeV, 12 of 33 reach a station.
   Endcap 2-5 GeV, 240 of 240 reach a station (larger momentum at the same pT).
4. L1 SA nearby (l1sb). Barrel 2-3 GeV 0 of 80, 3-5 GeV 14 of 122. Not a usable seed at low pT.

## Causes for BsToMuMu barrel 2-5 GeV (202 muons, exclusive)
- In cone 19.
- Own L1 tracker muon outside the cone 1. Another one within 0.1, 0.
- No L1 track 5.
- L1 track but no own DT/CSC sim hit 108 (2-3 GeV 78, 3-5 GeV 30). Physics, the muon stops before the muon stations.
- L1 track, own sim hits in 1 station 17.
- L1 track, own sim hits in 2 or more stations, no L1 tracker muon 52. Of these, 44 have own reco segments, 36 in 2 or more stations.

## Second cause, at all pT. Barrel L1 tracker muons exist for only about 30% of the muons that reach the muon system
[M] Above 5 GeV, barrel muons with an L1 track and 2 or more stations get an L1 tracker muon in the cone for only 0.23-0.42
(table above), flat in pT from 5 GeV to 1 TeV, in every sample. Overlap 0.71-0.90, endcap 0.93-0.98.
[M] In-cone fraction against |eta| (out/incone_vs_eta.png, table_incone_vs_eta.csv, pT > 5, 2 or more stations). About 0.1-0.3
at |eta| < 0.5, about 0.5-0.6 at 0.5-0.8, a dip at 0.8-0.9, about 1.0 above 0.9. Same shape in all 6 samples.
[M] The barrel own L1 tracker muons have 1 matched station in 422 of 511 (pT > 5). In the endcap mostly 3-4 (out/summary.txt).
[I, code reading, not tested] Candidate mechanism. The tracker-muon matching (TPSAlgorithm::match in TPSAlgorithm.cc)
compares the track eta (track eta bits divided by 32) with stub eta1() and eta2(), both converted to ap_int<8>. MuonStub.h
line 154 documents eta1 as an eta coordinate in units of 3.0/512.
Barrel stubs are built by L1TPhase2GMTBarrelStubProcessor::buildStubwithZandkSlope (the only builder called in makeStubs),
which puts the DT theta digi z (16 bit, 1500/65536 cm) into eta1 and the slope k into eta2 (stub.setEta(z, k, 3), and without
a theta digi z_center, k_center with eta quality 0). So the barrel eta test compares eta with z and k in other units, truncated
to 8 bits. This is the same z-in-the-eta-field cause as L1 emulator issue 2 (there in the offline eta used for OMTF), here
reaching the hardware eta used by the tracker muon. A test needs a rerun of the GMT tracker-muon producer with barrel stub eta
in eta units. Not done.

## Minor
- GMT cap of 12 tracker muons per event (TPS.cc, sort(..., 12)). 31 of 3469 events are at 12. 14 missed muons are in such events.

## What this means for the seeding question [I]
- Below about 3 GeV in the barrel no seed from the muon system can exist, because the muons do not reach MB1. A looser cone or
  an L1 SA seed does not change that. Only a selection without muon hits could keep them, which is a fake-rate question.
- From about 3.5 GeV up, the barrel loss is mostly the L1 tracker muon itself (about 70% missing at every pT). This is a
  candidate L1 issue for the L1 group, with the code mechanism above still to be confirmed by a rerun.
- The L1 SA (l1sb) is found for 0.67-0.91 of barrel muons above 5 GeV, and the outside-in path already uses it.

## Files
- code/build.py (per-muon table), code/analyze.py (tables, plots), code/run.sh (build or analyze).
- out/per_muon.csv.gz, one row per prompt muon, the source of every number. out/events.csv.gz, n_l1tk per event.
- out/table_main.csv (counts and 68% CP for every condition, sample, region, pT bin), table_missing_detail.csv,
  table_barrel_nst_sim.csv, table_incone_vs_eta.csv, repro_seeding_eff.csv, summary.txt (the analyze.log text).
- Plots. fractions_<sample>.png, causes_BsToMuMu.png, causes_SingleMuPt10.png, dr_l1tk_BsToMuMu.png, dr_l1tk_SingleMuPt10.png
  (with underflow, overflow and none-in-event bins), incone_vs_eta.png.

## Choices made here (for A. Yagil)
1. Region and pT bin from the own track (as seeding_eff.csv). Truth values are also in the csv.
2. In cone uses any L1 tracker muon (as the seeded inside-out rule). Own L1 tracker muon by L1 track truth.
3. "Reaches the muon system" from own sim hits in DT and CSC (RPC and GEM not counted). Reco segments shown beside it.
4. L1 SA with the decided station truth rule, bypass list l1sb.
5. ZMM pilot and production files counted together (same dataset, disjoint RAW files).
6. pT bins 2-3, 3-5, 5-10, 10-20, above 20 as requested. Above 20 merges very different pT in SingleMuPt1000 and ZMM, shown per sample.

## Not done
- No rerun of the GMT tracker-muon producer with fixed barrel stub eta. The mechanism is not tested.
- DT trigger primitives and GMT stubs are not in the ntuple, so "stub exists but not matched" cannot be shown per muon.
- The L1 track stub count (the GMT needs 4 or more) is not stored.
- No independent recomputation.
