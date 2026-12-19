19 Dec 2026, 12:10 PT. Model Opus 5.5 (claude-opus-5-5). how-ayagil-works SKILL.md is 19932 bytes, dated 1980-01-01 00:00 (the synced copy has no real date). physics-deck-craft was also loaded.

Reader report on muhlt-design-2026-12-19-v3-draft, slides 1 to 5. I read only the five rendered images. I checked the weighted totals by hand from the N column and the percentages shown.

## Slide 1, "One muon design serves prompt muons, other users and displaced muons."

What I learnt. The design has four ways of making an HLT muon. Three make prompt muons: from an L1 tracker muon, from an L1 standalone muon, and with no L1 at all. A fourth makes displaced muons from muon segments that no track has used, matched to an L1 standalone muon, with a tracker track added when one is found. A muon with an HLT track takes priority, and duplicates are counted once.

Text against figure. There is no data on this slide, so the title "serves" is a statement of intent that later slides must support. The sentence "Without a track, the second row would give displaced muons half their pT" is a quantitative claim that no slide in the deck shows. "Tracks need χ²/ndof below 2.04" is stated as part of the design here, but slide 5 lists the same cut as a separate selection that removes muons (see deck section).

Unclear.
- Row 2, box 2: "on segments not on a first row muon". I took "first row" to mean row 1 of this diagram, but it reads like jargon.
- Row 3, box 1: "other users" is never defined. Who are they?
- Row 4, box 1: "not on any HLT track with muon segments" can be read two ways (segments not attached to any track, or segments not on tracks that already have segments).
- Row 4, box 2: what does "on the rest, any direction, 3 stations" mean? The rest of which segments, and is fit 2 run only when fit 1 fails?
- Row 4, box 3: "Kalman fit for pT" with "no beam spot". Is this the L1 Kalman pT or a new HLT fit?
- "within ΔR 0.025", "ΔR 0.6", "ΔR 0.3": ΔR between which two objects in each case is not said.
- "except above 200 GeV" for the χ² cut, "A muon found twice is counted once" (what defines twice?), "Barrel L1 bug fixed" (which bug, and does it affect the release comparison?), "12.5 ns of the crossing", GEM, timing.
- "A muon with an HLT track wins": wins against what, in which overlap?

## Slide 2, "Same L1 as the release, 83% of BsToMuMu muons against 79%, half the fakes."

What I learnt. On BsToMuMu at PU200 with true pT above 3 GeV and |η| below 2.4, the release HLT finds 78.7% of muons. The new design finds 82.8% from L1 muons only, 86.2% adding muons without L1, and 83.1% when the event must have an L1 tracker muon above 3.5 GeV like the release. The gain is largest at 3 to 4 GeV. Fakes per MinBias event fall from 9.4% to 4.7% in that last configuration.

Text against figure.
- The plot points agree with the table in every bin, read by eye (for example 3-4 GeV, about 48, 55, 63, 54).
- Weighted totals add up. 1106+762+1415+437 = 3720. The bins give 78.7%, 82.8%, 86.2% and 83.1%, matching the "BsToMuMu muons" row. Fakes by bin sum to 9.4%, 5.8%, 7.1% and 4.6% (shown 4.7%, rounding).
- The title's "83%" and "half the fakes" (4.7% against 9.4%) both come from the "New all, L1 > 3.5" column, which is grey and therefore "not checked by a blind recompute". The footnote also says that this L1 requirement is "not checked". The headline rests on the one column the slide itself marks as unverified. "83%" could also be read as the checked 82.8% in "New L1 only", but that column has 5.8% fakes, which is 62% of the release, not half.
- "Same L1 as the release" is true only at the event level. The green column also includes muons without an L1 object, so per muon it is not the same L1.
- The Z muons, BsToMuMu pairs and Z pairs rows have no plot. The Z selection (pT, η) is not stated.

