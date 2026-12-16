# Audit of the method and the claims, muon redesign, 15 Dec 2026

Time 15:25 PT, 15 Dec 2026. Model claude-fable-5-2. how-ayagil-works SKILL.md 19932 bytes, dated 15 Dec 08:08. performance-comparison-method and physics-deck-craft loaded.
Scope. The method and the claims of the deck draft decks/muhlt-redesign-2026-12-15-v2-draft and of the 15 Dec lines of STATE.md. I recomputed nothing beyond sums of saved tables. I changed no file. I started no job.
Labels. [M] read by me from a saved table. [C] read from code. [I] my inference. [mem] my memory, not confirmed.
All paths are under /home/users/yagil/csa28/exchange/muhlt.

## Bottom line
- The real question is not answered yet. No number in the record is the time of the designed muon slice in the unit of the budget.
- The record does hold the pieces of a candidate answer. Unpacking 9.7 ms, DT and CSC hits and segments 13.5 ms, own matching 0.06 ms. That is about 23 ms on one free core, before the standalone muon, the isolation sums and the object building. Nobody has put these together, and the unit is not the budget's unit.
- The headline "82% against 58%" compares our chain with a release that has a broken barrel L1. It says nothing about seeding against no seeding. Our own numbers say that dropping the seed gains 5 points and costs 2.5 times the candidates.
- The headline "136 ms against 114 ms" compares two stand-in modules with a forced run of today's chain on one signal sample. It decides nothing about the design.
- The two newest results (own matching, own standalone) are carried in STATE.md with stronger words than the evidence allows.
- The counts hold up. Every table I summed agrees with the slides.

## Rules broken by the earlier session
1. Test half used for tuning. studies/io-match/2026-12-15-light-match/README.md says "The formula was adjusted three times while looking at the odd BsToMuMu events". The odd events are the test half. The 3105 of 3720 is therefore a tuned number.
2. Two found rules where A. Yagil decided one. STATE.md line 303, 13 Dec 17:13, his "1-5 OK" to "one found rule for both paths, dR < 0.05 at the vertex". Slide 8 uses dR 0.05 for today and hit association for new (studies/io-match/2026-12-15-direction-cut/code/release_same_events.py). The change was not put to him.
3. A result stated before its data. STATE.md line 462, "Own light matching works as a CMSSW module". The MinBias comparison at equal efficiency does not exist (50 events, 26 against 20 candidates). STATE.md also writes "New chain before isolation would be 38 + 0.1 + 48 = 86 ms".
4. A proposal worded as a verdict. Slide 7, "Either GEM earns its time or it goes". His design says "Unpacking and local reconstruction: all of the muon system" (inputs-from-ayagil, budget deck page 19, muon deck slide 2). No decision of his on GEM segments is recorded.
5. Already flagged by the session itself. The 3 GeV matching threshold went into the headline before he was asked (STATE.md line 454). He then said ">3 GeV" (line 458).

## 1. The claims on the 16 slides

Slide 1, cover. Release and conditions. Supported.

Slide 2, goal.
- "The farm is 4 to 5 times short", "Muons get 30 ms". Supported as his own statements (budget deck pages 2 and 6). Nothing of ours measures them.
- His words of 15 Dec 12:01 are "30ms was my thumb" and "I actuallyt expect much less". The slide gives 30 ms as the budget and drops "much less".

Slide 3, problem.
- The table is copied from the budget deck page 4. Supported as a copy.
- "Muons cost as much as tracking". Partly. The 300 ms is read off a chart, good to 50 ms, on ttbar, with nobody knowing what the group contains (desk study, "What could not be established"). Our own forced run gives 114 ms without isolation and 331 ms with it (studies/timing/2026-12-15-two-chains/out/table.csv). With the menu's filters on BsToMuMu it gives 4.1 ms per event. The three numbers are not reconciled.
- "Muons never had one". His statement. No evidence in the record.

Slide 4, design. A design, stated as such. "A muon path fires only if its muon matches the L1 muon that fired it" is his decision (STATE.md line 440). The last line is stale. An own matcher now exists as a prototype.

Slide 5, today against new.
- The "today" column is read from code. Source is the desk study, which read cms-sw master of 13 Nov. The deck is on pre5. Not checked against pre5.
- "We drop both" reads as done. The standalone muon is not built and the matching is a prototype.

