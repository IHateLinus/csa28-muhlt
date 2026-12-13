# Independent reader report, muHLT overview v4 and L1 emulator issues v5

Time 13:53 PT, 13 Dec 2026 (clock read at the end of the reading). Model Claude Opus 5.5 (claude-opus-5-5). how-ayagil-works SKILL.md is 18367 bytes, file date 1 Jan 1980 (the synced copy carries no real date). physics-deck-craft and performance-comparison-method were loaded too.

What I read. Overview, all 35 PNGs in deck-overview-v4-r4/render3, with the current HTML in muhlt-overview-2026-12-13-v4/project/slides (slide 5 text taken from the HTML, which differs from the render in the BsToMuMu bullet). Issues deck, the 18 PNGs in deck-issues-v5-r4/render3, with r5 for slides 3 and 6, and the current HTML in l1-emulator-issues-2026-12-13-v5/project/slides. Ten issues-deck plot slides have different image blobs from their overview twins, so I compared the renders pixel by pixel in the plot area. All ten are identical (0 differing pixels), so their plots are reviewed once, under the overview. The issues-deck slides whose text differs from the overview are reviewed separately below. I looked at no study code or data.

The most important points come first. The per-slide notes follow.

## The ten points that matter most

1. The bottom line (overview 2) leaves out the largest unexplained loss. The release misses 35 of 279 SingleMuPt10 barrel muons (overview 29 and 34) and, per the note of 34, 21 of 131 ZMM barrel muons. The bottom line names only the endcap and overlap losses. The weak spot belongs in the bottom line.
2. "1,676 of 1,678" (overview 2 and 5) is conditional. It counts only SA muons that are truth-matched and whose muon has a truth-matched track. Muons with no SA muon are outside the count, for example 169 of 444 endcap SingleMuPt10 muons and 190 of 207 BsToMuMu muons at 2 to 5 GeV. Read cold, the number sounds like an end-to-end efficiency.
3. Several "window keeps all" statements are true by construction. The phi-only association (overview 5 footnote, 7, 9) already requires |deta| below 0.5. So "the 0.5 window keeps all 436 in eta" (5), "0.5 loses none" (9) and the title "the 0.5 window keeps it" (7) cannot fail. When the association is widened to |deta| below 1.0, 0.5 keeps only 337 of 354 SingleMuPt100 and 234 of 243 ZMM (plot on 9). Also, the "no cut" end of that scan is bounded at 1.0 by the association, so "No eta cut keeps all" (8) is also by construction, and the plot on 9 even shows 353 of 354.
4. The association names are confusing and nearly opposite. "Loose in phi" (6, 10, 14) means nearest in eta, with |dphi| below 1. "Associated by phi only" (5), "loose in eta" (7, 11, 15), "P" (9) and "phi-only association" (28) all mean nearest in phi within 0.05, with |deta| below 0.5. "D" (13) is the loose association in phi. "T" is the truth-matched SA muon. One reader cannot hold these apart. Define each association once, give it one name and use that name everywhere, plots included.
5. Different stations for the barrel in the two halves of the overview. The window slides compare barrel SA muons at MB1 (4, and the truth match on 5 uses the truth phi at the station of the SA phi). The emulator slides define "found" at MB2 (18). That is why the windows table has 251 truth-matched barrel KMTF SA muons in SingleMuPt10 while the bypass table has 244 of 279 barrel muons found. The two numbers are never related on any slide.
6. Numbers that disagree between slides.
   - Overview 8 says 0.5 keeps "337 of 353" SingleMuPt100, and its plot legend says 337/353. The plot on 9 says 337/354 and, with no eta cut, 353/354.
   - Overview 9 says the wrapped SA muons are "115 of 173 at truth |eta| 0.8 and above". Overview 28 gives 63/66 + 34/42 + 28/101 = 125 of 209 at 0.8 and above.
   - Overview 22 and issues 6 say the loss is "32 of 54 at |eta| 0.83 to 1.0". The plot on overview 24 and issues 8 gives 22 found of 53, that is 31 lost of 53. Presumably the muon with no muon hits accounts for the difference, but no slide says so for this bin.
   - Overview 21 says "The plot shows 440", and the plot is from the bypass reruns. The note of 19 says "The bypass study counts 439 without the cut, its check 440". So the bypass plot should show 439. The note of 29 says "440 against 439" and does not say which count is which.
   - Overview 30 says "Together they add 0.03 to 0.05 unmatched SA muons per event". The table on 29 gives 0.03, 0.04 and 0.04.
