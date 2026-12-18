18:56 PT, 17 Dec 2026. Model Opus 5.5 (claude-opus-5-5). how-ayagil-works SKILL.md is 19932 bytes, dated Jan 1 1980 (the synced-plugin timestamp). I loaded how-ayagil-works and physics-deck-craft. I read only the four PNGs and wrote nothing to disk.

## Slide 1, design
**What I learnt.** There are four reconstruction paths. Three are prompt paths. One starts from an L1 tracker muon, one from an L1 standalone, and one has no L1 seed. Each of them ends with the track pT. The fourth path is for displaced muons. It does a standalone fit without the beam spot and adds a tracker track when one is found. A muon with an HLT track wins any overlap.

**Text against figure.** This slide has no data. The title "One muon design serves..." is a design statement, and slides 2 to 4 have to carry it.

**Unclear.**
- Row 1, "within ΔR 0.025". It does not say what is matched to what.
- Row 2 and row 4, "segments left over". It does not say left over after which step.
- Row 3, "other users". This is undefined.
- Row 4 order. The first box is "L1 standalone within ΔR 0.6 of the standalone fit", but that fit is the next box. Slide 3 puts the L1 match after both standalone fits.
- "χ²/ndof below 2.04, except above 200 GeV". The odd value is not explained.
- "A muon found twice is counted once". The method is not given.
- "Without a track, the second row would give displaced muons half their pT" is cryptic.
- "Barrel L1 bug fixed". No reader can decode this.
- Deferred items differ between slides. Here it is "Isolation, GEM and timing". Slide 3 says "Muon ID and isolation".

## Slide 2, prompt muons
**What I learnt.** In BsToMuMu at PU200, the new chain finds more muons than the release HLT in every pT bin. Over all bins it finds 78.7% (release), 82.8% (new, L1 only) and 86.2% (new, all). It also has fewer fakes per MinBias event: 9.4%, 5.8% and 7.1%. The biggest gain is at 3-4 GeV, from 48% to 63%.

**Text against figure.** All plotted points match the table by eye. The bins add up to the "all" values. I recomputed the weighted totals: 78.7, 82.8 and 86.1 to 86.2. Problems:
- **The title compares unequal L1 thresholds.** The release requires an L1 tracker muon above 3.5 GeV. Ours requires 2 GeV (slide 1). The plot therefore changes the L1 threshold and the HLT algorithm at once. The 3-4 GeV gain is where the threshold matters most.
- The like-with-like numbers are only in the small text: 83.1% muons, 74.0% pairs, 4.7% fakes. They appear in neither the table nor the plot, and the text says they are not checked blind.
- "With it, ours finds ..." does not say whether this is the L1-only or the all variant.
- That 4.7% fakes equals the New-all 3-4 GeV fake rate, which confuses.
- **Pair fakes are not "fewer".** The "events with a pair" rate is 0.25% for New all, the same as the release. That is about 7 of 2750 events against 5 for L1 only, with no uncertainty. These counts settle nothing.
- **Unchecked numbers are shown without a flag.** The text says "the bins, the 83.1% and the pairs are not" checked blind, but the table carries no "not checked" mark. It is also not said whether the Release columns were checked.
- The >10 GeV fake rate is 0.0% of 2750. That is an upper limit, not a zero.

**Unclear.**
- No definition of "found", meaning the matching criterion. Slide 3 uses ΔR 1.0.
- No definition of a fake. It is not said whether real non-prompt muons in MinBias count as fakes.
- "fakes / events [%]" can be read as fakes per event or as the fraction of events with at least one fake.
- The Z sample (PU, pT, η) is not described, and it is not plotted.
- The plot does not say which slide 1 rows make up "New, L1 muons only" and "New, with muons without L1".
- The names are not one set. The legend has "L1 muons only" and "with muons without L1". The table has "L1 only" and "all".
- The found points have no visible error bars, and the slide does not say whether they are smaller than the markers.
- Fakes are binned in HLT pT, found in true pT. This is labelled on the axes but easy to miss.
- No rate in Hz is given.
- The layout is crowded. The last table row runs into the text lines below it.

