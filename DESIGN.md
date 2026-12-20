# Muon HLT design and its numbers, rule B of 17 Dec 2026, updated 20 Dec 10:25 PT (option C rerun)
CMSSW_20_1_0_pre5, D128, barrel L1 bug fixed, CPU. Odd events, the cuts come from even events. CHECKED means recomputed blind from saved data. Slides decks/muhlt-design-2026-12-19-v5-draft, every number checked. Blind recomputes reviews/check-final-2026-12-17, reviews/check-grey-2026-12-19 and reviews/check-grey2-2026-12-19.

## Design
1. L1 tracker muon above 2 GeV. HLT track above 3 GeV within 0.025. Segments in 1 station in barrel and overlap, 2 in the endcap. Track pT.
2. L1 standalone muon. Standalone fit with the beam spot on the segments left by 1. Then the HLT track, search windows twice the 98% ones. Track pT. A standalone without a track is not used (rule B, A. Yagil 17 Dec 17:03 PT, "B").
3. No L1. HLT track above 3 GeV with segments in 2 stations everywhere. For the second muon of pairs and the other users. A trigger needs L1 on one muon.
4. Displaced. Segments left by HLT tracks. Standalone pointing to the beam line with 2 stations, then any direction with 3 stations. L1 standalone within 0.6. One Kalman pass without the beam spot. Tracker track searched inwards, added when found. A displaced muon within 0.3 of a muon with a track is dropped. Kalman pT > 3. DECISION, A. Yagil 19 Dec, read 14:23 PT, "c". When a tracker track is found, its pT is the muon pT. At |eta| >= 1.5 a tracker track is required. 20 Dec about 10:25 PT, "yes to the >10GeV": required only when the Kalman pT is above 10. Hot spots measured only for muons above 10 GeV (studies/io-match/2026-12-19-hotspots/out/ptagree.log, NOT CHECKED). The displaced and combined numbers below are rerun with it on 20 Dec (studies/io-match/2026-12-20-option-c), NOT CHECKED.
All. Segments within 12.5 ns. Track chi2/ndof < 2.04 except above 200 GeV. Duplicates removed, 0.2 for a standalone without a track.
Later, in this order. GEM, timing, ID and isolation of displaced muons. (Prompt isolation decided 19 Dec, < 0.25.)
Calorimeter isolation, his words 19 Dec 12:53 PT "for calorimetry iso, we sum towers in the same cone" and 12:54 PT "yes to iso proposals". Towers in dR 0.3, ECAL plus HCAL in the barrel, TOCLUS in the endcap, the muon's own deposit left out with a small inner veto cone. Threshold and pileup correction get values when measured. NOT MEASURED.

## Prompt, PU200, pT > 3, rule B (studies/io-match/2026-12-17-combined/out/ruleb.csv, release from nol1.csv and bypt.csv)
Rerun with option C above 10 GeV on 20 Dec (studies/io-match/2026-12-20-option-c/out/ruleb_c10.csv, NOT CHECKED). Every count equals the table below. With the track required at every pT one BsToMuMu muon at 3-4 GeV was lost (ruleb_c.csv). The pair rows were not rerun.
| | N | Release HLT | New, L1 muons only | New, all | New all, release L1 condition |
|---|---|---|---|---|---|
| BsToMuMu 3-4 GeV | 1106 | 48.0% | 55.8% | 62.7% | 54.3% |
| BsToMuMu 4-5 | 762 | 85.8% | 88.5% | 92.0% | 90.3% |
| BsToMuMu 5-10 | 1415 | 93.9% | 95.8% | 97.2% | 96.9% |
| BsToMuMu > 10 | 437 | 94.5% | 98.9% | 99.5% | 98.6% |
| BsToMuMu all | 3720 | 78.7% | 82.8% | 86.2% | 83.1% |
| Z all | 649 | 95.5% | 98.9% | 99.5% | 99.1% |
| BsToMuMu pairs | 1365 | 66.1% | 68.9% | 74.4% | 74.0% |
| Z pairs | 254 | 93.3% | 96.5% | 98.0% | 98.0% |
| fakes per MinBias event | 2750 | 9.4% | 5.8% | 7.1% (194) | 4.7% |
| MinBias events with a pair | 2750 | 0.25% | 0.18% | 0.25% | 0.22% |
CHECKED blind 16:35 PT: the release column, the prompt design before joining (all five columns, all bins), and the totals under rule B (3206 of 3720, 646 of 649, 194 fakes). CHECKED blind 19 Dec 12:24 PT (reviews/check-grey-2026-12-19): the bins and the release condition column under rule B, and the pairs. One muon differs in New L1 only from an ambiguous definition, see comparison.md there.

