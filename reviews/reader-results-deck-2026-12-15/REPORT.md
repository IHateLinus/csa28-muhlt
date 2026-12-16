Written Tue 15 Dec 2026 18:28 PT. Model Opus 5.5 (claude-opus-5-5). how-ayagil-works SKILL.md, 19932 bytes, dated 15 Dec 2026 08:08. physics-deck-craft also loaded.

# Independent reader, "Muons at the Phase-2 HLT", draft v1, 15 December 2026

I read only the 16 slide images, copied at 18:25 PT into `slides/` next to this file. I recomputed percentages and sums from the counts printed on the slides. Uncertainties below are mine, binomial or square root of N.

## 1. What I learnt

**From slide 2 alone.**
1. The release HLT finds 58% of BsToMuMu muons because of an L1 bug, and 79% once it is fixed.
2. A new method without L1 finds 81%, with 0.15 fakes per event against 0.09.
3. Matched to L1 for the trigger, the new method finds 76% against 79%, with 0.05 fakes against 0.09.
4. The new method costs 44 ms against 84 ms, but tracking and one piece of the new method are left out.
5. I did not learn what the bug is, what "private tracking" is, or why the title says "no L1" when the trigger rows need L1.

**From the whole deck.**
1. The new method tags the global tracks that have muon segments in two stations, and drops the L1-seeded tracking of the release.
2. Overall efficiency is close to the release with fixed L1, lower in the barrel below 5 GeV and higher in the endcap.
3. The net gain and the extra fakes both come from one bin, endcap 3 to 4 GeV. The deck does not say this.
4. With an L1 match the fakes halve and the barrel loses 9 points.
5. The time saving is the 37 ms of private tracking. The standalone muon, the rates and isolation are not finished.

## 2. Ranked points, most important first

**1. Slides 4 and 5 ("With the L1 fixed, the release finds more in the barrel, we in the endcap", "The price is more fakes"). The main finding is not stated.**
- In the endcap at 3 to 4 GeV we find 449 of 480 and the release 335, so we gain 114 muons. We have 285 fakes there and the release 125, so 160 more.
- In everything else together we find 2580 of 3240 and the release 2592. Fakes are 125 for us and 134 for the release.
- So outside one bin the two methods are the same in total. The 81% against 79% and the 0.15 against 0.09 on slide 2 both come from that bin.
- The two methods sit at different working points in that bin. No comparison at equal efficiency or equal fakes is shown.
- Fix. Say this on slide 5 and on slide 2. Add fakes against efficiency for that bin, or our fakes with the cut tightened to the release efficiency.

**2. Slide 7 ("Without private tracking, the muon chain takes half the time"). The time comparison favours us, and the caveats are in small print or backup.**
- Slide 14 says that in the menu the release chain stops when its L1 filter fails. Slide 7 says only "All steps run on every event", in the small print. The average release cost in the menu is therefore below 84 ms. Our muons for everybody run on every event. The title could reverse in the menu, and the slides do not let me tell.
- Global tracking is left out and its cost is given nowhere. Our chain cannot run without it.
- Our standalone muon is left out, while the release one is in.
- Slide 2 says the 84 ms is for the L1 as released. Slides 7 and 14 do not. With the L1 fixed the release has more barrel L1 muons to track, so its time may go up. This caveat goes the other way.
- Fix. Title "Run on every event, the muon chain takes half the time, global tracking not counted." Move the menu sentence from slide 14 to slide 7. Give the global tracking time and the release time weighted by the L1 pass fraction. State the L1 version.

**3. Slide 2 ("With the L1 bug fixed, both find about 80% of the muons. We need no L1 and no private tracking"). The title hides both losses and contradicts the table.**
- Fakes are 410 against 259, which is 1.6 times more. The title is silent.
- For the trigger we find 76% against 79%. The title is silent.
- "We need no L1" is true only for the first block. The second block says "matched to the fixed L1".
- "Both find about 80%" does not fit the Z row, 96% and 98%. It is true for BsToMuMu.
- Fix. "Without L1 we find as many BsToMuMu muons as the release, with 1.6 times the fakes. Matched to L1, we have half the fakes and find 3 points fewer."