Unclear.
- "Fake" is never defined on this slide or anywhere in the deck. Is it an HLT muon with no true muon within some ΔR? Are muons from b and c decays fakes?
- Whether the ID and isolation of slide 5 are applied to these fakes and efficiencies is not said.
- "fakes / events [%]" with N = 2750 in every row. N is the number of events, so the percentage is fakes per event times 100. That is readable but unusual and should be stated.
- Efficiency is binned in true pT and fakes in HLT pT. That is a reasonable choice, but it is not explained.
- Pair definition: "Pairs have opposite charge, dz below 0.71 cm and L1 on at least one muon." What is the denominator (true pairs with both muons in acceptance?). Why 0.71 cm? Does "L1 on at least one muon" also apply to the release column?
- Why "New all, L1 > 3.5" has fewer fakes (4.7%) than "New L1 only" (5.8%) while finding more muons is not explained. I assume the event-level L1 requirement removes MinBias events, but the slide does not say so.
- Z pairs row is entirely grey, including the release value 93.3%. BsToMuMu pairs has a black release value. The reason for the difference is not given.

## Slide 3, "Requiring L1 standalone, we find 66% of muons displaced up to 50 cm."

What I learnt. On a displaced muon gun without pileup, the release HLT finds almost no displaced muons (0.1%) because it starts from L1 tracker muons. The new displaced path finds 66% when it requires an L1 standalone muon, 92% without that requirement, against 98% for offline without L1. Efficiency falls slowly with dxy.