7. Titles that claim more than their figures.
   - Overview 33: "0.001 rad keeps same-muon stubs together". Its own bullet and slide 31 say 12 of 964 same-muon pairs lie at 0.004 to 0.021 rad. So 0.001 rad keeps 952 of 964. Also, tolerance 0 gives the same output as 0.001 (top panels, "67 tolerances from 0 to pi give 1 distinct output"). The data set no lower limit either, so "0.001 rad is the recommended tolerance" is not supported by this plot.
   - Overview 32 and 35: "removes most KMTF and OMTF duplicates". Barrel duplicates in SingleMuPt10 go only from 27 to 19 of 251. That is still more than the release value of 17 of 244 (29).
   - Issues 13: "recover nearly all lost muons" and "the overlap loss disappears". The table shows 33 of 169 lost endcap muons not recovered and 3 of 133 overlap muons still lost.
   - Overview 14 and 15: "sits well inside" with no exception named, although BsToMuMu keeps 19 of 20 and 18 of 20 in the loose association. The overlap slides (10, 11) do name BsToMuMu as the exception. Overview 11 names only BsToMuMu, but its text says TTbar keeps 10 of 11.
8. An unfavourable result is in the issues deck but not in the overview. Issues 9 says "KMTF displaced tracks do not clearly improve, closer for 39 of 72 and 33 of 56, and get large tails." Overview 25 and 26 drop it.
9. The two decks contradict each other on KMTF.
   - The product overflow affects "1 low-pT track per sample" (issues 11) or "1 displaced-list track per sample" (overview 27).
   - Issues 9 says the tested fix already gives the constant two more integer bits and the product 18 bits. Overview 27 says "a fix of aPhi[0] must widen the product too" and never says what the tested fix did. So an overview reader cannot tell whether the "fixed" numbers on 25 and 26 suffered the low-pT overflow.
10. The motivation of the whole path is unchecked and has no figure. Overview 4: "In TTbar, 34 of 46 truth muons with |eta| below 0.8 and pT above 10 GeV have no L1 tracker muon. This count is not checked." It says that the release seeding misses about three quarters of barrel muons above 10 GeV in TTbar. That is a strong statement about Path A, it rests on 46 muons, and nothing later returns to it.

## Overview deck, slide by slide

### Overview 1, cover, "muHLT, HLT muons from L1 muons and the HLT general tracks"
Learnt. A second Phase-2 HLT muon path that builds no tracks of its own, studied in CMSSW_20_1_0_pre5 RelVal with PU200 and D128.
Objections. None.

### Overview 2, "Bottom line"
Learnt. The question is whether HLT muons can be built from L1 muons plus the existing HLT general tracks. Outside-in from L1 SA muons finds the true track inside the windows almost always. Two emulator problems drop many endcap and overlap SA muons, and a test copy recovers most of them. Path B has not been compared with Path A.
Objections.
- "The true track is inside its windows for 1,676 of 1,678 truth-matched SA muons." It does not say that this is conditional on an SA muon existing (top point 2).
- The barrel loss, 35 of 279 SingleMuPt10 (and 21 of 131 ZMM in a note), is missing from "Weak spots" (top point 1).
- "Two cuts in the L1 muon emulation drop the SA muon of ... 35 of 134 overlap muons." Per 22, one of the 35 has no muon hits and one fails the relevance cut. The overlap loss is a wrong field content (z in the eta field) that makes a stub-count requirement fail. Calling both "cuts", and the stub fix "loosened", misdescribes the eta fix. "A test copy with both cuts loosened" also does not match 29, where the overlap fix is "Barrel stub eta from z".
- The window result rests on windows chosen by looking at the same samples. No slide says the windows were fixed before the evaluation or on separate events.

### Overview 3, "muHLT is a second HLT muon path beside the release"
Learnt. Path A is the release, seeded by L1 tracker muons, and builds new tracks. Path B uses only general tracks, inside-out from an L1 direction and outside-in from an L2 or L1 SA muon.
Objections.
- The Path B diagram has no L1 tracker muon input, but 4 says "Path B still uses the L1 tracker muons as well". Which box is that?
- "L1 muon direction" is not defined. Which L1 objects?
- "cheap and fast" is not measured anywhere in the deck.
- "L2 or L1 SA muon". L2 never appears again, and all results use L1 SA muons only.

### Overview 4, "Outside-in matches L1 standalone muons to general tracks at the muon station"
Learnt. Outside-in starts from L1 SA muons built by the GMT from KMTF, OMTF and EMTF++. The barrel SA phi is at MB1, the overlap and endcap SA phi at ME2. The windows are |dphi| < 0.08 everywhere, |deta| < 0.5 in the barrel and |deta| < 0.1 elsewhere, with the track eta at the vertex.
Objections.
- "34 of 46 ... have no L1 tracker muon. This count is not checked." This is the motivation of the whole approach and it has no plot (top point 10).
- "68% of |dphi| is below 0.010 at MB1 and 0.032 at station 2 (MB2)". It does not say what dphi is between (SA muon and swum track, or SA muon and truth).
- The footnote says the TTbar count includes non-prompt muons. Non-prompt muons from b decays are often not isolated, so this population differs from the one the windows are tuned on. The 34 of 46 cannot be compared with the 45/45 on 5.