## Displaced, gun without pileup, pT > 3, start within 50 cm, option C above 10 GeV (rerun 20 Dec, studies/io-match/2026-12-20-option-c/out/gun_c10.log). NOT CHECKED
| dxy | N | Release HLT | New, L1 standalone | New, no L1 | Offline, no L1 |
|---|---|---|---|---|---|
| 0-5 cm | 464 | 0.9% | 73.9% | 91.8% | 99.1% |
| 5-20 | 1344 | 0.0% | 68.4% | 89.9% | 97.7% |
| 20-50 | 2518 | 0.0% | 60.9% | 86.5% | 97.7% |
| all | 4326 | 0.1% | 64.6% | 88.1% | 97.8% |
Option C as decided (19 Dec "c", 20 Dec about 10:25 PT "yes to the >10GeV"): Kalman pT > 3, pT of the tracker track when found, a tracker track required at |eta| >= 1.5 when the Kalman pT is above 10. No cut on the track pT ("careful w track pT it can differ a little.."; a cut at 3 would change 1 to 4 muons). The loss against before is at |eta| >= 1.5 (with L1 769 to 695 found, without L1 1567 to 1417). Release and offline columns unchanged.
Track required at every pT (first rerun, gun_c.log): L1 standalone 72.6, 67.6, 60.3, 63.9%. No L1 89.2, 88.0, 84.2, 85.9%.
Before option C (CHECKED, 17 and 19 Dec): L1 standalone 76.1, 70.5, 62.4, 66.4%. No L1 96.3, 93.5, 90.2, 91.9%. The same code with C off gives the L1 column exactly and no L1 95.0, 93.5, 90.2, 91.7% (about 9 muons less at 0-5 cm, the old number came from an earlier script).
pT spread above 10 GeV, muons found by ours with L1 and by offline (2123), ours 20%, offline 20% (before C, 2177 muons, track when found 21%, offline 20%, CHECKED).
MinBias PU200, 5500 events, with L1. 28, 16, 1, 1 events above 3, 5, 10, 20 GeV, as before C. The hot spots above 10 GeV, 39 to 13 candidates (19 Dec, NOT CHECKED).
Most that L1 standalone allows, 68% (before C). Slides v5 (decks/muhlt-design-2026-12-19-v5-draft) carry the numbers from before C.

## Prompt and displaced together, rule B (studies/io-match/2026-12-17-combined, README.md)
- Without a rule, row 2 kept L1 standalone muons without a track, and took 63% of the displaced muons with half their pT above 10 GeV.
- DECISION, A. Yagil 17 Dec 17:03 PT, "B". A muon with a track wins. A displaced muon within 0.3 of one is dropped. L1 standalone muons without a track are not used. He asked first "which is simpler to implement and/or calibrate?", answer B, two pT sources (track, displaced fit) and one overlap step.
- Against keeping the standalones (rule A), CHECKED blind: gun 2899 against 2970 of 4326 (71 lost, 63 below 10 GeV), BsToMuMu and Z equal (one muon lost at 4.2 GeV, one gained at 3.8 GeV), MinBias fakes 194 against 196.
- 13 of the 14 prompt muons that only a standalone without a track found are found by the displaced path instead, with the pT without the beam spot.

## ID, isolation, impact parameter with ttbar (18 Dec 00:00 PT). CHECKED by blind recompute
The two studies are studies/id/2026-12-18-bdt-ttbar and studies/iso/2026-12-18-track-iso-ttbar. Every number below is checked: a blind recompute from the per-muon tables agrees count for count (reviews/check-id-iso-2026-12-18).

The sample is ttbar PU200, 3000 events.

| Odd half | N | ID at 98% of W/Z | chi2/ndof < 2.04 | Isolation < 0.2 | \|dxy\|/error' < 3 |
|---|---|---|---|---|---|
| W/Z sample muons | 965 | 98.0% | 99.9% | 99.1% | 99.2% |
| ttbar W muons | 154 | 99.4% | 100% | 96.1% | 100% |
| Upsilon muons | 285 | 90.9% | 98.6% | not run | 98.2% |
| ttbar b→μX | 227 | 92.5% | 98.2% | 41.0% | 27.3% |
| ttbar c→μX | 224 (isolation 230) | 90.6% | 98.7% | 29.1% | 25.0% |
| ttbar fakes | 384 (isolation 383) | 37.0% | 93.0% | 40.5% | 74.2% |
| MinBias fakes | 274 (isolation 285) | 37.2% | 90.1% | 59.6% | 87.2% |
| ttbar pileup muons | 186 (isolation 187) | 80.1% | 98.4% | 65.2% | 52.2% |