**4. Slide 16 ("What we count"). The definition of a fake does not work as written.**
- "True muon" is defined as from the signal collision. "MinBias" is defined as having no signal collision. Read literally, every MinBias muon is a fake.
- The true muon is above 3 GeV in one line and above 2 GeV in the fake line.
- It is not said whether a real muon from a kaon or pion decay, made beyond 1 cm, counts as a fake. This decides what 0.15 per event means.
- Fix. Give MinBias its own true-muon definition, with the crossing, the 2 GeV and the production radius. Say what share of the fakes are decays in flight.

**5. Slide 8 ("Our standalone muon adds a little. It needs a time cut first"). The text claims more than the numbers give.**
- "It triples the fakes, because no time cut is applied yet" is not the full reason. 658 of 832 candidates are from other crossings, so 174 are not.
- 0.44 per event means 1196 to 1224 fakes, so the standalone muon adds 786 to 814. If all 658 were removed, about 130 to 155 would stay. The total would be about 0.20 per event. That is a third above our 0.15 and twice the release.
- 410 plus 832 is 1242, or 0.45 per event. The table says 0.44. Probably some candidates are real muons, but the slide does not say so.
- "Found" uses ΔR 0.2 for the standalone muon (slide 16). "Fake" gives only ΔR 0.05. If 0.05 was used for standalone fakes, the same candidate can be found in signal and fake in MinBias.
- 47 of 47 removed is a small sample. At 95% confidence up to 6% could survive.
- The title says "a little" and leaves out the tripled fakes. They are in the first bullet, so this is played down but not hidden.
- Fix. Title "Our standalone muon adds 1% of the muons and triples the fakes." Add the expected fakes after the time cut as an estimate. State the ΔR used for its fakes.

**6. Slide 6 ("For the trigger, we have half the fakes and find slightly fewer muons"). The barrel loss is played down, and the endcap win is missed.**
- The barrel is 64% against 73%, which is 124 muons of 1377. That is a 9 point loss and not "slightly".
- The bullet leaves out the overlap, where we also lose, 66% against 71%.
- "Half the fakes" is right, 129 against 259. The printed 0.05 and 0.09 do not show a half. Print the counts.
- In the endcap we win on both, 1473 against 1432 found and 104 against 189 fakes. This is the cleanest good result in the deck and it is not stated.
- Fix. Bullet "In the endcap we find more with about half the fakes. In the barrel we lose 9 points, in the overlap 5." Add fakes by region to the table.

**7. Slide 4. The title is too broad and one sentence has no support.**
- The release leads in the barrel at 3 to 4 GeV (111 against 76) and 4 to 5 GeV (229 against 202). At 5 to 10 GeV it is 486 against 477 of 512, about the size of the uncertainty. Above 10 GeV it is 174 each.
- The overlap is in the plot and absent from the title. We find 509 and the release 495 of 694.
- "Half of the barrel muons below 4 GeV do not reach two stations" is shown on no slide. It does not explain the gap either, because the release finds 28% there and we find 19%.
- Fix. "The release finds more in the barrel below 5 GeV, we find more in the endcap." Show the two-station number in backup or drop the sentence.

**8. Slides 2, 4, 5, 6, 8, 10, 12, 13 and 15 say "Not checked". The main results are unchecked.**
- Slide 11 says "Numbers checked by a blind recompute" for 3029 and 410. Slides 4, 5 and 10 show the same two numbers as "Not checked". The status is inconsistent.
- Fix. Check the numbers before showing the deck, then remove the label everywhere.

**9. No table has an uncertainty.**
- BsToMuMu totals carry about 0.7 points each. Barrel carries 1.3 and overlap 1.8. Fakes per event are 0.094 ± 0.006, 0.149 ± 0.007 and 0.047 ± 0.004.
- Z has only 649 muons. For the trigger 620 against 612 is 95.5 ± 0.8 against 94.3 ± 0.9, so there is no clear difference. The table shows 96% and 94% as if there were.
- The methods run on the same muons, so a paired comparison would be sharper. I cannot do it from the slides.
- Fix. Add one line with the uncertainty under each table.

**10. Slide 11 ("The direction cut halves our fakes and costs about 1% of the muons"). The test sample is not fully independent.**
- The small print says the position formula was adjusted on odd events. Only odd events are counted, so our method was partly shaped on its own test sample.
- Our cuts were tuned and the release was not retuned after the L1 fix (slide 13). That is unequal treatment, stated only in backup.
- "Keeps 98% of true muons in each of two views" does not explain the 1% loss in the title.
- "Gives nearly the same result" has no number. No cut value is given anywhere.
- Fix. Test on events never used. Give the cut values and the number behind "nearly".