### Overview 5, "The true track is inside the windows for 1,676 of 1,678 truth-matched SA muons" (HTML text used)
Learnt. In five samples nearly every truth-matched SA muon has its true track inside the windows, with about 1.0 to 1.4 tracks above 2 GeV inside. The table sums check (1,676 of 1,678, misses in SingleMuPt100 barrel and BsToMuMu overlap).
Objections.
- "The 0.5 window keeps all 436 in eta" is true by construction (top point 3).
- "The true track is the nearest one in all but 10 cases." The denominator is not given (1,676?) and neither is which samples.
- The new BsToMuMu bullet uses 200 events ("17 of 207", "not checked") right beside a table that uses 100 BsToMuMu events. The table also uses SingleMuPt100 with 300 events while the plots on 6 to 16 use 500. ZMM appears in three subsets in the deck, 435 events here, 260 (files 1 to 3) on 21 to 33, and 84 (file 1) on 25 and 26. Say once, early, which subset is used where.
- "Mean number of tracks above 2 GeV inside" is shown without saying what outside-in does when more than one track is inside (keep all, or keep the nearest).

### Overview 6, "Barrel, the true track sits well inside the dphi window"
Learnt. The barrel true-track dphi peak is narrow, well inside 0.08. Background tracks are flat at a few per 0.01 bin.
Objections.
- "at most 10 per bin" excludes the overflow edge bins, which reach about 10^2 to 10^3 on the log scale. Say so.
- The SingleMuPt100 panel shows a true track (open square) near -0.12, outside the window. That is the 295 of 296. Fine, but the text says only "narrow peak".

### Overview 7, "Barrel, the deta peak is wide and the 0.5 window keeps it"
Learnt. The barrel SA eta is coarse. The true-track deta spread reaches about ±0.4.
Objections.
- The title cannot fail, because loose in eta is bounded at |deta| 0.5 (top point 3). The bullet admits this, but the title still claims it.
- "the slope wrap of issue 5". Issues are not numbered on the issues slide (17), so "issue 5" has to be counted by hand.

### Overview 8, "Barrel, a looser dphi cut adds tracks and no true tracks"
Learnt. Beyond 0.08 in dphi the share of true tracks inside is flat while the tracks inside rise. In deta, 0.5 keeps most, and no cut keeps nearly all with more tracks.
Objections.
- "337 of 353" contradicts the plot on 9 (337/354), and "No eta cut keeps all" contradicts 353/354 there. It is also by construction at the 1.0 association bound (top points 3 and 6).
- The bottom-panel means at the chosen window (SingleMuPt100 1.22, BsToMuMu 1.15) differ from the table on 5 (1.21, 1.00) because the samples differ. A reader comparing the two will be puzzled.

### Overview 9, "Barrel deta window, 0.2, 0.5 or no cut"
Learnt. A 0.2 window loses 2 to 6% of true tracks. Widening the association shows 31 SA muons with eta off by 0.5 to 1.0, many at the barrel edge. The window stays at 0.5 at the cost of the wrapped-eta muons.
Objections.
- The plot text is unreadable at slide size (legends of about 6 px). The plot title carries internal labels: "as in step 5b", "see check.txt".
- "0.5 loses none" is by construction for P (top point 3).
- "24 of them are at the barrel edge ... They are the partial cases of the slope wrap". This reads as if all 31 are partial wrap cases, while only 24 are at the edge. The note mentions a 24, 2 and 5 split that no slide explains. On the plot of 28, seven circled muons lie at truth |eta| 0.1 to 0.7.
- "115 of 173 at truth |eta| 0.8 and above" disagrees with the counts on 28 (125 of 209) (top point 6).
- A decision ("The barrel window stays at 0.5") sits on a slide whose numbers are all "Not checked".

### Overview 10, "Overlap, the true track sits inside the dphi window except in BsToMuMu"
Learnt. In the overlap the dphi peak is narrow for four samples. BsToMuMu has 49 of 51 truth-matched and 48 of 54 loosely associated true tracks inside.
Objections. "The loose tail reaches the edge of the plot" should give a number. How many are in the overflow bin?

### Overview 11, "Overlap, the true track sits inside the deta window except in BsToMuMu"
Learnt. The overlap deta peak is inside 0.1 except in BsToMuMu (49 of 56 loose).
Objections. The title names only BsToMuMu, but the first bullet says "TTbar keeps 10 of 11 loosely associated". Either name TTbar too or explain why 1 of 11 does not count.

