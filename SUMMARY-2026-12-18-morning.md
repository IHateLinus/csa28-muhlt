# muhlt, where things stand, 18 Dec 2026 00:10 PT

## The design is settled
The design is in DESIGN.md, and the slides are decks/muhlt-design-2026-12-17-v2-draft (4 slides).

- **Prompt muons** are built three ways:
  - an L1 tracker muon with an HLT track and segments;
  - an L1 standalone muon, fitted with the beam spot, then given an HLT track;
  - an HLT track with segments in 2 stations, without L1.
  - Track chi2/ndof < 2.04, except above 200 GeV. Duplicates are removed.
- **Displaced muons** are built from:
  - the segments left over by HLT tracks;
  - standalone fits, with L1 standalone muons within 0.6;
  - a Kalman fit without the beam spot.
  - A tracker track is added when one is found.
- **Rule B, your choice at 17:03 PT:**
  - a muon with an HLT track wins;
  - a displaced muon within 0.3 of one is dropped;
  - L1 standalone muons without a track are not used.

| PU200, pT > 3 | N | Release HLT | New design |
|---|---|---|---|
| BsToMuMu muons found | 3720 | 78.7% | 86.2% |
| Z muons found | 649 | 95.5% | 99.5% |
| fakes per MinBias event | 2750 | 9.4% | 7.1% |
| displaced gun muons found, with L1 standalone | 4326 | 0.1% | 66.3% |

All totals are checked by a blind recompute (reviews/check-final-2026-12-17). Not checked:
- the pT bins under rule B;
- the column with the release L1 condition;
- the pairs.

## ID, isolation and impact parameter with ttbar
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
- **b and c are removed by isolation and the impact parameter.** How much the two remove together is not measured yet.
- **The beam width is in the dxy error.** The width is 10.9 × 5.4 µm, the same in every sample. The median |dxy|/error' of W/Z muons is 0.67 with it and 1.21 without it.

**The isolation cut you chose cannot be set from this sample.**
- The 99% point of ttbar W muons rests on 147 muons. It lands on one muon at 0.70, and resampling moves it anywhere from 0.15 to 1.19.
- The same point from the W/Z samples (909 muons) is 0.23, with a range of 0.19 to 0.32.
- At 0.23, ttbar W muons keep 96.8 ± 1.4% and W-sample muons keep 98.8 ± 0.6%. That is no material difference.

## Open, your word
1. **The isolation cut.** The options:
   - (a) 0.23 from the W/Z samples. I recommend this one.
   - (b) more ttbar, about 3 times as many events, before setting the cut on ttbar W.
   - (c) a fixed loose value, for example 0.3.
2. **One pileup muon rule for both studies.** For 59 muons the two studies disagree. This is why the N values in brackets above differ.
   - I propose the hit-matched rule: the track's own hits come from a muon of a pileup event.
   - I also propose to leave J/psi out of c→μX in both studies.
3. **The fresh reader's points on the v2 slides** (decks/muhlt-design-2026-12-17-v2-draft/reader-report.md). I propose these fixes:
   - Slide 2: compare the new design and the release at the same L1 condition in the title, and mark "not checked" at each unchecked number. Drop the pair line, because 0.25% against 0.25% supports nothing.
   - Slides 1 and 3: one drawing of the displaced path. Define "segments left over".
   - Slide 3: add a legend.
   - Slide 4: change the title from "close to offline" to "close to offline overall". Show barrel 29 against 23, overlap 30 against 25 and endcap 11 against 16.
   - Add one slide for ID, isolation and impact parameter, from the table above.
4. **Later, as decided:** the GEM test, timing, and displaced ID and isolation.

Not done: isolation and impact parameter together per class, isolation for Upsilon, and rates in Hz.