Slide 6, chain times. Numbers supported [M, two-chains/out/table.csv]. The wording goes beyond the evidence in four places.
- "Today's takes 114". True only when every module is forced on every event of a BsToMuMu sample. With the filters it is 4.1 ms, from 6 passing events.
- "The new chain takes 136". This is two stand-ins. The matcher stand-in is the release MuonIdProducer with a 3 cm cut, a different cut from the one behind the 82% [C, two-chains/code/new_cfg.py lines 34 to 39].
- "Global tracking is not included" is in small print. It is the whole premise.
- The slide is out of date. The own matcher (0.06 ms) came 20 minutes later.

Slide 7, hits and segments. Numbers supported [M, studies/timing/2026-12-15-muon-localreco/out, mean of two passes 37.5]. "We do not use GEM yet" is supported [C, matching uses DT and CSC only]. "Either GEM earns its time or it goes" is rule break 4. Unpacking is said to be missing. The two-chains job did time it, 9.7 ms for CSC, DT and GEM, no RPC unpacker (two-chains/README.md). The slide does not use that.

Slide 8, efficiency. Counts supported [M, direction-cut/out/release_vs_new_bins.csv, sums 2176 and 3054 of 3720]. New is checked by blind recompute. Today is not.
- Title "We find 82%. Today's HLT finds 58%". The 58% is the release with the barrel L1 bug. Barrel 10 to 200 GeV at 28% (51 of 185) is the mark of a broken chain. The slide says the bugs are in, in the text below. The title will still be read as the gain of the design.
- The gain of the design over a seeded chain with a working L1 is 82.1% against 76.8% (slide 10), or 5913 against 5864 of 7396 with the older cuts (slide 12). That is the fair statement, and it sits on slide 10 and in backup.
- 82% is one number for one pT spectrum. Half of the 3720 muons are below 5 GeV.
- No uncertainties and no counts per cell. Overlap 10 to 200 GeV is 77 of 77.
- "We lose half of the rest" joins two cut sets (443 of 842 from the fixed cuts on all events, 97 of 402 from the pull cut on odd events). Inferred, about right.

Slide 9, MinBias candidates. Counts supported [M, pull-direction-scan README and recompute-blind, direction-cut/out/release_minbias_regions.txt, 363 of 2750].
- "Seeded by L1 we are as clean as today". Partly. 412 against 363 candidates in the same 2750 events. "Clean" is purity, and purity is measured for neither. The two rows also differ in the L1 (fixed against released) and in efficiency (77% against 58%).
- "13 of 45 candidates are real muons. Most are not". One file, 100 events [M, studies/io-match/2026-12-15-probe-v14/out/pilot-objects.txt]. 11 prompt, 2 displaced, 3 decays in flight, 25 hadrons, 4 with no particle. Supported as a first look, as the slide says.
- The table has no row for the own matcher. Fine for now.

Slide 10, trigger. Counts supported and checked (3054, 2857, 1015, 412). "It finds less or the same" is a sound inference. "The rate is not measured" is correct and is the important line.

Slide 11, summary.
- "A muon path needs its L1 muon. Then it is 77%". Beyond the evidence. 77% is an upper bound, for any L1 tracker muon within 0.025, with a fixed L1, before any threshold, quality or isolation. Slide 10 words it correctly.
- "We can find muons without L1 and without private tracking". Supported for the stored hltGeneralTracks of the RelVal files. Whether these are the global tracks of his design (LST and mkFit on GPU) is not stated anywhere I read.
- "The time goes to matching, the standalone fit and GEM". True for the stand-ins.

Slide 12, backup samples. Supported [M, decks/.../assets/plotted_numbers.txt, from per_muon_overall.csv]. "With L1" is outside-in or inside-out. "No L1" is inside-out only. The footnote says so. This slide holds the fair message of slide 8 and it is in backup.

Slide 13, backup barrel. Supported [M, studies/io-match/2026-12-15-barrel-lowpt-hole/out/breakdown.txt]. Not checked, as stated.

Slide 14, backup timing. Supported [M, timing.json files].

Slide 15, backup L1 fixes. Checked by blind recomputation on record. I did not redo it.

Slide 16, definitions. Matches the code I read.

The two reader reports are of 14:42 and 14:44. Slides 9 and 11 were rendered again at 15:15, so the readers did not see the present text. The readers ran on claude-opus-5-5. The session ran on claude-fable-5-2.

