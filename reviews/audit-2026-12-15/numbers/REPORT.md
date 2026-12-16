Time 15:34 PT, 15 Dec 2026 (clock read 15:33:32). Model claude-fable-5-2. Skill file how-ayagil-works SKILL.md, 19932 bytes, dated 15 Dec 08:08 (the "~g2" copy; the other copy has the same size and a 1980 date). Skills performance-comparison-method and code-and-jobs loaded.

# Numbers audit, 15 Dec 2026

Scope. Recompute the numbers of the 15 Dec session from the ntuples with my own code. Stage 1 was blind and was saved at 15:29:31 (out/STAGE1_DONE.txt) before I opened any README, STATE.md, deck or result table. Seen by accident in stage 1: the first two rows of recompute-blind/out/chosen_q_all.csv (even-event counts and the chosen quantiles of two cells), and the grouping function in timing/2026-12-15-two-chains/code/analyze.py while reading how the first event is taken out.

All code is in reviews/audit-2026-12-15/numbers/code, all tables in reviews/audit-2026-12-15/numbers/out, intermediates in /ceph/users/yagil/muhlt/audit-2026-12-15/numbers. Nothing existing was changed. Nothing committed.

## Bottom line
Every count and time I recomputed agrees with the saved tables, the READMEs, STATE.md and deck slides 6 to 11, most of them exactly. I found no wrong number. The problems are of another kind, worst first.

## Problems, worst first

1. The v14 production is dead and STATE.md says it is running. The runner log stops at 15:13:12. The logs of the 9 unfinished jobs (5 MinBias, 4 SingleMuPt1000) end at 15:16:06 with "A fatal system signal has occurred: external termination request". No runner process and no muhlt cmsRun were alive at 15:33. 91 of 150 files are complete, 0 of 55 MinBias. The 9 partial .root files open as valid files and hold fewer events, so any script that does not test the log for "RUN END rc=0" will use them silently. I do not know who stopped it.

2. The two "full" runs that STATE.md calls queued do not exist and will not start. studies/io-match/2026-12-15-direction-cut/out/full.log and 2026-12-15-light-match/out/full.log are empty (0 bytes), no out/full folder exists in either study, and no run_full.sh process is alive. So there is no direction-cut result on the large sample and no MinBias comparison for the light matching. The only numbers of both studies come from pilots with one MinBias file of 100 events.

3. The light matching is quoted as "3105 against 3054 muons at 0.06 ms against 50". The counts are right (item d). What it does not show: the same cleanliness. The only MinBias number is 26 against 20 candidates in 50 events, which says nothing either way. The README also states the formula "was adjusted three times while looking at the odd BsToMuMu events", so the odd half is no longer an untouched test for it. STATE.md 15:00 gives the 3105 without these two limits.

4. Timing errors are understated. The table gives the standalone muon as 48.1 +- 1.0 ms. The same release module on 300 BsToMuMu events in the earlier job (timing/2026-12-15-muon-localreco/out/sa-bs300-v2/timing.json) took 42.3 ms, which STATE.md also quotes ("42 ms"). That is 6 ms apart, six times the quoted error. The quoted errors are event-to-event only. The jobs ran at nice 19 with machine load 15 to 23 and two jobs at once. I could not check that the two standalone configurations are identical. If they are, run-to-run differences are about 10 to 15%, and "136 against 114" (a 19% difference) is close to that.

5. Cut values, one unstated choice and four values I cannot reproduce. The x cuts (Cs) of cuts_T_f0.99_all.csv reproduce in all 120 cells to 3e-6, but only when own segments with an undefined pull (-999, DT segments without a phi view) are left out of the quantile. With them in, 15 DT cells change, some to 999 (out/a_cuts_check.txt against out/a_cuts_check_dropundef_x.txt). DEFINITIONS.md does not state that they are left out. The y cuts (Ct) reproduce in 116 of 120 cells. In four cells mine differ by 19 to 23% in either direction (4-5 barrel MB1 7.97 theirs, 6.45 mine. 4-5 overlap MB1 4.83, 3.72. 5-10 overlap MB1 5.00, 6.06. 10-200 endcap MB2 22.46, 25.11). Three variants of the rule did not explain it (out/a_cuts_check_ct_variant*.txt). All counts below use their table, so they are not affected. The choice of the quantile per cell (the working point f = 0.99) I did not re-derive.

6. Slides 9 and 10 compare two rows made with two different cut tables. "All muons" (3054, 1015) uses the table chosen for all tracks. "Near an L1 tracker muon" (2857, 412) uses the table chosen for seeded tracks. With one table for both the seeded row is 2858 and 419. No material difference (0.150 against 0.152 +- 0.007 per event), but the slide says "same events as slide 9" and does not say the cuts differ.

7. Version 14 stores segments beyond |dx| 50 cm. On v14 the pull count is 3054 only with the extra condition |dx| < 50 cm, which dir_scan.py and light_match.py apply. Without it v14 gives 3071 (barrel 3-4 GeV 105 in place of 97). DEFINITIONS.md has no such condition. On v13 it makes no difference. Any new v14 script must carry it or the numbers move.