### Overview 12, "Overlap, looser cuts gain only in BsToMuMu and TTbar"
Learnt. Only BsToMuMu, and TTbar by one muon, gain from looser overlap windows. The values read off the plot match the text (BsToMuMu 48/54 to 51/54 in dphi, 49/56 to 55/56 in deta, TTbar 10/11 to 11/11 at 0.105).
Objections. "TTbar gains" is a single muon. Quote it as a count, not as a gain.

### Overview 13, "BsToMuMu, most muons below 5 GeV have no truth-matched SA muon"
Learnt. At 2 to 5 GeV only 17 of 207 BsToMuMu muons have a truth-matched SA muon. The weak spot is L1 SA efficiency, not the window. The bar chart matches the text (17/207, 15/207, 66/123).
Objections.
- The left-panel legend says "barrel (BMTF SA, MB1)" and "endcap (EMTF SA ...)". The deck uses KMTF and EMTF++.
- The triangles at the top of the left panel ("above 0.5") look filled, which reads as truth-matched, while the legend gives "T ... above 0.5: 0" for overlap and endcap.
- The last bullet ("Between 0.08 and 0.2 in dphi the BsToMuMu overlap gains 48 to 51 of 54") is about the overlap loose association. It does not belong on a slide about pT dependence, and it uses a different association from the rest of the slide.
- Small plot text, unreadable at slide size.

### Overview 14, "Endcap, the true track sits well inside the dphi window"
Learnt. Every truth-matched endcap SA muon has its true track inside in dphi.
Objections. Loose BsToMuMu keeps 19 of 20, so the title is unqualified while the overlap titles name BsToMuMu (top point 7).

### Overview 15, "Endcap, the true track sits well inside the deta window"
Learnt. The same in deta, with loose BsToMuMu at 18 of 20.
Objections. The same as 14. The two BsToMuMu outliers at deta of about 0.12 and 0.27 are visible on the plot and are not named in the title.

### Overview 16, "Endcap, looser cuts gain true tracks only in BsToMuMu"
Learnt. Only BsToMuMu gains in deta (18, then 19 at 0.115, then 20 at 0.265 of 20). The plot matches.
Objections. BsToMuMu gains nothing in dphi (19 of 20 flat). The title could say "in deta".

### Overview 17, "Issues found in the Phase-2 L1 muon emulation"
Learnt. Six issues, two remedies and four observations, none reported yet.
Objections.
- The issues are not numbered, but 7, 9 and 32 refer to "issue 5".
- "Two more wraps with no effect, and a product a fix must widen." Per 27, the product overflow already changes one track per sample today.

### Overview 18, "Words used on the emulator slides"
Learnt. Definitions of GMT, relevance, quality cut, prompt truth muon, found (dR 0.1 at ME2 or MB2), unmatched (dR 0.3) and regions by true |eta|.
Objections.
- "found" uses MB2 for the barrel while 4 puts the barrel SA phi at MB1 (top point 5).
- "Unmatched ... so this is an upper bound on fakes." Overview 32 shows that the removed unmatched KMTF SA muons are real muons with a wrapped eta. Unmatched therefore also counts mismeasured real muons, which matters when 30 is read as a fake cost.
- Plot captions on 21 and 24 say "SA prompt muon", while this slide says "an SA muon". Are displaced SA muons excluded?

### Overview 19, "169 of 444 endcap muons lose their L1 SA muon at a relevance cut in the GMT"
Learnt. The GMT keeps EMTF++ tracks only at relevance exactly 127. All 169 lost muons have a track nearby that fails this. The |eta| table sums to 169 of 444 and matches 21.
Objections.
- The title drops "nearly all" (the issues deck keeps it), although 4 of the 169 also fail the quality cut.
- "439 or 440 ... in two independent counts" with no reason given on the slide.

### Overview 20, "No lost endcap muon has a nearby EMTF++ track at relevance 127"
Learnt. The nearest tracks of lost muons score just below 127 (136 of 169 at 120 to 126). Found muons mostly have 127.
Objections.
- The plot is the nearest track only, while the title says any nearby track. The claim about any track within 0.3 comes from 19, not from this figure.
- The plot shows 51 of 275 found muons whose nearest track is not at 127 (30 at 126, 9 at 120 to 125, 12 lower), and 3 with quality 3 or below. So the nearest track is often not the one that built the SA muon. That weakens the nearest-track score as a proxy for the lost muons too. Not discussed.
- The plot caption carries an internal path, "check/lost_endcap_tracks.csv".

