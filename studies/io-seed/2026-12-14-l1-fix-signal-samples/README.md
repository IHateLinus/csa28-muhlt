# Fixed barrel L1 stub eta on all signal samples, and why barrel 3-4 GeV muons are missed (14 Dec 2026)

NOT CHECKED. Candidate results. No independent recomputation yet.

Request. A. Yagil, 14 Dec 2026 about 16:16 PT, "check in more signal samples later" (the barrel L1 stub eta fix of
studies/io-seed/2026-12-14-l1-barrel-stub-test-v2), and why the fixed L1 finds only 4 of 22 BsToMuMu barrel muons at 3-4 GeV.
His hypothesis: low-pT muons barely reach the muon system, maybe only the innermost stations.
Cone dR < 0.025 (A. Yagil 16:24 PT "Dr<0.025 cone").
Made 16:52 to 17:05 PT by a sub-agent (Opus 5.5) on cgpu-1, CPU only, one python process at a time.

## Bottom line [M, NOT CHECKED]
- The fixed L1 recovers the barrel in every signal sample, with no barrel muon lost above 5 GeV.
  Barrel prompt muons above 10 GeV go from 0.19-0.35 (released) to 0.93-1.00 (fixed) in ZMM, WToMuNu, Upsilon, EtaB, Z' 6 TeV and SingleMuPt1000.
- Overlap gains a little (BsToMuMu 225/414 to 261/414), endcap is unchanged muon by muon in every sample except one BsToMuMu muon.
- Lost muons (found by released, not by fixed). 10 in all samples together, all BsToMuMu, 6 in the barrel. All were found by released L1 with a tracker muon of 1 or 2 stations, and the fixed L1 has no tracker muon from this muon's L1 track anywhere. 2 of them have no own DT or CSC sim hit at all, so that released match was to stubs of something else.
- BsToMuMu barrel 3-4 GeV with 11 files. Fixed L1 finds 61/196 = 0.31 [0.28, 0.35] of prompt muons (released 15/196). The earlier 4/22 (2 files) is in line with this.
- Why 3-4 GeV is low. His hypothesis holds for most, not for all.
  Of 196 prompt BsToMuMu barrel 3-4 GeV muons, 77 have no own sim hit in any DT station and none is found.
  35 reach 1 DT station, 12 found. 84 reach 2 or more, 49 found (0.58).
  Of the 135 not found, 100 reach fewer than 2 DT stations and 35 reach 2 or more.
  Of those 35, 23 have own reco DT segments in fewer than 2 stations. Sim hits in a station do not mean a segment there.
- At 4-5 GeV every prompt BsToMuMu barrel muon reaches at least 1 DT station. Fixed L1 finds 119/141. Of the 22 not found, 5 reach 1 station and 17 reach 2 or more.
- When the fixed L1 does not find a 3-5 GeV barrel muon, there is no fixed L1 tracker muon built on its L1 track anywhere in the event (0 of 204, all signal samples, prompt), although an L1 track exists for 198 of the 204. The cone is not the cause.
- Fakes per event (L1 tracker muons with no truth muon within 0.025) go down with the fixed L1 in every signal sample. BsToMuMu 3.480 to 2.979, difference -0.501 [-0.530, -0.472]. Most of the drop is in the endcap and the barrel (table 2).
- Charge (prompt). Every found muon below 200 GeV has the right L1 charge, except 1 EtaB endcap muon at 1.9 GeV (wrong in released and fixed).
  Above 200 GeV the wrong-charge counts are, released then fixed. Z' 6 TeV barrel 1/36 and 4/110, overlap 2/36 and 1/44, endcap 3/52 and 3/52. SingleMuPt1000 endcap 5/82 and 5/82, barrel and overlap 0. Counts only, too few to compare.