Text against figure.
- Plot and table agree (hollow diamonds about 76, 70, 62, 66).
- N adds up, 464+1344+2518 = 4326. Weighted totals give 66.3%, 91.9%, 97.8% and 0.1% (about 4 muons, matching slide 4's "4 of 4326").
- "MinBias events with a muon above 20 GeV are 0.4% without L1, and 1 event of 5500 with the L1 muon." Neither number is on the figure, and there is no uncertainty. 1 of 5500 has a very large relative uncertainty. Why 20 GeV is the threshold is not said. The footer "Checked by a blind recompute" does not say whether it covers these MinBias numbers.
- "A tracker track is found for 41% of our muons" is not on this slide. "45% above 10 GeV" matches slide 4's "all, has a track, 45%", but slide 4 uses only muons also found by offline, so the samples are not exactly the same.

Unclear.
- "Found within ΔR 1.0" is a very loose match. ΔR between the HLT muon and the true muon at which point (vertex or muon system)?
- The pT and dxy spectra of the gun, and whether dz or Lxy is also varied.
- "New no L1" here and "New all" on slide 2 seem to be the same idea under different names.
- "Offline no L1" is offline reconstruction of which kind (displaced standalone, global)?
- "MinBias at PU200" is in the footer, but the MinBias count 5500 here differs from N = 2750 on slide 2 without explanation.

## Slide 4, "Tracker tracks cut our pT spread to 21%, close to offline overall."

What I learnt. For displaced muons above 10 GeV found both by the new path with L1 standalone and by offline, the standalone pT spread is 36%. Adding a tracker track when found brings it to 21%, the same as offline overall. Tracks are found for 17% in the barrel, 33% in the overlap and 79% in the endcap.

Text against figure.
- The table supports the title: 36% to 21%, offline 21%. "Worse than offline in the barrel and the overlap, and better in the endcap" matches 29 against 23, 30 against 25, 11 against 16.
- The histogram agrees in shape. The track curve has a taller, narrower peak than the standalone curve, and the overflow above 2.5 drops from about 130 to about 80 muons (offline about 40).
- "has a track" weighted by N gives 45.4%, matching "all 45%". N adds up, 922+349+911 = 2182.
- "The 45% of our muons with a track have a spread of 6%." The 6% is not on the slide.
- "9% for offline" is not on the slide, and it is not clear what it means (offline finds a track for 9% in the barrel?).
- "as expected for displaced muons" is a claim without support on the slide.
- The footer says the offline spread is not checked, but the offline column is printed in dark grey and black like the checked columns. Slides 2 and 5 use light grey for unchecked numbers. The title's "close to offline" rests on this unchecked column.

Unclear.
- "track if found" means track pT when there is one and standalone pT otherwise. That is guessable but should be said in the header or footer.
- Whether the spread has uncertainties. Barrel 29% against offline 23% on 922 muons is likely significant, but none are shown.
- "the displaced tracking of the offline release" is not shown in the slide 1 diagram.
- How the overlap region 0.83 to 1.24 relates to the track finding rate (33%).

## Slide 5, "The ID removes fakes. Isolation and the impact parameter remove b and c muons."

What I learnt. A BDT ID keeps 98% of W/Z muons and about 37% of fakes, but about 91% of b and c muons and of Upsilon muons. Isolation (not checked) keeps 44% of b and 30% of c muons against 99% of W/Z. A |dxy| cut at 3 errors keeps 27% of b and 25% of c muons against 99% of W/Z.

Text against figure.
- Title sentence 1 is supported by the ID column (37.0% and 37.2% of fakes kept).
- Title sentence 2. The isolation part rests entirely on a grey, unchecked column. The impact parameter part is supported (27.3% and 25.0%).
- "b and c muons have the same track quality as W muons of the same pT, so the ID cannot remove them." The table does not show this. There is no pT-matched comparison, and the ID keeps 92.5% and 90.6% of b and c muons against 98.0% of W/Z, so on the table the ID does remove a few percent more of them. Upsilon muons (real prompt muons) lose about as much (90.9%), which suggests a low-pT effect, but this is inference.
- The impact parameter cut also removes fakes (74.2%, 87.2% kept) and pileup muons (52.2%, 55.7%). The title does not mention this.
- "Odd events" with N = 965 etc. N appears to be muons, not events.

Unclear.
- Are the four columns each applied alone to the same N, or one after the other? The line "How much isolation and impact parameter remove together is not measured yet" suggests each alone, but the header does not say so.
- What the ID BDT uses as inputs and how it was trained (signal and background samples).
- Why Upsilon isolation is "not run".
- "with segments" in the footer: with how many stations (slide 1 has 1 or 2 depending on the row)?
- "beam width added" in the dxy column header.
- "W and Z samples" against "ttbar, W" as separate rows, and why ttbar W isolation is 96.8% against 99.4%.

## The deck as a whole

The story holds. Slide 1 shows the design, slide 2 the prompt result, slides 3 and 4 the displaced result, slide 5 the prompt selection cuts. Slide 3's diagram is identical to slide 1 row 4. The release is CMSSW_20_1_0_pre5 on every slide. Segment timing (12.5 ns) agrees between slides 1 and 3. "4 of 4326" on slide 4 matches 0.1% of 4326 on slide 3, and the 45% track rate matches between slides 3 and 4.

Inconsistencies.
- Names. The same variants appear under different names: "New, with muons without L1" (legend) and "New all" (table header) on slide 2, "New no L1" on slide 3. "New, L1 muons only" and "New L1 only" on slide 2. "L1 standalone" and "L1 SA" on slide 3.
- The χ²/ndof cut. Slide 1 says tracks need χ²/ndof below 2.04 as part of the design. Slide 5 shows the same cut as a selection that keeps only 93.0% of ttbar fakes and 90.1% of MinBias fakes. If the cut is already in the design, it should keep 100%. Either the slide 5 sample is taken before the cut, or slide 1 is wrong. Neither slide says which.
- Fake counts. Slide 2 has 2750 MinBias events with 7.1% fakes in "New all", about 195 fakes. Slide 5 counts 274 MinBias fakes in odd events only. Slide 3 mentions 5500 MinBias events. I could not reconcile these. The definition or selection of fakes, or the event count, must differ between slides, and none of it is stated.
- Grey convention. Slides 2 and 5 grey out unchecked numbers. Slide 4 has an unchecked offline column that is not greyed.
- Whether ID and isolation (slide 5) are applied to the slide 2 numbers is not said, although slide 1 says prompt muons have them.

Weakest point. A skeptical physicist would attack the slide 2 title first. Its two headline numbers, 83% and "half the fakes", come from the "New all, L1 > 3.5" column, which the slide itself greys out as not checked and whose L1 requirement the footnote says is not checked. "Fake" is not defined anywhere, the counts of MinBias fakes on slides 2 and 5 do not reconcile, and it is not said whether the ID of slide 5 is applied. The comparison with the release that the deck leads with therefore rests on the least verified numbers in the deck.