### Overview 21, "SingleMuPt10 endcap muons are lost above |eta| 1.4, ZMM less, and relevance at least 120 recovers most"
Learnt. Efficiency per |eta| bin. The values read off the plot match the table on 19 (for example 30/70 at 2.0 to 2.2, 6/80 at 2.2 to 2.4). Relevance at least 120 reaches 67 of 80 at 2.2 to 2.4.
Objections.
- "The plot shows 440" contradicts the note of 19 (top point 6).
- "ZMM less". Overview 34 reports that the 2.0 to 2.2 loss differs between files (1 of 10 in one file against 39 of 60 in four others). The SingleMuPt10 against ZMM difference may come from the files rather than the physics. The slide should say that, or not contrast the samples.
- The ZMM pT spectrum differs from 10 GeV, which is another difference not named.

### Overview 22, "35 of 134 overlap muons lose their L1 SA muon, mostly because barrel stubs carry z in the eta field"
Learnt. DT stubs carry z in cm in their eta field, so the |deta| < 0.3 test against an OMTF candidate fails. The candidates keep fewer than two stubs and the cleaner removes them. This explains 33 of 35 (inferred).
Objections.
- "The loss is 32 of 54 at |eta| 0.83 to 1.0" against 31 of 53 on 24 (top point 6).
- "No DT stub passes" contradicts "Only 5 of 1166 DT stubs pass" on 23, unless the reader notices that 23 uses the muon eta as a stand-in.

### Overview 23, "The DT stub eta field holds z in cm, so the 0.3 eta test passes only by accident"
Learnt. The left plot shows the field equal to z (up to about ±650). The right plot shows that asinh(z/R) follows the muon eta, with 1112 of 1166 inside 0.3.
Objections.
- The first bullet says "OMTF candidates ... cannot pick up barrel stubs", and the second says 5 pass. The title wording "only by accident" fits the second.
- The y-axis label carries the internal name "offline_eta1".
- "The other 38 of 236 still fail, which we infer are stubs without a theta segment". The plot caption says there are 312 such stubs (all MB4 plus 116). Many of the horizontal-band points in the right panel lie inside the grey band, so the inference needs a count.

### Overview 24, "Overlap muons are lost below |eta| 1.0, and barrel stub eta from z recovers almost all"
Learnt. The overlap loss is at |eta| 0.83 to 1.0. The stub-eta fix brings 99/133 to 130/133 in SingleMuPt10 and 57/78 to 78/78 in ZMM. The plot matches.
Objections.
- The "No OMTF stub requirement" variant (132/133, 0.32 per event) is not in the bypass table on 29.
- The ZMM low bins have N = 7 and 18 (open markers). The 25 of 25 rests on them.

### Overview 25, "KMTF steps phi to the vertex with a wrapped constant"
Learnt. aPhi[0] = 5.653 in ap_fixed<15,2> becomes 1.653. The fix moves the median of q times (vertex phi minus true phi) from -0.229 to +0.066 (SingleMuPt10) and from -0.065 to +0.014 (ZMM). SA muons are unaffected.
Objections.
- It does not say what the "fixed" rerun changed (the issues deck says two more integer bits and an 18-bit product). Without that, 27 makes the reader doubt these numbers.
- The displaced-track result of the issues deck is missing (top point 8).
- The medians come from 64 and 54 tracks without an uncertainty.

### Overview 26, "The fix moves the KMTF vertex phi bias from -0.23 to +0.07 rad at 10 GeV"
Learnt. The histograms show the shift. 52 of 64 and 41 of 54 tracks move closer.
Objections.
- "widens the ZMM tail. The 95% point of |dphi| goes from 0.136 to 0.230 rad." With 54 tracks the 95% point is set by about three tracks (the zoom shows three fixed-version tracks at 0.18 to 0.34). That is not a measured widening without an uncertainty.
- "So the fix is needed but not enough." Slide 25 says no reader of the vertex phi exists and muHLT is not affected. Needed for what?

### Overview 27, "Two more KMTF constants wrap with no effect, and a fix must widen the product too"
Learnt. Two more constants wrap but are overwritten. The 16-bit product wraps for |K| above 19820, and with 5.653 it would wrap above 5796, below about 4.5 GeV. The ratio 19820/5796 = 3.42 = 5.653/1.653 checks.
Objections.
- The title says "with no effect", but the third row has an effect today.
- "1 displaced-list track per sample" against "1 low-pT track per sample" in the issues deck (top point 9).