## Inputs
- probe v13 ntuples /ceph/users/yagil/muhlt/probe-v13-prod-v1/<sample>/<id>.root, CMSSW_20_1_0_pre5, PU200, D128, RelVal GEN-SIM-DIGI-RAW.
  Only files whose .log ended with "RUN END rc=0" at 16:54 PT. List in out/files_used.txt.
  BsToMuMu 11 files 1171 events, Upsilon1S 5 files 152 events, EtaBToJpsiJpsi 10 files 206 events, ZMM 8 files 685 events,
  WToMuNu 10 files 1000 events, ZpToMM6TeV 3 files 150 events, SingleMuPt1000 1 file 100 events.
  Production was still running. MinBias and SinglePiFlatPt0p7To10 are not signal samples and are not used here.
- l1tk_* = released L1 tracker muons (l1tTkMuonsGmt as stored in the RAW). l1tkfix_* = fixed L1 (GMT rerun with barrel tps stub eta from z and k, as (b) of stub test v2).

## Definitions (code/build.py header)
- Truth muon, as the analyzer defines tp_* (MuhltProbeNtuple.cc and probe_cfg.py). TrackingParticle with |pdgId| 13 from the
  signal interaction (bunch crossing 0, event 0), pT > 0.5 GeV. No production-vertex cut. This set includes muons from decays in
  flight of pions and kaons of the signal event. It is called "signal" below.
- Prompt = signal with production radius sqrt(vx^2 + vy^2) < 1 cm (the muhlt prompt cut). Results are given for both.
  Tables below use prompt. The signal tables are in out/summary.md and out/tables/eff_signal.csv.
- Region by truth |eta| at the vertex. Barrel < 0.83, overlap 0.83-1.24, endcap 1.24-2.4, plus a row |eta| >= 2.4.
- Found. An L1 tracker muon within dR < 0.025 of the truth direction at the vertex (L1 phEta, phPhi against tp_eta, tp_phi).
  Charge, pT and number of stations from the nearest L1 tracker muon in the cone.
- Gained = found by fixed only. Lost = found by released only.
- Fake. An L1 tracker muon with no signal truth muon (any pT > 0.5, any eta) within 0.025. Region by L1 |eta|.
  In signal samples this includes muons from pileup and decay muons of the signal event not in tp_ (pT < 0.5), so it is a
  count of L1 tracker muons with no signal truth muon nearby.
- Sim DT stations = tp_nst_dt, distinct DT stations with PSimHits of the muon itself.
- Own DT segment stations. io_seg rows on chambers of the muon's own general track (io_ch_trk == tp_trk), DT, whose segment is
  owned by this muon (io_seg_tp), within the 50 cm ntuple window. Distinct stations.
- L1 stubs per muon are not stored in the ntuple. For a found muon the L1 tracker muon's numberOfStations is shown.
- Own fixed L1 tracker muon anywhere = one whose L1 track has this muon as truth (l1tkfix_tp), at any dR.
- Intervals. 68% Clopper-Pearson for fractions. Fakes, 16-84% of 2000 bootstrap resamples of the events (seed 12345),
  difference fixed - released on the same resampled events.

## Validation [M] (out/validation.txt)
The two BsToMuMu RAW files of stub test v2 are in probe v13. Probe v13 l1tk equals the v2 dump "stored" and "a", and l1tkfix
equals the v2 dump "b", event by event and object by object (pt, eta, phi, charge, stations), in all events with tracker muons
of the first 100 per file. ALL OK. So l1tkfix is the same fixed L1 as tested in v2.

## 1. Efficiency, prompt truth muons, released and fixed L1 [M, NOT CHECKED] (out/tables/eff_prompt.csv)
k/n = fraction [68% CP], counts only where n < 10. Endcap rows are in out/summary.md (identical in released and fixed except one BsToMuMu muon, endcap < 3 GeV, lost).