## 2. Is the comparison with today's HLT fair
No. It is fair in one respect and unfair or mixed in nine. Everything that differs.

| | Today | New | Effect |
|---|---|---|---|
| L1 | as released, barrel bug in | none for the 82%, fixed L1 for the seeded rows | the barrel gain is mostly the bug [I, from slides 10 and 12] |
| Seeding | L1 tracker muon above 2 GeV | none | the point of the design |
| pT threshold | L1 seed above 2, L3 above 3 | track above 3 | small for efficiency above 3 GeV, large for time (155 against 50 ms at 2 and 3 GeV) |
| Rule for found | any L3 muon within dR 0.05 | own track by hit association | favours today. Against his 13 Dec decision of one rule |
| Stations asked | at least 1 [desk study, minMuonStations 1] | at least 2 DT or CSC | different objects |
| Operating point | 58% at 0.13 per event | 82% at 0.37 | efficiency compared at unequal background |
| Events, efficiency | same 3720 muons, odd events | same | fair. This holds up |
| Events, timing | every module forced on every event | every module on every event | fair per call. Today's menu runs it after filters, in 22 paths. The farm cost of today is unknown |
| Isolation | 217 ms forced, left out of the 114 | not timed, left out | both out. The gain claimed for the design is exactly here and is unmeasured |
| Global tracking | private tracking charged, 65 ms | global tracks read from the file, charged 0 | right by design, only if global tracking runs on every event anyway |
| Stand-ins | release code | release MuonIdProducer and offline standAloneMuons | 98 of the 136 ms is code the design will not use |
| GEM | built, 24 ms, used by the L3 muon ID | built, 24 ms, used by nothing | charged to both |
| Unpacking | not charged | not charged | 9.7 ms measured, sits outside both sums |
| Sample for time | 299 BsToMuMu | same | today's time scales with L1 muons per event, the new one with tracks. The ratio depends on the sample [I] |
| Machine | one free core, EPYC 7763 | same | fair between the two. Not the unit of the 30 ms |

What can be claimed today. At about equal candidates (0.15 against 0.13 per MinBias event) the new seeded chain with a fixed L1 finds 77% against 58%, and the share of the L1 fix in that is not measured. Without the seed, 5 more points for 2.5 times the candidates. A. Yagil decided on 15 Dec 14:47 not to rerun today's chain with the fixed L1. That is his call. It means the title of slide 8 cannot be read as a design gain.

## 3. Physics sense

Barrel at 3 to 4 GeV, 24% (97 of 402).
- Physical. 303 of 842 reach no station in simulation and 140 reach one [M, breakdown.txt]. A muon of 3 to 4 GeV loses 2 to 3 GeV before the first station and curls in the field [mem].
- So this is not a hole that matching can fix. Two stations cannot be had. The choice is to give the bin up or to define a one-station muon there. Not studied (slide 13 says so).

Endcap at 3 to 4 GeV, 94% (453 of 480).
- Physical. pT 3 to 4 GeV there is p 6 to 20 GeV. The muons reach all stations.
- This bin is also where the cost is. 660 of the 1015 candidates, 65%, are endcap 3 to 4 GeV [I from M, release_minbias_regions.txt, 159 plus 501]. A flat pT threshold is the wrong variable. The barrel gets almost nothing from 3 to 4 GeV and the endcap pays for it.

Candidates per MinBias event and how many are real.
- 0.37 per event, 1015 in 2750 events. Sound count.
- Real muons above 3 GeV, |eta| below 2.4, exist at 0.29 +- 0.04 per PU200 crossing, half of them prompt (probe-v14 README, 200 events, two files). The decay-in-flight half agrees with my rough estimate [mem]. The prompt half, 0.14, is about 3 times my estimate from heavy-flavour cross sections [mem]. Worth one look on the full v14 set.
- Consequence for the premise. "Muons are so rare" does not hold at 3 GeV. A real muon is there in one crossing of three or four. It holds above about 10 GeV (0.004 to 0.012 candidates per event).
- 13 of 45 real is 29%, with a 68% range of about 22 to 36%. So about 0.11 real and 0.26 other per event. The other 0.26 is what a cut can still remove.
- MinBias at PU200 is the zero-bias crossing. The HLT sees L1 accepts. Jet events have more tracks above 3 GeV and more punch-through. No number exists for candidates in ttbar or in L1-accepted events. The 0.37 is a floor [I].