### Overview 28, "Barrel SA eta flips sign above |eta| about 0.85 because the DT theta slope wraps in 16 bits"
Learnt. The DT theta slope k (slope times 2^15) is cast to 16 bits, so slopes of 1 or more wrap. The KMTF eta follows k. The left plot shows the wrapped branches clearly, and the right plot shows the sign-flipped SA eta.
Objections.
- A slope of 1 is |eta| = asinh(1) = 0.88. "about 0.85" is loose, and the plot title says the same.
- The plot title gives "truth |eta| 0.9-1.1, 70/74" while the text gives 63/66 at 0.9 to 1.0 and 34/42 at 1.0 to 1.3. The bins differ and the reader cannot reconcile them (the note admits this).
- The plot says "Not independently checked" while the note says the sign counts are from the independent check.
- "26 of 938 below 0.8" also flip. That is unexplained by a wrap at 0.88 and is not discussed.
- The legend has the internal label "v5 plot 3", and the alt text calls the circled 31 "barrel-edge muons", against 24 of 31 on 9.
- Barrel SA muons at truth |eta| 1.0 to 1.3 lie in the overlap region of 18. That is fine because these slides split by track finder, but say it here.

### Overview 29, "Two GMT changes recover 136 of 169 lost endcap and 32 of 34 lost overlap SingleMuPt10 muons"
Learnt. The table of variants. The numbers are internally consistent (411 - 275 = 136, 131 - 99 = 32). Unmatched rises from 0.16 to 0.19, 0.18 to 0.22 and 0.09 to 0.13 per event.
Objections.
- Barrel found goes from 244 to 251 with the stub-eta fix. The barrel is defined as true |eta| < 0.83, and no slide explains why an overlap fix recovers 7 barrel muons.
- "Duplicates grow ... from 17 of 244 to 27 of 251 ... 11 of 99 to 29 of 131" is fine, but the endcap duplicates (66 of 411 on the plot of 32) are never mentioned.
- The unmatched rates are per event without counts or uncertainties. Over 200 TTbar events, 0.04 per event is about 8 SA muons.

### Overview 30, "Only dropping the relevance cut adds many unmatched SA muons"
Learnt. The stacked bars by track finder match the text. Dropping the relevance cut adds about 0.7 to 0.8 EMTF++ unmatched SA muons per event. Dropping the OMTF stub requirement adds 0.15 to 0.18, all OMTF.
Objections.
- "0.03 to 0.05" against 0.03 to 0.04 from the table.
- No uncertainties.
- Part of "unmatched" is real muons with a wrapped eta (32), so the "small cost" is not a pure fake cost.

### Overview 31, "Stubs of one muon seen by two track finders sit at the same phi but never compare equal"
Learnt. The GMT cleans KMTF against OMTF only by exact stub equality, and OMTF holds rescaled copies of DT stubs. 952 of 964 same-muon pairs have identical phi. The counts in the plot boxes sum correctly (46+578+43+230+9+46 = 952, 47+581+44+236+9+47 = 964).
Objections.
- The orange bars ("one of the two SA candidates has no truth muon") are the largest population at 0 in the barrel panels (110, 81, 24 pairs), larger than the same-muon pairs. The slide says nothing about them.
- The right panels are titled "OMTF and EMTF++, all stubs" and show "different stubs ... 5 of 678 within 0.001". Slide 33 says "Different endcap stubs, none within 0.001". These agree only if "all stubs" includes the barrel ones (597 + 81 = 678), which the title does not say.
- The title says same-muon stubs "sit at the same phi", while 12 of 964 do not.
- Why are OMTF and EMTF++ pairs shown when the cleaning in question is KMTF against OMTF?

### Overview 32, "Cleaning by stub position removes most KMTF and OMTF duplicates and loses one muon"
Learnt. A 0.001 rad stub-position equality removes many KMTF and OMTF duplicates and halves the unmatched rate in ZMM, at the cost of one ZMM barrel muon. The plot matches the quoted numbers (94/500 = 0.188 to 59/500 = 0.118, 58/260 = 0.223 to 27/260 = 0.104).
Objections.
- "most" is not true for SingleMuPt10 barrel duplicates, 27 to 19 (top point 7).
- The remaining endcap duplicates (66 of 411 SingleMuPt10, 34 of 170 ZMM in the plot) are large and not discussed.
- The plot is unreadable at slide size. It uses "BMTF" and "EMTF" labels and internal variant names ("r120bz", "r120bzd1", "gmtbypass variant", "omtfMinStubs").

### Overview 33, "In these samples every tolerance gives the same output, and 0.001 rad keeps same-muon stubs together"
Learnt. Scanning the tolerance from 0 to pi changes nothing in these samples. Same-muon pairs lie within 0.021 rad. Different barrel stubs are 6 to 14% within 0.001 rad.
Objections.
- The title overclaims (top point 7). 0.001 keeps 952 of 964 same-muon pairs. Tolerance 0 gives the same output, so the recommendation of 0.001 is not supported by this figure.
- "No two muons share a chamber here", so the risk measurement that would set an upper limit is absent. The recommendation should say it is a choice, not a result.
- Internal labels in the plot ("BypassSAMuonCleaner", "l1tStubsGmt:tps", "cmsRun"). The legend says "BMTF SA muons".