BsToMuMu (11 files, 1171 events)
| region | truth pT | n | released L1 | fixed L1 | gained | lost | wrong q rel | wrong q fix |
|---|---|---|---|---|---|---|---|---|
| barrel | < 3 | 220 | 1/220 = 0.00 [0.00, 0.01] | 1/220 = 0.00 [0.00, 0.01] | 1 | 1 | 0/1 | 0/1 |
| barrel | 3-4 | 196 | 15/196 = 0.08 [0.06, 0.10] | 61/196 = 0.31 [0.28, 0.35] | 49 | 3 | 0/15 | 0/61 |
| barrel | 4-5 | 141 | 41/141 = 0.29 [0.25, 0.33] | 119/141 = 0.84 [0.81, 0.88] | 79 | 1 | 0/41 | 0/119 |
| barrel | 5-10 | 235 | 82/235 = 0.35 [0.32, 0.38] | 226/235 = 0.96 [0.94, 0.97] | 145 | 1 | 0/82 | 0/226 |
| barrel | 10-40 | 82 | 29/82 = 0.35 [0.30, 0.41] | 76/82 = 0.93 [0.89, 0.96] | 47 | 0 | 0/29 | 0/76 |
| barrel | 40-200 | 1 | 0/1 | 1/1 | 1 | 0 | 0/0 | 0/1 |
| overlap | < 3 | 96 | 7/96 = 0.07 [0.05, 0.11] | 7/96 = 0.07 [0.05, 0.11] | 1 | 1 | 0/7 | 0/7 |
| overlap | 3-4 | 100 | 45/100 = 0.45 [0.40, 0.50] | 56/100 = 0.56 [0.51, 0.61] | 11 | 0 | 0/45 | 0/56 |
| overlap | 4-5 | 60 | 44/60 = 0.73 [0.66, 0.79] | 49/60 = 0.82 [0.75, 0.87] | 6 | 1 | 0/44 | 0/49 |
| overlap | 5-10 | 125 | 101/125 = 0.81 [0.77, 0.84] | 116/125 = 0.93 [0.90, 0.95] | 16 | 1 | 0/101 | 0/116 |
| overlap | 10-40 | 33 | 28/33 = 0.85 [0.76, 0.91] | 33/33 = 1.00 [0.95, 1.00] | 5 | 0 | 0/28 | 0/33 |

Upsilon1S (5 files, 152 events)
| region | truth pT | n | released L1 | fixed L1 | gained | lost |
|---|---|---|---|---|---|---|
| barrel | < 3 | 7 | 0/7 | 0/7 | 0 | 0 |
| barrel | 3-4 | 16 | 1/16 = 0.06 [0.01, 0.19] | 5/16 = 0.31 [0.19, 0.47] | 4 | 0 |
| barrel | 4-5 | 7 | 2/7 | 6/7 | 4 | 0 |
| barrel | 5-10 | 41 | 13/41 = 0.32 [0.24, 0.41] | 37/41 = 0.90 [0.83, 0.95] | 24 | 0 |
| barrel | 10-40 | 62 | 18/62 = 0.29 [0.23, 0.36] | 62/62 = 1.00 [0.97, 1.00] | 44 | 0 |
| barrel | 40-200 | 5 | 2/5 | 5/5 | 3 | 0 |
| overlap | 5-10 | 18 | 16/18 = 0.89 [0.76, 0.96] | 16/18 = 0.89 [0.76, 0.96] | 0 | 0 |
| overlap | 10-40 | 25 | 19/25 = 0.76 [0.64, 0.85] | 22/25 = 0.88 [0.78, 0.94] | 3 | 0 |

