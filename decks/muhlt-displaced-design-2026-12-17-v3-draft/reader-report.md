Fresh reader, verbatim. What was done: 2 (titles, "few muons", MinBias), 3.1, 3.2, 3.4, 3.6, 3.7, 3.8 and the region boundaries fixed. Open: uncertainties, the "not checked" stays in the footer, the numbers without a plot stay as text.

13:29 PT, 17 Dec 2026. Model claude-opus-5-5. how-ayagil-works SKILL.md: 19932 bytes, file date 1 Jan 1980. PNGs read: both 13:27.

**1. What they tell me**
- Slide 1: A muon-system-first chain with an L1 standalone muon finds 66.4% of 4326 gun muons, against 0.1% for the release HLT. Without L1 it finds 91.9% (offline 97.8%), and L1 cuts the MinBias rate to 0.02%.
- Slide 2: Adding a tracker track when found narrows the overall pT spread from 36% to 21%, equal to offline. The gain is mainly endcap, and pileup is untested.

**2. Not supported by the figure or table**
- S2 title, "when found": 21% covers all 2182 muons, and only 45% have a track. The spread for muons with a track is not shown.
- S2 title, "as offline": true only for the total. Barrel 29 vs 23%, overlap 30 vs 25%, endcap 11 vs 16%. Above 2.5, ours has about 80 muons, offline about 40.
- S2 "few muons get a track, for offline too": no offline track fraction shown.
- S2 "changes nothing" in MinBias: rests on 1 event.
- S1, no plot or table behind them: 1.3%, 0.4%, 0.02%, 41%, the 68/85/55% ceiling, "improves the pT".

**3. Unclear or misleading, most important first**
1. S2 column "with track" reads as muons having a track. Barrel 29% is for a sample where 17% have one.
2. S1 title gives no conditions: gun, no pileup, dxy below 50 cm, pT above 3 GeV. It can also read as 66% of muons that have an L1 standalone.
3. S1 title number is "not checked yet", said only in small print. Same for all of S2.
4. S1 efficiency has no pileup, the rate is PU200. 0.02% is 1 event of 5500, not stated on S1.
5. S1 release near 0% starts from L1 tracker muons, a different L1 input. Small print only.
6. S1 plot has no legend. Open and filled diamonds are unexplained, and both "New" columns share one colour.
7. S1 "with three stations": Standalone 1 needs 2, Standalone 2 needs 3. The 1.3% starting point is undefined.
8. 41% (S1) and 45% (S2) track fractions differ without explanation. Possibly the pT cut or the selection [inferred].
9. S2 uses only muons found by both ours and offline, so it is a selected sample.
10. Undefined: barrel, overlap and endcap boundaries, "Segments within 12.5 ns", what ΔR 1.0 is measured between, and the offline muon type. No uncertainties on either slide.