### Overview 34, "Observations not yet understood"
Learnt. An unexplained barrel loss of 35 of 279, a file-to-file endcap difference, full-scale EMTF++ pT, and one SA muon from stray hits.
Objections.
- The barrel loss of 12.5% is labelled an observation, but it is larger than the overlap loss that gets an issue slide. It belongs in the bottom line (top point 1).
- "9 of the 17 are at truth |eta| 0.16 to 0.21" is a striking concentration and is not interpreted. The issues deck says the 100 GeV muon crosses the gap between DT wheels 0 and 1, which the overview dropped.
- The note's ZMM barrel loss of 21 of 131 is not on the slide.

### Overview 35, "What is open"
Learnt. Inside-out, the Path A comparison, the L1 seed definition, rates and fakes, and the bug reports are open. Stub-position cleaning was tested and not adopted. The barrel window was decided at 0.5.
Objections. "removes most KMTF and OMTF duplicates" repeats the overclaim of 32.

## Issues deck, slides whose text differs from the overview

The plots of issues 4, 5, 7, 8, 10, 12, 14, 15, 16 and 17 are pixel-identical to overview 20, 21, 23, 24, 26, 28, 30, 31, 32 and 33, and their text is the same. The objections above apply to them unchanged.

### Issues 1, cover, "Issues found in the Phase-2 L1 muon emulation"
Learnt. The issues found while matching L1 SA muons to HLT tracks.
Objections. "for the muhlt study" uses the lower-case internal name, while the overview says muHLT.

### Issues 2, "Words used on the emulator slides"
Learnt. The same definitions as overview 18.
Objections. "The window slides instead split SA muons by the track finder" refers to slides that do not exist in this deck.

### Issues 3 (r5), "169 of 444 endcap muons lose their L1 standalone muon, nearly all at a relevance cut in the GMT"
Learnt. The same as overview 19, plus the score breakdown (63 + 73 + 18 + 15 = 169) and "167 within dR 0.1".
Objections.
- Layout. The source line runs over the red dashed separator in the r5 render.
- "Lost means no stored SA muon within dR 0.1 at CSC station 2", while the words slide says ME2, or ME1 when there is no station 2 position. Use one definition.
- "Quality is 14 or 15 for 162". The quality cut is "above 3", so the 3 tracks with quality 4 to 13 are left unexplained. Minor.

### Issues 6 (r5), "35 of 134 overlap muons lose their L1 standalone muon, mostly because barrel stubs carry z in the eta field"
Learnt. As overview 22, with "18 with one stub and 15 with none" and "32 of 54 at 0.83 to 1.0, 3 of 80 at 1.0 to 1.24" (sum 35 of 134).
Objections.
- "32 of 54" against 22 found of 53 on issues 8 (top point 6).
- "no DT stub passes" against "Only 5 of 1166 DT stubs pass" on issues 7.

### Issues 9, "The barrel Kalman track finder propagates phi to the vertex with a wrapped constant"
Learnt. As overview 25, plus the fix definition (two more integer bits, 18-bit product), the displaced-track result and the ZMM 95% point.
Objections. "In ZMM the 95% point ... grows from 0.136 to 0.230 rad" has the same small-sample problem as overview 26.

### Issues 11, "Three smaller fixed-point overflows in the same propagation step"
Learnt. Two overflows change nothing, and one changes one track per sample. bPhiB[0] = -1 goes into an unsigned type.
Objections.
- "vertex phi of 1 low-pT track per sample" against "1 displaced-list track per sample" in overview 27.
- Issues 9 says the tested fix already widened the product to 18 bits. "a fix must widen the product too" then reads as a requirement that is already met. Say so.

### Issues 13, "Loosening the relevance cut and fixing the barrel stub eta recover nearly all lost muons"
Learnt. A shorter version of the bypass table.
Objections.
- The title says "nearly all", but 33 of 169 endcap muons remain lost.
- "the overlap loss disappears", but 3 of 133 remain lost.
- There is no barrel column, so the 244 to 251 barrel change and the 35 of 279 barrel loss are invisible here.
- "Barrel and overlap muons found twice ... are not cleaned" gives no numbers, unlike the overview.
- The footnote says "RelValZMM_14 260 events", while the overview says "ZMM files 1 to 3".

### Issues 18, "Observations not yet understood"
Learnt. As overview 34, with "8191 times 1/32 GeV" and "crossing the gap between DT wheels 0 and 1".
Objections. The footnote "Not studied further" contrasts with the overview note, which cites a barrel-loss study.