8. Two-segment pT. The numbers are right (item e). What the README and STATE.md leave out: the formula is biased low by 3 to 17% above 5 GeV (barrel 30 to 60 GeV: bias -17%, spread 9%), and in the barrel at 3 to 4 GeV only 129 of 441 muons have a pair. For DT segments without a z view the code takes local y and dy/dz from the propagated tracker track, so "two segments alone" is not strictly true there.

9. Saved-record gaps. The python side of "the module and the python agree, 647 tracks" was not saved (light-match/out/count is empty). I recomputed it and it agrees.

## Item by item

a. Pull matching, odd BsToMuMu, prompt muons pT > 3, |eta| < 2.4, own track > 3 GeV, cut table T f = 0.99, at least 2 DT/CSC stations.
- Mine, v13: no seed 3054 of 3720. Barrel 965 of 1377, overlap 499 of 694, endcap 1590 of 1649. With an L1 tracker muon (dump variant c1) within dR 0.025, same table: 2858 (926, 460, 1472). With their seeded table: 2857.
- Per bin (3-4, 4-5, 5-10, 10-200 GeV), found of muons. Barrel 97/402, 213/278, 480/512, 175/185. Overlap 77/224, 110/135, 235/258, 77/77. Endcap 453/480, 340/349, 623/645, 174/175.
- Mine, v14 (45 complete files, same events): identical in every cell with |dx| < 50 cm. 3071 without it.
- Theirs: 3054 and 2857 (recompute-blind/out/table1.csv, table2.csv, STATE.md, slides 8 to 10). Agree exactly, every cell. The other six signal samples also agree exactly (table3.csv).
- Command: bash run_a.sh, then python3 code/a_tables.py /ceph/users/yagil/muhlt/audit-2026-12-15/numbers out. Files out/ab_muons_v13.csv, out/ab_muons_v14.csv, out/a_tables.txt, out/a_tagged.txt.
- Tested: the counting, the truth selection, the cells, the L1 cone, from the ntuple. Not tested: the choice of the working point, and see problem 5 for the cut values.

b. Release L3 muons (l3_pt > 3 within dR 0.05), same muons.
- Mine: 2176 of 3720. Barrel 336, overlap 421, endcap 1419. Per bin barrel 28, 73, 184, 51. Overlap 73, 100, 191, 57. Endcap 322, 317, 613, 167.
- Theirs: direction-cut/out/release_vs_new_bins.csv and slide 8 (58%, per-cell percentages). Agree exactly. All 24 percentages of slide 8 follow from these counts.
- File out/ab_muons_v13.csv.
- Slide 8 "in the barrel half of the muons do not reach 2 stations, and we lose half of the rest": mine, 188 of 402 reach 2 simulated stations, 97 found, all among those (out/x_extras.txt). Agrees.

c. Candidates per MinBias event, v13, 2750 odd events, pT > 3. Error is the standard error over events, the 16-84% bootstrap gives the same.
- No seed: 1015 objects, 0.369 +- 0.012. Theirs 0.369 (0.357 to 0.381). Agree.
- Seeded: 419, 0.152 +- 0.007 with the all-tracks table. 412, 0.150 +- 0.007 with their seeded table. Theirs 412, 0.150. Agree.
- Release L3: 363, 0.132 +- 0.008. Theirs 363, 0.13. Agree. Region split 44, 49, 270 and endcap 3-4 GeV 159 agree, so "501 of the 652 extra candidates are endcap 3-4 GeV" (660 - 159 of 1015 - 363) is right.
- Per cell the 12 no-seed counts agree with table2.csv exactly (out/c_minbias_cells_v13.csv). 2 of the 1015 are linked to a signal truth muon.
- Files out/c_minbias_v13.csv, out/a_tables.txt, out/x_extras.txt.
- Not recomputed: rows 3 and 4 of slide 9 (80.5% and 1.14, 82.8% and 1.22, objects 3135 and 3366). They are the K and R rows of table1.csv. Traced, not recomputed.

d. Formula-based light matching, v14 BsToMuMu, 45 files, 3720 odd muons. My own implementation of the formula and the counting.
- With their saved tables (out/pilot3/tables.npz): formula 3105, full propagation 3054, both 3024, lost 30, gained 81. Barrel 953 against 965, overlap 535 against 499, endcap 1617 against 1590. Theirs (README, pilot3/totals.csv): 3105, 3054, 3024, and 953, 535, 1617. Agree exactly.
- With my own fit of the tables on even events: 3103 (953, 533, 1617), both 3022. First bending coefficient mine over theirs, 16-84% within 0.1%. No material difference.
- All tracks on the 350 events of the timing job: 24527 tracks, 853932 pairs, 647 found. Their module log says the same three numbers. The ntuple has 37323 segments, the module log says 37224. Not followed up.
- Pilot MinBias, 50 odd events: formula 26, full 20, both 20. Agree.
- Module time 0.063 and 0.057 ms per event in the two timing.json files. Agree with "0.06".
- Command: bash run_d.sh. python3 code/d2_alltracks.py. Files out/run_d.log, out/d_by_truth_region.csv, out/d_by_bin_region.csv, out/d2_alltracks.txt.
- Tested: fit, application and counting in python. Not tested: the C++ module itself (I ran no cmsRun), beyond its logged totals.