EtaBToJpsiJpsi (10 files, 206 events)
| region | truth pT | n | released L1 | fixed L1 | gained | lost |
|---|---|---|---|---|---|---|
| barrel | < 3 | 132 | 0/132 = 0.00 [0.00, 0.01] | 0/132 = 0.00 [0.00, 0.01] | 0 | 0 |
| barrel | 3-4 | 54 | 3/54 = 0.06 [0.03, 0.11] | 22/54 = 0.41 [0.33, 0.48] | 19 | 0 |
| barrel | 4-5 | 27 | 10/27 = 0.37 [0.27, 0.48] | 25/27 = 0.93 [0.84, 0.97] | 15 | 0 |
| barrel | 5-10 | 68 | 19/68 = 0.28 [0.22, 0.34] | 61/68 = 0.90 [0.85, 0.93] | 42 | 0 |
| barrel | 10-40 | 47 | 9/47 = 0.19 [0.13, 0.27] | 45/47 = 0.96 [0.90, 0.98] | 36 | 0 |
| overlap | 3-4 | 28 | 17/28 = 0.61 [0.50, 0.71] | 19/28 = 0.68 [0.57, 0.77] | 2 | 0 |
| overlap | 4-5 | 14 | 10/14 = 0.71 [0.55, 0.85] | 11/14 = 0.79 [0.62, 0.90] | 1 | 0 |
| overlap | 5-10 | 28 | 24/28 = 0.86 [0.76, 0.92] | 26/28 = 0.93 [0.84, 0.97] | 2 | 0 |
| overlap | 10-40 | 26 | 19/26 = 0.73 [0.62, 0.82] | 25/26 = 0.96 [0.88, 0.99] | 6 | 0 |

ZMM (8 files, 685 events)
| region | truth pT | n | released L1 | fixed L1 | gained | lost |
|---|---|---|---|---|---|---|
| barrel | < 3 | 16 | 0/16 = 0.00 [0.00, 0.11] | 0/16 = 0.00 [0.00, 0.11] | 0 | 0 |
| barrel | 5-10 | 7 | 0/7 | 6/7 | 6 | 0 |
| barrel | 10-40 | 220 | 74/220 = 0.34 [0.30, 0.37] | 212/220 = 0.96 [0.95, 0.98] | 138 | 0 |
| barrel | 40-200 | 142 | 48/142 = 0.34 [0.30, 0.38] | 142/142 = 1.00 [0.99, 1.00] | 94 | 0 |
| overlap | 10-40 | 92 | 71/92 = 0.77 [0.72, 0.82] | 89/92 = 0.97 [0.94, 0.99] | 18 | 0 |
| overlap | 40-200 | 69 | 59/69 = 0.86 [0.80, 0.90] | 67/69 = 0.97 [0.93, 0.99] | 8 | 0 |

WToMuNu (10 files, 1000 events)
| region | truth pT | n | released L1 | fixed L1 | gained | lost |
|---|---|---|---|---|---|---|
| barrel | 5-10 | 8 | 5/8 | 8/8 | 3 | 0 |
| barrel | 10-40 | 175 | 51/175 = 0.29 [0.26, 0.33] | 172/175 = 0.98 [0.97, 0.99] | 121 | 0 |
| barrel | 40-200 | 40 | 13/40 = 0.33 [0.25, 0.41] | 39/40 = 0.97 [0.92, 1.00] | 26 | 0 |
| overlap | 10-40 | 89 | 76/89 = 0.85 [0.81, 0.89] | 87/89 = 0.98 [0.95, 0.99] | 11 | 0 |
| overlap | 40-200 | 21 | 18/21 = 0.86 [0.74, 0.93] | 19/21 = 0.90 [0.79, 0.97] | 1 | 0 |

ZpToMM6TeV (3 files, 150 events)
| region | truth pT | n | released L1 | fixed L1 | gained | lost | wrong q rel | wrong q fix |
|---|---|---|---|---|---|---|---|---|
| barrel | 40-200 | 22 | 7/22 = 0.32 [0.21, 0.45] | 22/22 = 1.00 [0.92, 1.00] | 15 | 0 | 0/7 | 0/22 |
| barrel | > 200 | 115 | 36/115 = 0.31 [0.27, 0.36] | 110/115 = 0.96 [0.93, 0.98] | 74 | 0 | 1/36 | 4/110 |
| overlap | > 200 | 45 | 36/45 = 0.80 [0.72, 0.86] | 44/45 = 0.98 [0.93, 1.00] | 8 | 0 | 2/36 | 1/44 |