## Slide 3, displaced muons
**What I learnt.** In a displaced muon gun without pileup, the release HLT finds almost no displaced muons (0.1%). Ours with an L1 standalone requirement finds 66.3%, falling from 76% at dxy 0-5 cm to 62% at 20-50 cm. Without the L1 requirement it finds 92%, and offline finds 98%.

**Text against figure.** The plot matches the table. The weighted totals check out: 66.3 and 91.9. The title matches 66.3%. Problems:
- "A tracker track is found for 41% of our muons" is not on the slide. The 45% above 10 GeV is on slide 4.
- "The most we can get with L1 standalone is 68%, 85% barrel, 55% endcap" is not shown anywhere. "Most we can get" is undefined. The barrel/endcap split is not in the table.
- The MinBias line has no uncertainties. It says 0.4% without L1 (about 22 of 5500) and 1 event of 5500 with L1. It gives no rate in Hz and no reason for the 20 GeV threshold. It also does not say whether it counts displaced-path muons only.
- Slide 2 used 2750 MinBias events and this slide uses 5500. The difference is unexplained.

**Unclear.**
- **The plot has no legend.** The open diamond, full diamond, square and circle are decoded only in the small print. The square as offline is never stated.
- "Found within ΔR 1.0" is very loose, and a skeptic will ask about it first.
- It is not said whether dxy is the true production vertex.
- "Offline no L1" does not say which offline reconstruction.
- The gun's generated dxy range is not given, so nothing is known beyond 50 cm.
- The diagram does not match slide 1 row 4. Slide 3 shows two standalones ("pointing to the beam line, 2 stations" and "any direction, 3 stations") and then a separate "Kalman fit, pT without the beam spot". Slide 1 shows one standalone without the beam spot. It is not said whether Standalone 1 is the row 2 prompt fit.
- The release HLT is not designed for displaced muons, so it is a weak reference. Offline is the meaningful one.
- The efficiency is measured without pileup and the rate with PU200. This mixes conditions. The slide states both, but the efficiency claim may not survive pileup.

## Slide 4, tracker track for displaced muons
**What I learnt.** For displaced gun muons above 10 GeV found by both ours and offline (2182), a tracker track is found for 45%. Using it when found cuts the spread of pT over true pT from 36% to 21%, the same as offline overall. Most of the gain is in the endcap, where 79% have a track.

**Text against figure.**
- "Close to offline" holds only for "all". The barrel is 29% against 23% for offline and the overlap is 30% against 25%. Both are worse. The endcap is 11% against 16%, which is better. The total match comes from the mix of regions. In the barrel the track barely helps: 32% to 29%. The title should name this, or it overclaims.
- The weighted track fraction checks out: 45.4%.
- "The 45% with a track have a spread of 6%" is not in the table or the plot.
- "In the barrel only 17% get one, 9% for offline" can be read two ways. It suggests offline gets a tracker track for 9% in the barrel, but no offline track fraction is shown. Offline's barrel spread of 23% with a 9% track rate raises the question of what offline is.
- The overflow above 2.5 is about 130 (standalone), 80 (ours with track) and 40 (offline). Ours is about twice offline. The spread definition (half of the 16-84% range) hides this tail, and the text does not mention it. The tail matters for rate.

**Unclear.**
- "Standalone pT" does not say which fit, Kalman or Standalone 2.
- The offline algorithm is undefined.
- The MinBias line and "release finds 4 of 4326" repeat slide 3.
- "Offline spread not" checked. Again unchecked numbers are shown with no flag at the numbers.
- The legend sits close to the peak but is readable.

## The deck
The story order holds: design, then prompt, then displaced efficiency, then displaced pT. The weak links are these:
- Slide 2's headline comparison changes the L1 threshold and the algorithm together. The like-with-like result is buried and unchecked.
- The slide 1 and slide 3 diagrams of the displaced path disagree.
- Rates are given as fractions of MinBias events with small counts. They are never converted to Hz.
- Every displaced result is without pileup.

What a skeptical colleague would ask first:
1. How much of the 3-4 GeV gain comes from the 2 GeV L1 threshold against 3.5 GeV, and what is the comparison at equal threshold?
2. What is the rate in Hz for each path, and what is a fake?
3. What is the CPU time per event against the release? The extra paths are not equal work.
4. Why ΔR 1.0 for displaced matching, and how do efficiency and pT behave with PU200?