The standalone step from two segments.
- It says the formula can give 1/pT to 11 to 23% when it is handed the right two segments of a prompt muon that also has a track. That is the best case, as its README says.
- It says nothing yet about the real case. Three reasons. The segments are picked with truth. The segments come only from chambers near a global track, so muons without a track, the job of the standalone muon, are not in the test [README]. The formula uses phi of the direction minus phi of the position, which assumes the muon comes from the beam line [C, light-standalone/code/sa_pt.py]. A muon made beyond the tracker does not.
- The bias is up to minus 17% and grows with pT [M, out/sa_pt.csv]. Barrel 3 to 4 GeV has a pair in 29% of muons.
- The need is unmeasured. Tracking loses 71 of 7396 prompt muons, 1%. No displaced sample is in the record. His 14 Nov design gates the standalone muon on an L1 standalone muon with no track. Running it in every event is new on 15 Dec, and its input rate (unmatched segment pairs per event) is not counted.

0.06 ms against 50 ms.
- Plausible. About 70 tracks and 2400 track-segment pairs per event, simple arithmetic per pair, 25 ns per pair [M, light-match README, out/timing/r1 and r2/timing.json, 0.063 and 0.057].
- Not like for like. The 50 ms module steps each track through field and material to every chamber, GEM included, arbitrates shared segments and builds muon objects. The own module takes the track at the beam line, uses a table, DT and CSC only, and writes one bit mask per track [C, code/light-match/Muhlt/LightMatch/plugins/MuhltLightMatch.cc]. No muon object, no arbitration, track dxy taken as zero.
- So the 0.06 ms is the time of the matching arithmetic. The time of a usable muon producer is still to come. It should stay well below 1 ms [I].
- The physics comparison is not made. 3105 against 3054 muons is with 26 against 20 MinBias candidates in 50 events, and after tuning on the test half. Efficiency at equal candidates is unknown.

Do the conclusions hold if the samples are the wrong ones.
- BsToMuMu for efficiency. Right for low-pT prompt muons, which is the hard case. Wrong as the only sample. Above 10 GeV there are 437 muons. Muons inside jets, the b-tag use, are not tested. The other six signal samples exist only with the old cuts (slide 12).
- MinBias at PU200 for candidates. Right for the pileup floor. It is not the HLT input. See above.
- 299 events for timing. Enough for a mean to 2% (stat error 1.5 to 2.7 ms in table.csv). The weakness is the single sample and the unit. The filtered number of today's chain rests on 6 events.
- The qualitative conclusions hold. Local reconstruction is the floor, GEM is most of it, the stand-ins are slow, the endcap at low pT makes the candidates. The quantitative headline numbers (82 against 58, 136 against 114) do not carry to other samples.

## 4. Inherited choices

| Choice | Measurement | Recorded decision of A. Yagil | Verdict |
|---|---|---|---|
| 3 GeV threshold, flat in pT | none. No scan of efficiency and cost against threshold. Cost falls 3 times from 3 to 4 GeV [M, plotted_numbers.txt, 1.14 to 0.38] | yes. 14 Dec 16:30 "yes", 15 Dec 14:38 ">3 GeV", asked as 2 or 3 after 3 was already in the headline | decided, not measured. The choice of variable (pT, p, or a threshold per region) was never put to him |
| at least 2 DT or CSC stations | partly. 3 stations lose 14% (pull scan). 1 station not studied | none found | not justified |
| DT and CSC only, no GEM, no RPC in the match | none | 14 Dec 11:48 "good catch. remove GE1/2", because the menu builds no GE1/1 and GE2/1 segments. GE0 stays built and unused | GE0 and RPC use undecided and unmeasured |
| GEM segments in the time sum | 24 ms measured | none | open, listed as open in STATE.md line 454 |
| dR 0.025 to an L1 tracker muon | none shown for 15 Dec | yes, 14 Dec 16:24 | decided |
| dR 0.05 for the release muon | 0.025 gives the same (14 Dec) | yes, 13 Dec, as one rule for both paths | decided. Slide 8 departs from it |
| Pull cut, f = 0.99 | yes. Curve at f 1, 0.99, 0.98, blind recompute | yes, 15 Dec 13:48 "1. yes" | justified |
| 99.5% windows per pT bin | yes | yes, 15 Dec 12:42 to 13:02 | justified. f is defined relative to these windows, which are cut off at 50 cm |
| Regions 0.83 and 1.24, |eta| below 2.4, prompt within 1 cm | none | 13 and 14 Dec | decided |
| Tracks are hltGeneralTracks stored in the RelVal file | none. Their muon efficiency is 99% | none | not justified as "the global tracks of the design" |
| Isolation cone, dz window | none | 15 Dec 13:20, form only. No cone size | open |
| Standalone muon in every event | none | 15 Dec 12:12 "make our own SA and time that". His 14 Nov design gates it | open. Listed as open in STATE.md line 454 |
| Trigger muon near any L1 tracker muon within 0.025 | 76.8% | his rule is the muon that fired | stand-in for his rule, upper bound |
| Timing on BsToMuMu, free core | n/a | none | not justified for a budget number |