SingleMuPt1000 (1 file, 100 events, 2 muons per event)
| region | truth pT | n | released L1 | fixed L1 | gained | lost |
|---|---|---|---|---|---|---|
| barrel | > 200 | 52 | 18/52 = 0.35 [0.28, 0.42] | 52/52 = 1.00 [0.97, 1.00] | 34 | 0 |
| overlap | > 200 | 28 | 21/28 = 0.75 [0.64, 0.84] | 27/28 = 0.96 [0.89, 0.99] | 6 | 0 |
| endcap | > 200 | 88 | 82/88 = 0.93 [0.89, 0.96] | 82/88 = 0.93 [0.89, 0.96] | 0 | 0 |
Rows with n = 0 and small rows not shown here are in out/summary.md.

Signal view (no prompt cut). The barrel < 3 GeV row grows a lot (BsToMuMu 859, ZMM 352, WToMuNu 497 muons, nearly all from decays
in flight, none found). Rows at 3 GeV and above differ from prompt by at most 2 muons in n and 1 in found. out/tables/eff_signal.csv.

## 2. Fakes per event, released and fixed L1 [M, NOT CHECKED] (out/tables/fakes_per_event.csv)
| sample | events | released per event [68%] | fixed per event [68%] | fixed - released [68%] | barrel diff | overlap diff | endcap diff |
|---|---|---|---|---|---|---|---|
| BsToMuMu | 1171 | 3.480 [3.420, 3.541] | 2.979 [2.926, 3.034] | -0.501 [-0.530, -0.472] | -0.141 | -0.051 | -0.300 |
| Upsilon1S | 152 | 3.757 [3.586, 3.921] | 2.849 [2.717, 2.993] | -0.908 [-1.007, -0.796] | -0.309 | -0.072 | -0.507 |
| EtaBToJpsiJpsi | 206 | 4.306 [4.141, 4.471] | 3.262 [3.131, 3.393] | -1.044 [-1.150, -0.937] | -0.393 | -0.131 | -0.515 |
| ZMM | 685 | 3.620 [3.536, 3.705] | 2.943 [2.869, 3.016] | -0.677 [-0.721, -0.636] | -0.239 | -0.047 | -0.380 |
| WToMuNu | 1000 | 3.159 [3.096, 3.219] | 2.905 [2.847, 2.962] | -0.254 [-0.282, -0.228] | -0.063 | -0.008 [-0.021, +0.005] | -0.181 |
| ZpToMM6TeV | 150 | 4.080 [3.900, 4.260] | 3.073 [2.920, 3.233] | -1.007 [-1.093, -0.913] | -0.280 | -0.100 | -0.620 |
| SingleMuPt1000 | 100 | 3.230 [3.030, 3.430] | 2.670 [2.490, 2.860] | -0.560 [-0.670, -0.450] | -0.270 | -0.070 | -0.210 |
Region intervals for every row in out/summary.md. All barrel, overlap and endcap differences exclude zero at 68% except WToMuNu overlap.
Earlier finding (stub test v2): MinBias fakes did not change in total (+0.025 [0.000, 0.055]). The drop in signal samples is
therefore likely tied to the signal muons (released barrel stubs attached to wrong tracks near real muons), candidate [I], not tested.

## 3. Barrel 3-5 GeV, found and not found by DT stations reached [M, NOT CHECKED] (out/tables/barrel_3to5_stations_prompt.csv)
Prompt muons, truth |eta| < 0.83. "Own DT seg st" = number of DT stations with an own reco segment, as counts for 0/1/2/3/4 stations.
"Fixed nst" = number of stations of the fixed L1 tracker muon that found it, counts for 1/2/3/4.

