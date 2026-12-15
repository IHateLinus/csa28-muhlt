# Critical review of the muhlt plan, 15 Dec 2026

Written 15 Dec 2026 12:20 PT by a fresh review agent (model claude-fable-5-2). Skill file how-ayagil-works SKILL.md 19932 bytes, dated 15 Dec 08:08. performance-comparison-method loaded.
Scope. The plan of 15 Dec (muon reconstruction for everything from muon hits and global tracks, independent of L1, our own light SA, trigger decision chooses later, 30 ms budget).
Nothing was run except short python on the saved tables. No file was edited except this one.
Labels. [M] measured from a saved table or log, by me today, with the file. [C] read from code. [I] inferred. [mem] from memory, not confirmed.
Every number of the new plan in STATE.md is marked NOT CHECKED there. I recomputed the ones I quote from the tables, and they agree.

## Bottom line
- The plan rests on "muons are so rare" (his words, 12:01). The one measurement made says the opposite for the object as now defined. 1.14 objects per MinBias event, in 65% of events, against 0.15 for the release.
- That number is a property of the cuts, which are 28 to 47 cm wide below 15 GeV. It says nothing yet about the method. No purity, no cut scan and no truth for pileup exist.
- The first timing is 37 to 38 ms for local reconstruction alone, above the 30 ms, before unpacking, matching and SA. It is not in the units of the budget.
- The trigger rate cannot be read from 5500 MinBias events. One event is about 5.6 kHz.
- None of this says the plan is wrong. It says three measurements must come before the SA is built. They are listed at the end, in order.

## Issues, ranked by how much they can change the decisions

### 1. The 1.14 objects per MinBias event are probably random track-segment matches in very wide windows. The premise "so rare" is untested
What is wrong or unknown.
- The "io" requirement is 2 or more DT/CSC stations with a segment inside a flat window. Below track pT 15 GeV the windows are dx 28 to 47 cm and dy 33 to 71 cm [M, studies/io-match/2026-12-14-seeded-io-postfix/out/cuts-for-recompute/cuts.csv, table "lo"]. Above 15 GeV they are 4 to 10 cm (table "hi"). CSC station 1 below 15 GeV is dx 30.7 cm, dy 38.2 cm.
- The windows are flat 99.5% quantiles over all muons below 15 GeV [C, studies/io-match/2026-12-14-overlap-outin/code/overlap.py, cuts(), lines 27 to 35]. Barrel muons of 3 GeV set the width. The same width is then applied at |eta| 2.2, where a track of pT 3 GeV has p about 14 GeV [I] and scatters far less.
- The L1 cone of 0.025 was the only thing keeping this small. Removing it exposes the windows.
Evidence [M, studies/io-match/2026-12-15-unseeded-io/out/run-20261215-1204/minbias/tracks.csv and per_event.csv, 55 files, 5500 events, script in the scratchpad, logic given at the end].
- Objects pT > 3. 6281, 1.142 per event. Reproduces out/minbias_objects_unseeded.csv.
- 3560 of 5500 events (65%) have at least one. 1717 events (31%) have two or more. Maximum 8.
- By |eta|. 0 to 0.83, 210. 0.83 to 1.24, 115. 1.24 to 1.6, 344. 1.6 to 2.0, 1283. 2.0 to 2.2, 1953. 2.2 to 2.4, 2005. 2.4 to 2.5, 371. So 83% lie in 1.6 to 2.4, and 371 lie beyond the |eta| 2.4 of the truth definition.
- By pT. 3 to 3.5, 2723. 3.5 to 4, 1442. 4 to 5, 1189. 5 to 7, 658. 7 to 10, 201. 10 to 20, 63. Above 20, 5.
- By stations. 2 stations 3704, 3 stations 1338, 4 stations 1239.
- Tracks above 3 GeV per event, 66.4. So 1.7% of all tracks above 3 GeV pass (6281 of 365323). 29335 tracks (8%) have at least one station inside the windows. That is 5.3 per event.
- Only 1188 of the 6281 are within 0.025 of an L1 tracker muon. 4672 are farther than 0.3 from any.
- Truth. 2 of 6281 are linked to a truth muon, and the truth list holds only muons of the signal interaction [C, studies/io-match/2026-12-14-minbias-fakes/README.md, "Truth content in the ntuple"]. Pileup muons, decays in flight and hadrons cannot be told apart.
- Release on MinBias, 0.151 objects above 3 GeV per event (166 of 1100 events) [M, studies/io-match/2026-12-14-overall-eff-release-fakes/README.md, not recomputed by me]. Seeded inside-out 0.216. Unseeded 1.142. That is 7.5 times the release.
- Real muons above 3 GeV per PU200 crossing are of order 0.03 to 0.1 [I, mem, from inclusive muon cross sections, not confirmed]. If so, above 90% of the 1.14 are not muons.
Why it matters. "Do all muons all the time for everything as they are so rare" holds only if the object is pure. As defined now, PF, MET, the b-tag soft muon and the stream would get about one false muon per event, mostly at |eta| above 1.6. The README of the study says the cuts "are loose at 3-5 GeV". STATE.md carries the 1.14 without that weight.
Cheapest test, all on the stored ntuples, no new jobs beyond a python pass.
- Random-match control. Match the tracks of event i to the segments of event i+1 (or mirror the segments in phi). If it also gives about 1 per event, the objects are combinatorial.
- Windows that scale with p. Cut on the residual divided by its expected width (propagation error plus scattering), per station, and scan it. Draw efficiency (BsToMuMu, per region and pT) against MinBias objects per event. Derive on half the events, test on the other half.
- Add the truth of every track (best tracking particle of any interaction, pdgId, production radius) to the next ntuple version. Then the objects split into real prompt, decay in flight, punch-through and random.