## 5. What is missing, and the shortest list that decides it
The question. Can the muon slice be done for everybody in every event well within the budget.
What exists. Unpacking 9.7 ms. DT and CSC hits and segments 13.5 ms. Own matching 0.06 ms. GEM 24 ms. Stand-in standalone 48 ms. All on one free core of an EPYC 7763, on BsToMuMu.
What is missing. A frozen object, its candidates in real HLT input, the two unbuilt pieces, and the unit.

Steps in order. Each is on the line he set (clean, fast, complete).
1. Freeze the own matcher and count it on the full MinBias and on signal it was not tuned on. Tables from even events, no further look at odd. Same efficiency, compare candidates, with the truth of each candidate from the v14 files. Decides whether the 0.06 ms matcher replaces the 50 ms one, and what the 0.26 non-muons per event are. The queued run does most of this.
2. In the same pass, give efficiency against candidates per region for three options. Threshold 3 or 4 GeV in the endcap. One or two stations in the barrel below 5 GeV. With and without the direction cut. Decides the object definition, for his choice. This is where 65% of the candidates and the 24% barrel bin are settled.
3. Time the whole light chain as one job on ttbar and MinBias as well as BsToMuMu. Unpacking, hits and segments, own matching, writing the muon objects, track and tower sums around each muon. With GEM and without. Decides the number without the standalone muon, and puts the GEM choice to him with its price.
4. Convert the unit once. One module that is in both setups (CSC segments is enough) timed on the loaded reference node, or taken from M. Tadel's per-module table. Decides whether 25 ms here is 25 ms of the budget or 50.
5. Standalone muon. Count the input first. Segment pairs not used by any matched track, per MinBias and ttbar event, formed without truth. Then time it. Decides whether it can run in every event or must be gated as in his 14 Nov design. Its efficiency needs a displaced sample, which needs his word.

Outside the time question and still open. The muon trigger rate, his warning of 15 Dec 12:09. No sample in the record can measure it.

## What holds up
- The counts. Every sum I made of a saved table equals the slide (2176, 3054, 3720, 363, 1015, 412, 37.5 ms, 113.7 and 136.2 ms).
- Same events and same muons for today and new on slides 8 and 9. Cuts derived on even events and counted on odd, for the windows and the pull cut. Blind recomputes on record for the new rows.
- The stored release muons equal a forced rerun in 300 of 300 events (two-chains README). So today's 58% is not lowered by path filters.
- General tracks are present in all 5500 MinBias events, 27 to 130 above 3 GeV [M, unseeded-io per_event.csv]. The denominator "per event" is sound.
- The pull cut is a real gain, 1.22 to 0.37 candidates at equal efficiency, and its reason (one window mixed p of 5 and 25 GeV) is understood and physical.
- The timing is stable to 2 to 4% between passes and samples for local reconstruction.
- The slides mark what is not checked, and slide 10 says that the rate is not measured.
- The READMEs of light-match and light-standalone state their own limits honestly. The overstatement is in STATE.md.

## Not done, and assumptions
- I did not recompute from ntuples and did not read all code. Other auditors do that.
- My estimates of real muons per crossing and of the range of low-pT barrel muons are from memory and marked.
- I did not check the "today" column of slide 5 against pre5, nor slide 15.
- I did not verify which tracking made the stored hltGeneralTracks.
- The v14 production and the direction-cut full run were not finished when I read (direction-cut/out/full.log is empty). The direction-cut pilot, 50 events, shows 20 to between 14 and 19 candidates, which is no evidence either way.