## 3. Legibility

Sizes are my estimate, for a slide 7.5 inches high. I viewed slides 4, 5, 10 and 15 at half size. No text is cut, and no two texts overlap. The plot text is readable. The weak places are below.

| Slide | Text or element | Problem | Fix |
|---|---|---|---|
| 4, 5 | "BsToMuMu, PU200, prompt muons above 3 GeV. Bars 68%" and "MinBias, PU200, 2750 events. Bars 68%" | Smallest text in the plots, about 12 pt. Squeezed between legend and panel titles | Raise to the axis-label size and give it its own line |
| 4, 5 | ">10 (overflow)" | Wider than its bin. It runs past the panel edge towards the next panel, and ">10" sits lower than the other labels | Write ">10" only |
| 4, 5 | Row names "L1 released", "L1 fixed", "New" | Smaller than the counts, and different from the legend. Both L1 rows are the release, which is not said | "Release, L1 released" and "Release, L1 fixed", at the size of the counts |
| 4 | Error bars | Hidden behind the markers nearly everywhere. "Bars 68%" then puzzles the reader | Smaller markers |
| 4 | Points from 0.9 to 1.0 | Packed together at the top. The endcap gain above 4 GeV cannot be read by eye | Taller plot. There is free space above and below |
| 5 | Barrel and overlap panels | Bars are a few pixels high because all panels share the endcap scale. Two thirds of the plot is empty. Barrel 5 to 10 GeV, 13 against 6, is invisible | Log scale with points, or a second scale clearly marked |
| 5 | Open bars for "L1 as released" | The outline is almost as thick as the small bars are high | Points with error bars |
| 15 | "segments per 5 ns" | Very close to the tick numbers. Missing on the right panel, which has a different scale | More space, and label both |
| 15 | Small entries near zero | Four lines lie on each other on the axis. The out-of-time entries under the main peak matter most and cannot be seen at half size | Log scale, or one panel zoomed |
| 15 | Vertical dotted lines at -100 and 100 ns | They look like the time cut. They seem to mark under and overflow. The actual window is not drawn. The line style is also that of "2 or 3 away" | Remove them and draw the window |
| 15 | Whole figure | No sample, pileup or selection on it | Add them |
| 4, 5 | Blue and orange | Fine, also because the marker shapes differ on slide 4 | None |
| 10 | Table | About 13 pt, 12 rows and 6 columns. Readable on a laptop, hard from the back of a room | Split into found and fakes, with percentages |
| 14, 16 | Table and bullets | About 13 pt. Acceptable for backup | Larger, there is space |
| 2 to 8, 10 to 15 | Grey small print | About 12 pt and grey. It will be lost on a projector, yet it carries key caveats on 2, 6, 7 and 11 | Darker and larger. Move key caveats into the body |
| 3, 6, 8, 9, 11, 12, 13 | Empty lower part | A third to a half of the slide is blank | Use it for a plot or for larger text |

## 4. Other text against numbers

- Slide 2, 6, 8 and 13 percentages all agree with the counts on slide 10, where counts exist. Regional counts on slide 10 add up in every column. Slides 4 and 5 add up to slide 10.
- Slide 8, the 99% for Z with standalone has no count on any slide. 52 more muons gives 3081 of 3720, 83%, as stated.
- Slides 7 and 14, the rows add to 83.3, 43.1, 117 and 46.1. The sums printed are 84, 44, 119 and 47. Rounding can explain each one, but all four are low and someone will add them up. Fix by printing one decimal, or add "rows are rounded".
- Slide 7, "half the time" is 52%, and GEM is 52% of our time. Both are right. The second bullet stops before the point, which is that without GEM we would be at 21 ms.
- Slide 11, 39 fewer muons is 1.0 point of 3720, or 1.3% of those found. The fakes halve exactly. The title is right.
- Slide 12, the title names only the barrel. The overlap also gains from the fix, 421 to 495. After the fix L1 finds 2083 of 3547, only 59%. That weak result needs a sentence.
- Slide 13, the title is right, 24% and 23%. The small print "The other slides use the release chain rerun with the L1 barrel bug fixed" is wrong. Slides 2, 4, 5, 10 and 12 also show the L1 as released, and by slide 2 the time is for that version.
- Slide 15, "separates the bunch crossings" is slightly too strong. Both panels have a few out-of-time entries near 0 ns. In DT I read about 5 from 2 or 3 crossings away. In CSC I read about 4 from one after.
- Slide 3, "the same L1 muons" is wrong for the release. By slide 16 they are L3 muons, seeded by L1. "Tracking, none" should read "none of its own, uses the global tracks". The standalone muon is listed as part of the design, but slides 7 and 8 say it is not in yet.

