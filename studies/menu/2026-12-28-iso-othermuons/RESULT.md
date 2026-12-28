# Leave the other muons out of the track isolation, option in MuhltTrackIso, 28 Dec 2026

NOT CHECKED by a second reader. His words, relayed by the hltmenu session at 12:00 PT: "yes, reopen muons for the isolation fix only." The frozen menu is untouched. Which paths get the fix is his choice.

## What was built
- Option `skipOtherMuons` in MuhltTrackIso, default off. On, the tracks of all other muon candidates of the event are left out of the sum, as in the release (L3MuonCombinedRelativeIsolationProducer). Patch: code/MuhltTrackIso-skipOtherMuons.patch.
- `process.muhltIso040.skipOtherMuons = cms.bool(True)` changes Mu17_Mu8 alone.
- `process.muhltIso025.skipOtherMuons = cms.bool(True)` changes IsoMu24 and the muon leg of IsoMu20+tau together.
- Build: CMSSW_20_1_0_pre7 in /ceph/users/yagil/muhlt/muon-iso-2026-12-28. The isolation and the filters after it were rerun with the real modules on stored files (pre7 production pre7-full-v1, Z to mumu from pre5).

## Checks
- Option off: 19,689 isolation values (Mu17_Mu8) and 50,641 (IsoMu24, IsoMu20+tau) in seven samples. None differs from the stored menu, and no decision or path decision differs.
- Option on: no event is lost in any sample. etaB gives 331 and 225, the counts of the hltmenu note iso-v1.md.

## Accepted events, same events in both menus (release / ours today / ours with the option)
| sample | events | Mu17_Mu8 | IsoMu24 | IsoMu20+tau, option is an upper limit |
|---|---|---|---|---|
| etaB to J/psi J/psi | 3167 | 179 / 54 / 331 | 122 / 22 / 225 | 3 / 0 / 14 |
| tt-bar | 100000 | 1938 / 2199 / 2278 | 14043 / 14766 / 14815 | 4737 / 2958 / 2978 |
| Z to mumu (pre5) | 400 | 91 / 204 / 204 | 247 / 293 / 293 | not counted |

## HLT efficiency in percent, 68 % interval
Generator muons from Z, W, tau or J/psi, |eta| < 2.4, above 17 and 8 GeV (Mu17_Mu8) or one above 24 GeV (IsoMu24). The L1 seed of the path fired in both menus.
| sample | path | N | release | ours today | with the option |
|---|---|---|---|---|---|
| etaB | Mu17_Mu8 | 239 | 74.1 [71.1, 76.8] | 11.3 [9.4, 13.5] | 81.2 [78.5, 83.6] |
| etaB | IsoMu24 | 222 | 54.5 [51.1, 57.8] | 8.6 [6.9, 10.6] | 71.6 [68.5, 74.5] |
| tt-bar | Mu17_Mu8 | 1132 | 89.8 [88.8, 90.6] | 90.9 [90.0, 91.7] | 92.1 [91.3, 92.9] |
| tt-bar | IsoMu24 | 15551 | 88.2 [87.9, 88.4] | 92.4 [92.2, 92.6] | 92.5 [92.3, 92.8] |
| Z to mumu | Mu17_Mu8 | 93 | 97.8 [95.8, 98.9] | 100.0 [98.9, 100.0] | 100.0 [98.9, 100.0] |
| Z to mumu | IsoMu24 | 272 | 90.8 [88.9, 92.4] | 97.1 [95.8, 97.9] | 97.1 [95.8, 97.9] |

## Rate in Hz, QCD and MinBias, PU200, 7.85e34, 30.98 MHz
| path | release | ours today | with the option | gained |
|---|---|---|---|---|
| Mu17_Mu8 | 66 ± 24 | 102 ± 33 | 111 ± 34 | 8.8 ± 7.1 |
| IsoMu24 | 756 ± 99 | 915 ± 122 | 952 ± 124 | 36 ± 22 |
| IsoMu20+tau | 60 ± 27 | 66 ± 52 | 67 ± 52 | 0.9 ± 0.5, no DeepTau cut on the gained events |

- 7 of the 8.8 Hz gained in Mu17_Mu8 are one event with pT-hat 50 to 80. 34 of the 36 Hz gained in IsoMu24 are three events with pT-hat 30 to 80.
- The error covers only events that were seen. No gained event was seen in Mu17_Mu8 below 50 GeV pT-hat, where one event would add 19 to 51 Hz.
- Above 120 GeV pT-hat, where the statistics are good, Mu17_Mu8 goes from 35 to 60 accepted events (25 gained) and IsoMu24 from 289 to 314 (25 gained). Release 35 and 94.

## What the gained tt-bar events are
- Mu17_Mu8 gains 79. 14 have the signature, 31 have one such muon above 8 GeV and 34 have none. Most of the gain is therefore not the signature.
- IsoMu24 gains 49. 20 have the signature.

## Decision and full-menu run, 28 Dec afternoon
His decision, relayed by the hltmenu session at 14:03 PT: "yes for muons iso fix". The option goes into the next version for Mu17_Mu8 only. IsoMu24 and IsoMu20+tau stay as they are.
Full menu on pre7 (final settings), option off and on for muhltIso040, same events. One line differs in the whole configuration.
| sample (pre5 RelVal) | events | Mu17_Mu8 off / on | lost | decisions that differ in the 74 other paths |
|---|---|---|---|---|
| etaB | 206, all there are on local disk | 4 / 26 | 0 | 0 of 15,244 |
| tt-bar | 500 | 13 / 13 | 0 | 0 of 37,000 |
- The 22 gained events are gained in the stored files too. No Mu17_Mu8 decision differs in the 45 events that both have.
- In tt-bar 28 of the 29 HLT_ paths accept at least one event, so the test covers them. A gain in Mu17_Mu8 was not expected there, it is 79 in 100,000.
- 26 minutes for the four runs, 4 threads. code/full, out/full-menu-compare.txt.

## Not checked, not done
- No second reader.
- The tables above come from the isolation and the filters after it, rerun on stored files. The full-menu run is in the section before this one.
- IsoMu20+tau with the option is an upper limit. The DeepTau cut could not be applied to the gained events. No tau signal sample was used.
- No W, Z or top rate. No QCD above 600. QCD 80 to 120 is thin (10,000 events).
- Z to mumu is 400 events of pre5. The release L1 seed for Mu17_Mu8 fires less often there, so only 93 events have both seeds.

## Files
code/ (module, patch, cfg, scripts), out/result.txt and out/extra.txt (every number above), out/accepted.csv.gz (accepted events), data/ (per event tables). Large files: /ceph/users/yagil/muhlt/muon-iso-2026-12-28.