e. Two-segment pT spread. My own implementation, 90 signal files of v14, tables on even events, numbers on odd.
- Mine equals out/sa_pt.csv in all 18 rows and all columns (muons, with pair, fraction, bias, spread, right charge). 12919 prompt muons, 10542 with 2 stations.
- Spread of 1/pT with my bootstrap error. Barrel 5-10 GeV 0.139 +- 0.006, 10-30 GeV 0.107 +- 0.006. Overlap 0.203 +- 0.022, 0.206 +- 0.022. Endcap 0.209 +- 0.011, 0.227 +- 0.011. README "11 to 14%, about 20%, 21 to 23%" agrees. Above 60 GeV 0.84 to 2.7, agrees with "does not measure pT".
- Command: bash run_e.sh. Files out/e_sa_pt_mine.csv, out/run_e.log.
- Details the header does not state were taken from their code (minimum 60 muons per fit cell, weights, outlier rounds), so this is a second implementation of the same recipe.

f. Timing sums, CPU ms per event, 299 events (first left out), mean of the two repeats, my own grouping by module name.
- New chain. Local reco 38.3. Matching pT > 3 49.9. Matching pT > 2 155.0. Standalone 48.1. Sum 136.2, with pT > 2 241.4.
- Today. Local reco 37.8. L2 2.3. L3 inside-out 64.2. L3 outside-in 0.9. Merge, fit, ID 8.6. Sum 113.7. Track isolation 217.2. Muon unpacking 9.7. Tracker local reco 158.7. Calorimeter 296.6. Clusters and PF 701.7. Calorimeter isolation 31.8.
- Theirs: out/groups.csv, table.txt, README, slide 6 (38, 65, 11, 114 and 38, 0, 98, 136, and 217). Agree to 0.01 ms in every group. Every module landed in the same group as theirs.
- Slide 7 (GEM 4.1 and 20.0, CSC 4.1 and 6.2, DT 0.1 and 3.0, RPC 0.1, sum 37.5) comes from the earlier job timing/2026-12-15-muon-localreco/out/bs300-r1 and r2. Mine from those files: GEM 4.1 and 19.9, CSC 4.1 and 6.2, DT 0.1 and 3.0, RPC 0.1, sum 37.5. Agree.
- Command: python3 code/f_timing.py out. Files out/f_groups.csv, out/f_modules.csv, out/f_timing.txt.
- Today's 114 leaves out muon unpacking (9.7), tracker local reco (159) and global tracking. The new chain reads the global tracks from the file. Both sides are treated alike, and the slide says global tracking is not included.

## Other numbers checked in stage 2
- v14 pilot, "13 of 45 MinBias candidates are real muons" (slide 9, STATE.md): mine 45 objects, 13 real muons, 3 decays to a muon, 25 hadrons or other, 4 without a particle. In-time pileup muons pT > 3: 31 and 27 in 100 events each, 0.29 per event, 17 and 11 within 1 cm. All agree (out/x_pilot_v14.txt). 100 events only.
- Slide 10 "the L1 match loses 5 of every 100 muons and removes more than half of the candidates": 82.1% to 76.8%, 1015 to 412. Agrees.
- Slide 11: all its numbers are those above.

## Quoted and not traced or not recomputed by me
- Slide 5: "5 muon paths and 17 others", "5 private track builders". Read from the menu code by them, no saved table.
- Slide 6: "we want 30 ms" is A. Yagil's own figure. "The menu does it only above 24 GeV", "2 of 299 events": the isolation filters ran on 2 events in timing.json, consistent. Not checked further.
- Two-chains README, the section with filters (4.1 ms, 201 ms, 515 ms, 147 ms, 6 passing events), "267 against 70 tracks per event", "45.7 and 47.3 ms (20 events)", "536 and 536". Saved in with_filters.csv, check_outputs and pilot files. Not recomputed.
- STATE.md: "0.448 per event at equal efficiency (3080 and 3071)" is in table1.csv (T f=1 and R). Not recomputed.
- STATE.md numbers from before 13:40 (unseeded 1.14 against 0.22 on 5500 events, 5913 against 5560, union counts, coord2 counts). Outside my items. minbias_objects_unseeded.csv holds the 1.14 and 0.216.
- Light-match README "50 ms" for the release matcher is the 49.9 of item f.

## Not done, and assumptions
- No cmsRun was started, so no timing was remeasured and the C++ light-match module was not run.
- The working-point choice per cell and the cut sets K, M, R were not re-derived.
- The L1 tracker muons were taken from the dump files /ceph/users/yagil/muhlt/l1test/out-patch/all (variant c1), as their code does. The dump itself was not checked. STATE.md records that events without any stub are missing from it.
- The file list is studies/io-match/2026-12-15-overall-eff-coord2/out/run-20261215-0853/file_list.txt (150 files of v13). For v14 the same list with the log test.
- My jobs ran with 8 single-thread processes at nice 19, each under 2 minutes. A __pycache__ folder was left in my code folder.
