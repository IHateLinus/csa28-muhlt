# Independent reader, 17 Dec 2026 10:48 PT, on the first render of the two slides (verbatim)
10:48 PT, 17 Dec 2026. Model claude-opus-5-5. SKILL.md 19932 bytes, dated 1 Jan 1980.

**1. What I learnt**
- Slide 1: muons start from an L1 tracker muon plus segments, or from a standalone fit that then looks for a track. Unmatched standalone muons are kept.
- Slide 2: the second start raises BsToMuMu from 2975 to 3109 of 3720, and fakes from 150 to 181.
- Bottom line: a small efficiency gain for a modest fake cost, still unchecked.

**2. Checks**
- All bin sums hold. 80% and 95% hold (2975/3720, 619/649). "A fifth" holds (31/150 = 21%).
- "About 4%" holds overall: 4.5% relative, 3.6 points. Z gives 3.9% relative.
- "At all pT" is loose. The gain in points is 2.3, 5.2, 3.5 and 4.3 by bin.
- The fake increase is uneven: 10%, 31%, then 83% at 5-10 GeV (12 to 22, small counts).
- No counts shown, so I cannot check: 8 in 10, 9 in 10, 1 in 10, "nearly all", 1%, 12%.

**3. Problems, most important first**
1. The release comparison is unequal. The release needs an L1 tracker muon above 3.5 GeV. With that condition the track start finds 2901, below the release's 2927. The plot shows it ahead, and only small print says so. Plot equal conditions, and give both starts with it too.
2. The title states an unchecked result. Check it, or put "not checked" beside the title.
3. Slide 1 says the second start uses "segments left over", yet "a muon found by both starts" exists. Explain how.
4. "Fake" is unclear. Say whether decays in flight count, and what "next to" means.
5. "4%" could be relative or points. Say which.
6. "Same direction, compatible pT" and "next to" have no values. Add them.
7. "No new tracking is needed" rests on an unshown number. Add counts.
8. "Barrel L1 bug fixed" does not say whether the release has the fix too.
9. Efficiency error bars are invisible. Say they are smaller than the markers.
10. The slide 2 footnote is dense. Use a small table.

# What was done
Fixed: 1 (equal L1 plotted for the track start), 2, 3, 5, 7, 8, 10.
Partly: 4 (the matching rule is on the slide, decays in flight are not mentioned), 6 (the cone of the first start is given, the search windows of the second start are not).
Open: 1 (both starts with the release L1 condition not computed), 9.