BsToMuMu
| truth pT | sim DT stations | n | released found | fixed found | L1 track | own DT seg st 0/1/2/3/4 (all) | same, not found by fixed | fixed nst 1/2/3/4 | released nst 1/2/3/4 |
|---|---|---|---|---|---|---|---|---|---|
| 3-4 | 0 | 77 | 0 | 0 | 75 | 77/0/0/0/0 | 77/0/0/0/0 | 0/0/0/0 | 0/0/0/0 |
| 3-4 | 1 | 35 | 2 | 12 | 34 | 17/18/0/0/0 | 12/11/0/0/0 | 12/0/0/0 | 2/0/0/0 |
| 3-4 | 2 | 72 | 9 | 39 | 71 | 18/18/36/0/0 | 14/8/11/0/0 | 7/31/1/0 | 7/2/0/0 |
| 3-4 | 3 | 12 | 4 | 10 | 12 | 2/1/3/6/0 | 1/0/0/1/0 | 1/1/8/0 | 3/1/0/0 |
| 4-5 | 1 | 7 | 0 | 2 | 7 | 4/3/0/0/0 | 4/1/0/0/0 | 2/0/0/0 | 0/0/0/0 |
| 4-5 | 2 | 44 | 7 | 34 | 44 | 6/15/23/0/0 | 5/3/2/0/0 | 5/28/1/0 | 5/2/0/0 |
| 4-5 | 3 | 70 | 23 | 63 | 68 | 2/8/21/39/0 | 2/1/2/2/0 | 4/16/42/1 | 20/3/0/0 |
| 4-5 | 4 | 20 | 11 | 20 | 20 | 0/0/0/6/14 | 0/0/0/0/0 | 0/1/1/18 | 8/3/0/0 |

All signal samples summed (BsToMuMu, Upsilon1S, EtaBToJpsiJpsi, ZMM, WToMuNu; per sample in out/summary.md)
| truth pT | sim DT stations | n | released found | fixed found | L1 track | own DT seg st 0/1/2/3/4 | same, not found by fixed | fixed nst 1/2/3/4 |
|---|---|---|---|---|---|---|---|---|
| 3-4 | 0 | 100 | 0 | 0 | 98 | 100/0/0/0/0 | 100/0/0/0/0 | 0/0/0/0 |
| 3-4 | 1 | 50 | 2 | 16 | 49 | 28/22/0/0/0 | 22/12/0/0/0 | 16/0/0/0 |
| 3-4 | 2 | 99 | 10 | 57 | 98 | 27/25/47/0/0 | 17/11/14/0/0 | 17/38/2/0 |
| 3-4 | 3 | 22 | 8 | 19 | 22 | 4/1/9/8/0 | 2/0/0/1/0 | 1/3/15/0 |
| 4-5 | 1 | 8 | 0 | 3 | 8 | 4/4/0/0/0 | 4/1/0/0/0 | 3/0/0/0 |
| 4-5 | 2 | 48 | 8 | 38 | 48 | 6/15/27/0/0 | 5/3/2/0/0 | 5/32/1/0 |
| 4-5 | 3 | 94 | 31 | 84 | 92 | 2/11/28/53/0 | 2/1/5/2/0 | 6/18/57/3 |
| 4-5 | 4 | 26 | 15 | 26 | 26 | 0/1/0/8/17 | 0/0/0/0/0 | 0/1/1/24 |

What it says [M for the counts, I for the reading]
- "Not found" coincides mostly with fewer than 2 DT stations at 3-4 GeV. BsToMuMu, 100 of the 135 not found reach 0 or 1 station.
  35 reach 2 or more, and 23 of these 35 have own reco DT segments in at most 1 station (the muon enters MB2 but leaves no segment there, candidate [I]).