### 2. Time. Local reconstruction alone is at 37 to 38 ms, and the number is not comparable with the 30 ms or the 300 ms
Evidence [M, studies/timing/2026-12-15-muon-localreco/out/*/timing.json, code/summarize.py, EPYC 7763, 1 thread, 300 events each].
- Sum of the 7 modules, cpu per event. BsToMuMu 38.31 and 36.73 ms (two runs). ttbar 38.36 and 36.56 ms. Run to run spread about 4%.
- hltGemSegments 19.4 to 20.4 ms. hltCscSegments 6.0 to 6.4. hltCsc2DRecHits 3.9 to 4.2. hltGemRecHits 4.0 to 4.2. hltDt4DSegments 2.9 to 3.2. DT and RPC rechits about 0.1 each.
- Offline standalone muon on the same kind of events, 20 events only, standAloneMuons 47.0 ms per event [M, out/sa-pilot2-bs20/timing.json]. A pilot. The first event is included.
What is wrong or unknown.
- GEM segments are half of the time. hltGemSegments includes GE0 [C, hltGemSegments_cfi.py line 17, ge0_name GE0SegAlgoRU], so the missing-ME0 worry is covered. But the matching as defined uses only DT and CSC stations [C, overlap.py, ST]. So 24 of the 38 ms (GEM rechits and segments) buy nothing in the present design. Without GEM the sum is about 14 ms [I from M].
- The inputs are simulated digis [C, time_muon_localreco_cfg.py docstring]. Unpacking is not in the number. The desk study calls this the missing measurement.
- Not timed at all. The propagation of 66 tracks per event above 3 GeV to the stations and the matching. The SA of our own. Any isolation.
- Units. Today's 300 ms was read off a bar chart (plus or minus 50 ms) from 16 jobs times 16 streams on one EPYC 9654 with one L40, fully loaded [M, time budget PDF, page 3 footnote]. Ours is one job on a machine at load 13 to 18 of 256 cores. A loaded node gives a longer time per event per stream than a free core, and the two CPUs differ [I]. The sign and size of the net factor are not measured.
- What the 300 ms contains is not known per module (desk study, "What could not be established"). The comparison "30 against 300" therefore has no like-for-like baseline yet.
- The ttbar files are pre4 samples run in the pre5 release. Small, but it is a mixed condition and should be on the result.
Why it matters. His expectation is "much less" than 30 ms. The first number is above 30 ms before three further pieces are added. The plan survives if GEM segments are dropped, made regional or moved to GPU, and that is a design decision to take now, with the eta 1.6 to 2.4 purity of issue 1 in view, since GEM sits exactly there.
Cheapest test.
- In the same one-thread setup and on the same events, time the release HLTMuonsSequence module by module. That gives the ratio new to old in one unit, and it says what today's 300 ms is made of.
- Time the matching step on all tracks above 3 GeV (MuonIdProducer on hltGeneralTracks, or our own propagation), since it scales with tracks.
- Ask M. Tadel for the per-module table of the reference node ("Step 0" of the budget deck) and express our modules in it.
- Unpacking needs RAW with muon FEDs. Find out whether any Phase-2 sample has them. If none, say "not measurable now" on every timing slide.

### 3. Muon trigger rates. Nothing measured can speak to them, and "requires an L1 match" does not by itself set the rate
What is wrong or unknown.
- Sample size. 5500 MinBias events. One event is about 5.6 kHz of crossings [I, 31 MHz of filled crossings]. Above 20 GeV there are 5 objects, the same 5 in every path [M, minbias_objects_unseeded.csv]. Nothing below about 20 kHz can be seen. The release muon paths are 40 to 1100 Hz each (desk study, from arXiv:2211.03684).
- An L1 tracker muon exists in 91% of MinBias events, 2.63 per event [M, per_event.csv, n_l1tkc1, fixed L1 plus coord2, pT above 2, no quality cut]. A match to "an L1 muon" is nearly always available. The rate is set by L1 only if the HLT muon must match the L1 object that fired the seed, and has an HLT threshold at or above the L1 one.
- Our inside-out object is close to the L1 tracker muon itself (a track confirmed by muon-system signals). So the HLT gives little rejection beyond L1 [I]. That is fine for the 400 kHz stream, which rejects little by design. It is not fine for the standard paths, where the release gets from about 12 kHz [mem] at L1 to 1.1 kHz for IsoMu24. Isolation and the HLT pT resolution do that work, and neither is in our object yet.
- Low legs. The double and triple muon paths have legs at 3 to 8 GeV. Per MinBias event, objects above 5 GeV are 0.040 seeded and 0.169 unseeded [M]. A second or third leg taken from unseeded muons would multiply the rate of every multi-muon path. Any path that uses unseeded muons (soft-muon b-tag, muon plus jets, MET with or without muons) inherits issue 1.
- The record. STATE.md writes "[D] Muon trigger paths still require an L1 muon (my proposal, he agreed 'reco needed')". His quoted words are "aagree w reco needed" and "we need to be careful of the muon trigger rates". By his rule a short answer decides only what the question said. The L1-match rule for trigger paths reads as the session's proposal and should be put to him as a question.
Why it matters. His warning about HL-LHC muon rates is the one item with no measurement and no sample able to give one.
Cheapest test.
- Define the trigger muon on paper first. Which L1 object it must match, the threshold, the station and quality requirement, isolation. One paragraph, for his decision.
- Then count, on an L1-skimmed or far larger MinBias sample, the events passing each of the five release muon paths with our objects against the release decision on the same events. The RelVal files store the release HLT, so the release side is free.
- Before that, a size estimate. To see 1 kHz with 10 events needs about 55000 MinBias events [I]. That is a submission that needs his go.

### 4. Dropping the L1 seed does not fix the barrel low-pT hole. Its gain is in the endcap, where the false objects are
Evidence [M, studies/io-match/2026-12-15-overall-eff-coord2/out/run-20261215-0853/ana-l1tkc1/per_muon_overall.csv, prompt BsToMuMu truth pT above 3, 7396 muons, 45 files].
- Inside-out seeded 5560, unseeded 5913. Union seeded 5864, unseeded 6081. These reproduce the README of the unseeded study.
- Barrel 3 to 4 GeV, 842 muons. Seeded 132, unseeded 147, union unseeded 159. 443 of the 842 reach fewer than 2 stations in sim (studies/io-match/2026-12-15-barrel-lowpt-hole/out/breakdown.txt), so 2 stations cannot find them, with or without L1. 339 of 842 have at least 1 station inside the windows.
- Overlap 3 to 4 GeV, 427 muons. Seeded 86, unseeded 112.
- Endcap 3 to 4 GeV, 975 muons. Seeded 817, unseeded 915. Endcap 4 to 5, 594 to 644 of 654.
- ZMM, 1246 muons. Seeded 1171, unseeded 1213, union 1222 to 1227.
- Cost. The union gains 217 muons in 4501 signal events (0.05 per event) and adds 0.92 objects per MinBias event.
What it means. The low-pT barrel loss is the 2-station requirement plus range-out. One station recovers part of it and costs 5.3 objects per event with the present windows. So the plan needs his decision on the target. Either the barrel below about 4.5 GeV is given up, or a one-station muon with tight windows and other handles (calorimeter MIP, GEM or RPC hit, segment direction) is designed. The efficiency in the endcap and the false objects in the endcap are the same trade, so issue 1's scan decides both.
Cheapest test. In the scan of issue 1, add the one-station option per region. Report efficiency for muons that reach 1, 2 or more stations in sim, with the object count beside it.

### 5. The standalone muon has no measured job yet, and the existing one costs more than the whole budget
- With all tracks above 3 GeV matched, the tracking loss for prompt muons is 71 of 7396 BsToMuMu and 7 of 1246 ZMM [M, summary.txt, "track>3"]. An SA can add at most about 1% for prompt muons.
- Its real job is muons with no track, meaning displaced beyond the tracker. No displaced sample is in the study, and no number exists for how many SA objects MinBias gives.
- The offline standAloneMuons took 47 ms per event in a 20-event pilot [M]. Run on every event it would be 1.5 times the muon budget alone.
- The design slide of 14 Nov gates standalone reconstruction on L1 standalone muons with no track. "Independent of L1" for the SA removes that gate, and the cost of removing it is not known.
Why it matters. "Make our own SA and time that" is the next piece of work. Without a stated use and a sample for it, it can be timed but not judged.
Cheapest test. Before building, count from the stored tables the segments per event that are not used by any matched track, and how often two or more of them line up. That is the SA input rate. Fetch one displaced-muon sample (needs his word). Then decide whether the SA runs always or only on unmatched segments.

### 6. The efficiency numbers are sound as counts, but they are not yet a working point
- Efficiency and object count are quoted at one untuned cut set, with no curve. By the comparison rules, two methods are compared at equal background. Seeded against unseeded differ by 5 times in objects.
- The windows were derived as quantiles on signal muons and are tested on the same kind of sample. I did not check whether the files overlap. A split by event halves is the rule.
- All efficiencies are flags of the one track linked to the truth muon. Duplicates and the choice among several tracks in a window are outside the number.
- The 99% tracking efficiency is for the general tracks of this release. The plan's global tracks (LST and mkFit on GPU) are another collection.
Cheapest test. The scan of issue 1 with split halves covers the first two. The others are caveats to write on the result.

### 7. What the false muons do downstream is unmeasured
- PF, MET, b-tag and the stream are named as users. None was looked at.
- The stream keeps the hard collision only, with the PV from the trigger object. A dz cut to that vertex would remove most pileup tracks before matching, and it also cuts the number of propagated tracks, so time. This is unmeasured and cheap.
Cheapest test. In the stored tables add the track dz to the leading vertex (if the ntuple has it) and recount the 1.14.

## Order of work that catches a wrong turn early
1. Random-match control and the p-scaled window scan on the stored ntuples, with split halves and the one-station option. Hours, no jobs. Settles issues 1, 4, 6 and whether GEM is needed.
2. Timing of the release muon sequence and of the matching step in the same setup. A few one-thread jobs. Settles the units of issue 2.
3. The paper definition of the trigger muon, for his decision. Then the size of the MinBias sample for rates, for his go.
4. Ntuple with truth for every track and dz to the vertex.
5. Only then the SA, with its use and sample named.

## What is sound
- The counts. Every number I recomputed from the tables agrees with the README and STATE (5560, 5913, 5864, 6081 of 7396, 6281 objects, 1.142, 0.216, the barrel table).
- The seeded counts of the new extraction reproduce the earlier run exactly (286, 1188, 1272), so the one-line code change is clean [C, extract_unseeded.py, sel].
- The truth definition (prompt, r below 1 cm, |eta| below 2.4, tracking loss in the denominator) is stated and applied the same way to all paths.
- The earlier chain (L1 barrel fix, coord2, part 3 and part 4) has blind recomputes on record. I did not redo them.
- The timing is stable. Two samples and two runs agree within 4%, and cpu time is used, so the slow file reads do not enter.
- Matching all tracks above 3 GeV is affordable in principle. 66 tracks per event is a small input.
- The README of the unseeded study states its own caveats (cuts loose, truth not usable). The gap is that STATE.md and the decision line carry the number without them.

## Not done, and assumptions
- I did not run the random-match control. It needs the segment tables of the ntuples.
- The real-muon rate per crossing, the L1 single-muon rate of 12 kHz and the loaded-node factor are from memory or inferred. They are marked.
- I did not open the decks, and did not check the release-fakes numbers beyond its README.
- I did not check whether timing outputs are all pushed. git status shows code/run_sa.sh, code/time_sa_cfg.py and out/bs300-r1/ untracked, so the SA pilot is not yet in the record.
- Script logic for my recounts. pandas on tracks.csv with pt > 3 and io == 1, grouped by |eta|, pT, nst, event. On per_muon_overall.csv with tp_pt > 3, track pT > 3, flags io, nst >= 1, in_l1tkc1_c025, B, grouped by region and ptbin.