## Contradictions between slides and between the decks (collected)

1. 337 of 353 (overview 8, text and legend) against 337/354 and 353/354 (overview 9 plot).
2. 115 of 173 wrapped at |eta| 0.8 and above (overview 9) against 125 of 209 (overview 28 counts).
3. 32 of 54 lost at 0.83 to 1.0 (overview 22, issues 6) against 22 found of 53 (overview 24, issues 8).
4. "The plot shows 440", from the bypass reruns (overview 21, issues 5), against "bypass study counts 439, its check 440" (note of overview 19 and issues 3).
5. 0.03 to 0.05 added unmatched (overview 30, issues 14) against 0.03 to 0.04 in the table (overview 29, issues 13).
6. The barrel is compared at MB1 (overview 4, 5) and found at MB2 (overview 18), giving 251 truth-matched against 244 found with no reconciliation.
7. Path B uses L1 tracker muons (overview 4) against the Path B diagram with no L1 tracker muon input (overview 3).
8. "No DT stub passes" (overview 22, issues 6) against "Only 5 of 1166 DT stubs pass" (overview 23, issues 7).
9. Different endcap stubs within 0.001 rad. 5 of 678, 6 of 404 and 6 of 258 in the "OMTF and EMTF++, all stubs" panels (overview 31) against "none within 0.001" (overview 33).
10. 24 of the 31 at the barrel edge (overview 9) against "the 31 barrel-edge muons" (alt text of overview 28) and "The 5 of the 31 barrel-edge muons below |eta| 0.78" (note of overview 35). The note of 9 gives a 24, 2 and 5 split, which is 7 off the edge, not 5.
11. KMTF product overflow, "1 low-pT track per sample" (issues 11) against "1 displaced-list track per sample" (overview 27).
12. The fix definition is in issues 9 (18-bit product) and absent from overview 25 to 27, where "a fix must widen the product too" suggests the tested fix did not.
13. The displaced-track result ("do not clearly improve ... large tails") is in issues 9 and dropped from the overview.
14. Bypass title, "nearly all lost muons" (issues 13) against "136 of 169 ... 32 of 34" (overview 29).
15. Relevance title, "nearly all at a relevance cut" (issues 3) against "at a relevance cut" (overview 19).
16. Overlap titles name the BsToMuMu exception (overview 10, 11), while the endcap titles do not (overview 14, 15) although BsToMuMu also loses 1 or 2 of 20 there. Overview 11 names only BsToMuMu while its text gives TTbar 10 of 11.
17. Track-finder names. KMTF and EMTF++ in the text, BMTF and EMTF in the plots of overview 13, 32 and 33.
18. "Two more wraps with no effect" (overview 17, 27 title) against an overflow with an effect today (overview 27, third row).
19. The words slide of the issues deck refers to "window slides" that are not in that deck. The plot of issues 12 refers to "the 31" and "v5 plot 3", which are defined nowhere in that deck.

## Speaker notes that contradict their slide

- Overview 19 note against overview 21 slide. The note says the bypass study counts 439. The slide says its bypass plot shows 440.
- Overview 28 note against its plot. The note says the sign counts are from the independent check. The plot title says "Not independently checked". The note admits this.
- Overview 35 note says "adoption waits for the tolerance plot". The tolerance plot is already slide 33 and recommends 0.001, so the note is stale.
- Overview 35 note calls all 31 "barrel-edge muons". Slide 9 says only 24 of 31 are at the edge.
- Overview 34 note carries a finding (ZMM misses 21 of 131 barrel muons, 18 with the wrong eta) that is absent from the slide and from the bottom line.
- Issues 11 note says "These matter once aPhi[0] is fixed", while the slide's third row has an effect today.
- Issues 13 note says "Removing the stub requirement in the cleaner gives the same overlap gain". The plot of issues 8 shows 132 of 133 against 130 of 133, about the same, and is consistent. I found no contradiction there.

## Presentation points

- Plots that cannot be read at slide size are overview 9, 13, 32 and 33 (issues 16 and 17). Their legends and in-plot annotations carry the numbers the text quotes.
- Internal labels on figures, which the deck rules exclude, are "step 5b", "check.txt", "check/lost_endcap_tracks.csv", "v5 plot 3", "offline_eta1", "l1tStubsGmt:tps", "r120bz", "r120bzd1", "gmtbypass variant", "BypassSAMuonCleaner" and "interStubDPhiMax" (the last also in slide text on 32 and 33).
- Issues 3 (r5) source line overlaps the separator line.

## What I did not do

I did not open any study code, data table or earlier deck version. I did not check the arithmetic of any number that is only in a note. Pixel identity of the ten shared plots was checked on the rendered PNGs only, in the region 1700 by 800 pixels below the title.