- A muon that reaches 1 DT station is found by the fixed L1 in 12 of 35 (BsToMuMu 3-4 GeV), always with a 1-station tracker muon.
- The fixed L1 finds the muon with as many stations as it reaches (diagonal in "fixed nst"). The released L1 finds mostly 1-station tracker muons even for muons with 3-4 stations, consistent with the eta test passing by chance (as in the earlier studies).
- Not found at 3-5 GeV. 198 of 204 have an L1 track, and none has a fixed L1 tracker muon on that L1 track anywhere in the event. The loss is in the GMT stub matching or the station requirement, not in the cone [I].
- The fixed L1 efficiency at 3-4 GeV is bounded by the 39% of BsToMuMu barrel muons (77/196) that reach no DT station.

## 4. Plots (out/plots/prompt/ and out/plots/signal/), per sample
<sample>_eff_vs_abseta_ptgt5.png (truth pT > 5 GeV), <sample>_eff_vs_abseta_pt3to5.png (3 < pT <= 5), <sample>_eff_vs_pt_barrel.png
(bins < 3 underflow, 3-4, 4-5, 5-10, 10-40, 40-200, > 200 overflow). Released L1 blue circles, fixed L1 orange squares, 68% CP bars.
Under/overflow bins drawn with k/n in each series' colour, k/n also for every bin with n < 10. Title has sample, view, selection,
cone, file and event count and NOT CHECKED. |eta| has no underflow (|eta| >= 0), the overflow is |eta| >= 2.4.

## Files
- code/build.py (per truth muon and per L1 tracker muon tables), code/analyze.py (tables, plots, summary), code/validate.py
  (against stub test v2), code/run.sh (runner).
- out/truth.csv.gz one row per truth muon (released and fixed found, dR, charge, stations, segments). The source of every number.
  out/l1.csv.gz one row per L1 tracker muon (coll rel or fix, fake flag). out/events.csv.gz one row per event.
- out/files_used.txt, out/validation.txt, out/summary.md (all tables), out/tables/*.csv, out/plots/{prompt,signal}/*.png.
- Logs out/run_build.log, out/run_analyze.log. out/earlier/ holds a first analyze output of this session (before the
  "not found" segment column was added), seen by nobody.

## Rerun on all finished files later
  cd ~/csa28/exchange/muhlt/studies/io-seed/2026-12-14-l1-fix-signal-samples
  setsid nohup nice -n 19 bash code/run.sh all > out/run.log 2>&1 < /dev/null &
It lists the finished files again, moves the current outputs to out/earlier/<time>/, rebuilds, validates and analyzes.
About 1 min and under 1 GB for the current 48 files, one python process.

## Choices made here (for A. Yagil to confirm)
1. Truth muon. The analyzer set (pT > 0.5, signal interaction, no vertex cut) and the prompt subset (production radius < 1 cm).
   Tables in this README use prompt, which drops decay-in-flight muons (nearly all at pT < 3). Both are saved.
2. Fake = no signal truth muon (analyzer set, any pT and eta) within 0.025. Region by L1 |eta|.
3. |eta| plots in two pT ranges (3-5 and > 5 GeV). The task did not name one.
4. Own DT segments on the own general track's chambers only (as studies/io-seed/2026-12-14-barrel-seeding).
5. The "all samples (sum)" rows of the station table add samples. They are labelled, and per sample rows are kept.

## Not done
- No independent recomputation. The key numbers can be recomputed from out/truth.csv.gz and out/l1.csv.gz alone.
- L1 stubs (GMT barrel stubs) per truth muon are not in the ntuple, so "a stub exists but is not matched" cannot be shown.
  For the 3-4 GeV muons with 2 or more sim stations and no fixed tracker muon, the cause (stub missing, eta/phi window, station
  requirement in the GMT) is not studied.
- MinBias fakes not redone here (stub test v2 has them for 200 events).
- No git commit or push. STATE.md not updated.