## 5. Unclear, undefined or used too early

- "L1 bug" is in the title of slide 2 and is explained only on slide 12. Put one sentence on slide 2 or 3.
- "Private tracking" is used on slides 2 and 7 and never defined. Slide 3 says only "its own".
- "Muons for everybody" is never explained. Say who uses them, for example particle flow or b tagging, if that is meant.
- "New" has three versions, without L1, with L1, and with standalone. Slides 6, 7 and 8 all say just "New". Slide 11 says "New, all muons".
- "Fake" is used on slide 2 and first defined on slide 5.
- "Views", "stubs", "slope" and "position formula" on slides 11 and 12 are not explained.
- "Time window of half a crossing" on slide 8 could mean 12.5 ns on each side or in total.
- "The two runs" on slide 14 is clear only from the small print.

**References to backup**

| From | To | Verdict |
|---|---|---|
| 2 | 10, 16 | Right, but incomplete. Add 12 for the bug and 14 for the time |
| 3 | 11, 16 | Right |
| 4 | 10, 12 | Neither supports the two-station sentence |
| 5 | 10, 11 | Right for counts and cuts. The fake definition is on 16, which is missing |
| 6 | 13, 10 | 10 is right. 13 shows the old L1, which is another question. The L1 match is on 16 |
| 7 | 14 | Right |
| 8 | 15 | Does not answer. 15 has segment times. The 52, 658 of 832, 47 and 144 are on no backup slide |
| 12 | another deck | The audience does not have it. The file name is an internal label |
| 13 | 12 | Right |

## 6. Like with like

- **Fair.** Same true muons, regions and pT bins on slides 4 and 5. Same L1 for both on slides 6 and 13.
- **Not fair, or not shown to be.** Time (point 2). Different working points (point 1). Tuned against not retuned (point 10). ΔR for standalone fakes (point 5).
- **Slide 2 mixes L1 versions.** The efficiency case rests on the fixed L1, and the time case rests on the L1 as released. The table says "not measured", which is honest. The title does not.
- **Stored against rerun.** Slide 16 says the release numbers are as stored in the samples, and the fixed ones are rerun. No slide shows that a rerun with the old L1 gives back the stored result.
- **L1 thresholds.** Slide 12 uses muons above 2 GeV and the rest of the deck above 3 GeV. It is stated, but only in small print.
- **Hidden results.** Nothing is missing from the tables. The unfavourable ones are left out of titles on slides 2, 6, 7 and 8.

## 7. What to cut, and what a listener asks first

**Cut or merge.**
- Slide 9, last bullet and third bullet repeat slides 4 and 5. Keep only what will be done about them.
- Slide 13 repeats slide 10. Keep one.
- Slide 12, third bullet repeats slide 2.
- Slide 8 can go to backup until the time cut is applied.
- The second L1 column on slide 2 doubles the reading. Give the bug one line and keep the fixed L1 as the only comparison. This is his choice, because the 58% is what the release does today.

**Asked first, and missing.**
1. What is the trigger rate, and at what threshold. Slides 6 and 9 say honestly that it is not known.
2. What happens at equal fakes or equal efficiency.
3. What does global tracking cost, and is it really run on every event.
4. Is the L1 bug reported, and is the fix accepted by the L1 group.
5. Why stop at |η| of 2.4, when the Phase-2 muon system goes further and GEM takes half our time.
6. What are the fakes, decays in flight or random matches.
7. Why do we lose in the barrel, and can one station recover it.
8. Displaced muons, and momentum resolution. Slide 16 limits the truth to within 1 cm of the beam line, so nothing is known about displaced muons.
9. Who did the work. The cover has no names.

## 8. What I could not judge

- Whether any count is right. I saw no data and no code.
- Whether the L1 fix is correct, or the only L1 problem.
- Whether the menu changes the sign of the time result. It needs the L1 pass fraction and the tracking time.
- Which ΔR was used for standalone fakes, and why 410 plus 832 is not the number in the table.
- Significance of differences between methods on the same muons.
- Real projector contrast. I judged from the images only, and read slide 15 by eye.