The table shows three things:
- **The ID removes fakes only.** b and c muons are real muons, and their quality is the same as prompt muons at the same pT (AUC 0.41 to 0.68).
- **b and c are removed by isolation and the impact parameter.** Together they keep 9.7% of b and 5.4% of c muons, CHECKED 19 Dec (line below the isolation result).
- **The beam width is in the dxy error.** The width is 10.9 × 5.4 µm, the same in every sample. The median |dxy|/error' of W/Z muons is 0.67 with it and 1.21 without it.

**The isolation cut you chose cannot be set from this sample.**
- The 99% point of ttbar W muons rests on 147 muons. It lands on one muon at 0.70, and resampling moves it anywhere from 0.15 to 1.19.
- The same point from the W/Z samples (909 muons) is 0.23, with a range of 0.19 to 0.32.
- At 0.23, ttbar W muons keep 96.8 ± 1.4% and W-sample muons keep 98.8 ± 0.6%. That is no material difference.

DECIDED, A. Yagil 19 Dec, read 12:02 PT, ".25 for W/Z muons" and "agree w recomendations in 2.":
- Isolation cut relative track isolation < 0.25, set from the W/Z sample muons (even W/Z keep 900/909 = 99.0%).
- One pileup rule in both studies: a candidate without a signal-event muon is a pileup muon when its own track's hit-matched particle is a muon (|trk_any_pdg| 13), else a fake. J/psi (charmonium) left out of c to mu X.
Isolation < 0.25 under these rules, odd, CHECKED blind 19 Dec 12:24 PT, reviews/check-grey-2026-12-19 (studies/iso/2026-12-19-iso-cut-0.25): W/Z 965, 99.4%. ttbar W 154, 96.8%. ttbar b 227, 44.1%. ttbar c 224, 29.9%. ttbar fakes 384, 38.8%. MinBias fakes 274, 58.4%. ttbar pileup muons 186, 71.5%. MinBias pileup muons 289, 70.6%. The N now equal the ID column, and the isolation column of the table above is replaced by these numbers.
Isolation < 0.25 and |dxy|/error' < 3 together, odd, CHECKED blind 19 Dec, reviews/check-grey2-2026-12-19 (studies/iso/2026-12-19-iso-ip). Keep W/Z 98.5%, ttbar W 96.8%, b 9.7%, c 5.4%, ttbar fakes 25.8%, MinBias fakes 49.3%, pileup muons 32.8% (ttbar) and 36.7% (MinBias), BsToMuMu b 23.5%. No ID or chi2 cut in these.

## ID, isolation, impact parameter (17 Dec evening). NOT CHECKED, first passes, replaced by the section above
Three separate outputs, the path decides (A. Yagil, 17 Dec, ID "isolation not among its inputs", then "good on ID. IP is a separate matter.").
- ID. BDT from muon quality only (studies/id/2026-12-17-bdt-quality). Inputs chosen: segment hits, matching chi2 (pulls of track to segments), largest pull, track chi2/ndof, muon stations, pixel hits. At 98% of W/Z muons it keeps 33% of fakes (chi2/ndof < 2.04 keeps 90%), 86% of b muons and 78% of pileup muons (those are real muons). Upsilon muons 91%, 83% at 3-5 GeV. His words "low pT is always hard. take it as it is." and "ok for upsillons" (Upsilon muons from radiation count as prompt).
- Impact parameter. |dxy|/error kept out of the ID. The error lacks the beam width (10.9 x 5.4 um). With it added, a cut at 3 keeps 99.2% of W/Z and 25.5% of b (studies/id/2026-12-17-bdt-quality/beamspot.md).
- Isolation (studies/iso/2026-12-17-track-iso). Sum of track pT > 0.8 GeV in dR < 0.3 within |dz0| of the muon, over muon pT. |dz0| < 0.05 cm is best. Relative isolation 0.5 is too loose (his words "DR<0.5 is too loose", read as this cut). The 99% W/Z cut is 0.23 and keeps 69% of pileup muons and 60% of fakes. BsToMuMu muons are isolated by nature, so b rejection needs ttbar.
- ttbar (b to mu X and W muons), his go 18:05 PT: 30 files of RelValTTbar_14TeV PU200 copying, probe ntuples follow (code/jobs/probe_v15_ttbar_v1.sh).
