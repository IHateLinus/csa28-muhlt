# muhlt STATE

Last updated 20 Dec 2026 09:12 PT.

muhlt is A. Yagil's redesign of the CMS HLT muon reconstruction after Run 3. The current design and its numbers are in DESIGN.md. The session rules are in ~/csa28/muhlt/CLAUDE.md. The full STATE as it stood on 19 Dec 12:42 PT is in STATE-history.md, unchanged. A new session starts here.

## Where things stand, 19 Dec 2026
- His words, read 12:02 PT, ".25 for W/Z muons / agree w recomendations in 2. / 3. OK" set the isolation cut and the pileup rule (both in DESIGN.md) and the fixes of the v2 slides.
- Then slides v3 and v4, two blind checks (reviews/check-grey-2026-12-19, reviews/check-grey2-2026-12-19) and isolation with impact parameter together (studies/iso/2026-12-19-iso-ip).
- Current slides decks/muhlt-design-2026-12-19-v5-draft, 5 slides, built 12:39 PT. Every number on them is checked blind and printed black. It is a draft he has not accepted.
- The live page has the v4 entry (12:27 PT) and the v5 entry (12:39 PT).
- His words, 12:42 PT, "do and condense" started this split of STATE.md.
- Read 12:53 and 12:54 PT, calorimeter isolation decided (below) and "check hotspots" done (Open 1).
- Nothing runs.

## His decisions of 19 Dec 13:4x PT (message read 13:47 PT), answering the session summary of 13:44 PT
His words, "1. yes for now. / 3. store iso for all muons / 4.take the logs out / 2. y / measure cal iso. can use PF as it will be run after the muon path. / do GEM etc."
- 1, slides v5. Accepted for now.
- 3, timing choice. Isolation is computed and stored for every muon. The other timing choice (standalone muon in every event, 48 ms) is still open.
- 4. Take the two big logs (Open 12) out of the git history, with a force push. Copies kept in /ceph/users/yagil/muhlt/pushed-by-mistake-2026-12-14-l1-fix-misses (13:49 PT). Removing them from the repo needs his delete allow file.
- 2. Fix the MinBias hot spots (Open 1) by asking that the standalone pT agrees with the tracker track pT. Form and cut not yet set.
- Calorimeter isolation uses HLT PF, which runs after the muon path. This replaces towers and TOCLUS of 12:53 PT. My reading, his to correct, neutral PF candidates (photons, neutral hadrons) in cone 0.3 with a pileup correction, added to the track isolation.
- Then GEM and the rest of the DESIGN.md order.
- 19 Dec, read 14:23 PT, "c", answering the hot-spot options of 14:13 PT. Option C, track pT used when a track is found, and a tracker track required at |eta| >= 1.5. Measured above 10 GeV only: gun 2590 of 2806 kept, MinBias 39 to 13 candidates (NOT CHECKED, studies/io-match/2026-12-19-hotspots/out/ptagree.log). In DESIGN.md item 4. The displaced and combined tables of DESIGN.md are from before it and need a rerun. The PF production (105 jobs) has no go yet.
- 19 Dec, read 16:37 PT, "ok", answering "Can I start the production of 150 one-thread jobs over the five samples (about 3 CPU hours), at most 40 at a time?". Go line in messages/to-cc/go-pf-calo-iso-v1.txt. Started 16:38 PT into /ceph/users/yagil/muhlt/pf-calo-iso-v1/<sample>/ (one NanoAOD table file and one log per RAW file, run_all.sh runs 40 in parallel). The rerun of release HLT PF with aging 1000 (as the samples) reproduces stored rho, PF MET and sum Et exactly in 10 ZMM events, and the release iso decisions 152 of 152 in the pilot (studies/iso/2026-12-19-pf-calo-iso/out/check_*.log). Note, the probe-v15 ntuples were made without aging, which should not matter for tracks (not checked).

## 20 Dec 2026
- PF calo iso production pf-calo-iso-v1 finished, 150 of 150 jobs, no failed log (seen 20 Dec 09:06 PT). First analysis committed 19 Dec 16:56 PT (studies/iso/2026-12-19-pf-calo-iso, out/ana.log), NOT CHECKED. At equal W/Z efficiency (85.7%, matched odd muons) the release track plus calo iso passes 0 to 3% of fakes and pileup muons, ours with PF neutrals (3 GeV, rho) 19 to 38%, track only 37 to 66%. Shown to him 20 Dec 09:07 PT.
- His words, 20 Dec 09:08 PT or later, "launch agent to look t 1", answering "check the release calo definition and why it does so well". Agent launched 09:11 PT, read only, report to ~/csa28/muhlt/reviews/release-calo-iso-2026-12-20/REPORT.md.
- Agent report 09:16 PT (reviews/release-calo-iso-2026-12-20, NOT CHECKED). The release calo decision is read correctly. Its strong rejection comes from pT, since the release sums have no pileup correction, threshold or veto and are cut on sum over pT, so muons below about 10 GeV fail almost always. In the menu it only acts above 24 GeV. In the same pT bins the release has no clear advantage. Open for him, how to compare (above 24 GeV as in the path, or in pT bins).
- His words, read about 09:20 PT, "B. compare where we can", answering "A. above 24 GeV only, or B. in pT bins over the full range with equal W/Z efficiency in each bin". Done in studies/iso/2026-12-19-pf-calo-iso/code/ana_bins.py, out/ana_bins.log, out/bins_odd.csv, NOT CHECKED. Bins 0, 5, 10, 24, 40, 200 GeV, equal W/Z efficiency per bin where a bin has at least 20 even W/Z muons (my threshold), that is 10 to 200 GeV only. Shown to him 20 Dec about 10:02 PT.
- His words, 20 Dec about 10:08 PT, "rerun", answering the offer to rerun the displaced and combined tables with option C. Done 10:10 to 10:22 PT, studies/io-match/2026-12-20-option-c, DESIGN.md updated, NOT CHECKED. Gun with L1 66.4 to 63.9%, without L1 91.7 to 85.9%, the loss at |eta| >= 1.5. Prompt rule B, one BsToMuMu muon lost. MinBias 28, 16, 1, 1 to 27, 15, 1, 1. My choice, his to change, Kalman pT > 3 kept and the muon pT also above 3. Slides v5 carry the numbers from before C.
- His words, 20 Dec about 10:25 PT, "yes to the >10GeV", answering "the track requirement at |eta| >= 1.5 could apply only above 10 GeV". And "careful w track pT it can differ a little..", read as no cut on the track pT (Kalman pT > 3 only). Rerun 10:27 PT (gun_c10.py, ruleb_c10.py), DESIGN.md updated, NOT CHECKED. Gun with L1 64.6%, without L1 88.1% (before C 66.4, 91.7). Prompt rule B and MinBias as before C.
- His words, same message, "Not sure I want isolation here", He clarified it is about displaced muons (below). Calorimeter isolation of prompt muons, kept or dropped, is still open.
- His words, about 10:28 PT, "In 'here' I meant for displaced muons". So "Not sure I want isolation here" is about isolation of displaced muons (DESIGN.md "Later"). Open, no decision yet.
- MENU. His words about 10:37 PT, "cant we put the path in, and then later add the GEM and standlone...", then "agree" (read 11:20 PT) to: first menu version without GEM and standalone, isolation = our track isolation only (release calorimeter isolation filters out), paths IsoMu24 and the dimuon paths first. Plan in studies/menu/2026-12-20-plan/PLAN.md (modules, checks, choices a to d). About 11:25 PT, "cant we remove tracking from muon path and just use general tracks?", yes, the muon paths only list the menu's general tracking (runs once per event), no muon tracking of their own (d). About 11:30 PT, "agree a-c": release filter L1 match dR 0.3, ID and impact parameter stored not cut, Mu17_Mu8 isolation 0.4 with our definition. Next, module 1 and check 1. His words about 11:40 PT, "we'll add back the standalone. note it. also the GEM. Note that too." Both come back in later menu versions (PLAN.md "Later versions"). Same message, question "for the isolation, can we use topclus instead of ticl?", answered 11:45 PT (release HGCAL isolation uses only HGCAL layer clusters, not TICL tracksters; TOCLUS is not in the release; a cone sum can read any cluster collection once TOCLUS exists as a module). His words about 11:45 PT, "the hgcal thread is working on it. will let you know when done". TOCLUS isolation waits for his word. Do not look at hgcal files.
- MENU v1 progress, studies/menu/2026-12-20-v1, build /ceph/users/yagil/muhlt/menu-v1. Module 1 MuhltPromptMuons (16 Dec module plus chi2 < 2.04 up to 200 GeV plus aligned candidates), check 1 at 12:02 PT identical to python (300 BsToMuMu 446 muons, 300 MinBias 49 muons, released L1 in both). Module 2 MuhltTrackIso (our definition, decision map for the release HLTMuonIsoFilter), check 1b at 12:08 PT identical (largest value difference 1e-6). His words about 12:09 PT, "1. A / 2. agree / skip pilot": menu jobs use the fixed L1 for release and ours (GMT with the barrel fix, L1 GT decisions remade from it), our three paths go in side by side under our own names next to the untouched release paths, and no pilot before check 2. Found 12:15 PT: the L1 seed filters and HLTMuonTrkL1TkMuFilter read the L1 GT (l1tGTAlgoBlockProducer, seeds pSingleTkMuon22 and pDoubleTkMuon15_7), so the GT must be rerun (L1P2GT step) with the fixed GMT tracker muons. The rerun with the released L1 must first reproduce the stored GT and HLT decisions. 12:20 PT: our L3 filters first passed nothing because Muon::numberOfMatchedStations() needs arbitration bits; module 1 now flags one matched segment per station (count equal to ours on 9 of 9 ZMM muons). menu_cfg.py works on 5 ZMM events. 12:34 PT: the samples were made with aging 1000 (known since 19 Dec, PF study), the menu job had left it out (rule broken, told him); menu_cfg now uses driver_l1p2gt_hlt_aging1000.py. 12:40 PT reproduction on 81 ZMM events with the stored L1: L1 seeds and the three release paths equal to the stored decisions in every event, HCAL rechits identical (out/repro-zmm-81-aging.txt). Time about 3.6 s per event, 3.8 GB, one thread.
- His words 12:35 PT "stop doing and lets discuss first. this isolation has to be a task that reads muons AND calorimeter info..", then 12:37 "am I wrong?". Answered: right, the release has three producers each reading the muon candidates and one calorimeter collection (ECAL and HCAL PF clusters, HGCAL hltMergeLayerClusters). Work stopped until we agree; check 2 not submitted. 12:42 he asked "is the iso task using 2 depths?" (answered: the release HGCAL isolation sums CE-E and CE-H, separate maps, filter cuts on the total). His words 12:44 PT "add such a producer": MuhltHgcalDepthIso (studies/menu/2026-12-20-v1/code/Muhlt/HgcalDepthIso), muon candidates plus one PFCluster collection per depth (TOPCLUS EM1, EM2, HAD1, HAD2), cone sums per depth and total, AssociationMap output as the release (read by HLTMuonGenericFilter), no cut, no pileup correction, cone values placeholders. Test 12:58 PT on the release ECAL PF clusters with the release ECAL cone: equal to the release ECAL isolation on 35 of 35 muons (out/check_depthiso.txt). His words about 13:03 PT, "hgcal will put the producer for topclus". Sent the hgcal session at 13:05 PT what we need: plugins incl. the hltHgcalRecHitTowers producer (not in the release menu), their cfi with depth settings, commit, in a place outside hgcal areas, path to us. Waiting for it.
- hgcal thread, message about 12:15 PT on his word: TOPCLUS clusters with depths are available (HGCalTowerPFClusterProducer, build /ceph/users/yagil/hgcal-pf/CMSSW_20_1_0_pre5, branch pf-topclus, commit 08112728f9d, products EM/HAD and EM1/EM2/HAD1/HAD2, record IHateLinus/csa28-hgcal results/pf-topclus-depth-products-2026-12-20). Not checked independently by them. Our TOPCLUS isolation can start when he says. Prompt-only numbers it should reproduce, studies/io-match/2026-12-20-prompt-only, NOT CHECKED (BsToMuMu 85.8%, Z 98.8%, MinBias fakes 193 = 7.0% per event, New all column).
- Two big logs out of the history (decision 4 of 19 Dec). His allow file delete-muhlt-big-logs written about 10:31 PT. Backup mirror of the repo before, /ceph/users/yagil/muhlt/repo-backup-before-filter-2026-12-20.git (10:32 PT). git filter-repo (installed in ~/.local/bin) removed lost.log and miss.log from all 374 commits and from the working folder, force pushed 10:34 PT. All commit ids changed. Copies stay in /ceph/users/yagil/muhlt/pushed-by-mistake-2026-12-14-l1-fix-misses (md5 equal to the removed files). GitHub may keep the old commits reachable by id until its own cleanup. Open 12 done.
- Earlier history of this item: the allow file was not there at 10:07 and 10:26 PT, his "! cp" line was inside a longer message and did not run. His step, cp ~/csa28/muhlt/biglogs.txt ~/csa28/guardrails-allow/delete-muhlt-big-logs.
- His words, same message, "tell me what I need to do for 2." (logs out of the history). Told him the allow file to write (20 Dec reply).

## Open
1. MinBias displaced candidates without L1 above 10 GeV (point 3 of reviews/check-grey2-2026-12-19). Looked at 19 Dec, NOT CHECKED, studies/io-match/2026-12-19-hotspots. 32 of 39 are soft in-time pileup muons (1 to 3 GeV, from pion and kaon decays) given 10 to 250 GeV by our standalone fit, nearly all at |eta| 1.5 to 2.4. They repeat because the same pileup collisions are mixed into several MinBias events (also seen 14 Dec, studies/io-match/2026-12-14-duplicates-pureuse, 500 MinBias events form 445 linked groups). So MinBias events are not independent. Open, what to do about the high pT given to these muons.
2. Next steps of the design, in his order (DESIGN.md "Later"). GEM as a separate item, then timing, then ID and isolation of displaced muons. Timing waits until the missing parts are settled (17 Dec, his words below). Missing parts then were fit, ID and isolation; prompt fit, ID and track isolation are now done, calorimeter isolation and displaced ID and isolation are not. Two timing choices of 15 Dec are still his. Isolation around every muon or only after a muon above 24 GeV. The standalone muon in every event or not (48 ms).
2b. GEM, starting facts. In HLT_75e33 GE1/1 and GE2/1 build no segments (enableGE12 default False). His words 14 Dec about 11:48 PT, "good catch. remove GE1/2". GEM segments cost 19.5 ms (15 Dec timing) to 23 ms (15 Dec two-path run), and our matching does not use them.
3. Not done, raised by reviews and never decided. Rates in Hz and CPU time (fresh reader of the v2 slides, 17 Dec 18:56). Muons found at equal fakes (handoff of 15 Dec 22:28). Trigger rate and the cost of the global tracking (reader of the results slides, 15 Dec 18:30).
4. Calorimeter isolation. His 15 Dec decisions (below) set towers, TOCLUS and a cheap PF-like subtraction. Defined 19 Dec (below). Nothing is measured. DESIGN.md has track isolation only.
5. Isolation of Upsilon muons was not run (DESIGN.md table).
6. MinBias has only 0.14 L1 standalone muons per event against 2.6 L1 tracker muons, not understood (checker, 17 Dec 09:23, reviews/check-three-stations-2026-12-17).
7. Displaced tracker tracks may be wrong at pileup 200. Raised 17 Dec 13:28 (studies/io-match/2026-12-17-displaced-track). The displaced numbers come from a gun without pileup. The central displaced file uses the track selection of CMSSW_20_0_0_patch2 and does not test our release (15 Dec 15:24). Ours has a 12.5 ns segment cut and offline has none (17 Dec checker).
8. Fakes of the station rule at high pT in a jet sample, still to do since 16 Dec 12:00.
9. In ttbar only mother 24 counts as prompt and mother 13 is left out. My choice of 17 Dec 23:31, his to change. His 17 Dec 18:54 answer had mother 13 within 1 cm counted as prompt for isolation.
10. The hook against unequal comparisons, code/compare-gate. Written and tested 15 Dec, not installed. He installs it. His words 15 Dec about 16:58 PT, "and you generalize it to ALL such projects and agents".
11. Known weakness of 15 Dec. The form of our matching formula was adjusted while looking at the odd BsToMuMu events, the test half. Possible bias up to about 30 muons (reviews/audit-2026-12-15/code/REPORT.md, finding 3). The z table was refitted on even events on 16 Dec. Whether that settles it is not recorded.
12. DONE 20 Dec 10:34 PT (see above). Two verbose logs of 62 and 70 MB were pushed by mistake (studies/io-seed/2026-12-14-l1-fix-misses/out/lost.log, miss.log). Taking them out of the history needs a force push and his word.
13. The L1 emulator issues (ISSUES.md, decks/l1-emulator-issues-2026-12-15-v6) were never sent outside. Whether they go to the GMT or L1 developers is his word. His words 13 Dec 12:04 PT, "we will repeort all results together".
14. The direction cut (15 Dec, studies/io-match/2026-12-15-direction-cut) has no decided working point and is not in DESIGN.md. Whether it is still part of the design is his word.
15. Points of the 17 Dec checkers to keep. Most of the displaced gap to offline is the price of three stations in pass 2 (65 +- 10 muons with two stations, 257 with three). Many MinBias candidates called real sit on a true muon below 5 GeV. The Kalman fit follows our start muon by muon (slope 0.5, offline 0.3).
16. out/pileup_reuse (75 MB) of studies/io-match/2026-12-14-duplicates-pureuse is not pushed, his call (14 Dec).

## His decisions in force
Design decisions are in DESIGN.md and are not repeated here. They include rule B (17 Dec 17:03, "B"), the station rule, the 12.5 ns window, the chi2/ndof cut, the displaced path, the prompt design ("freeze for now", 17 Dec before 13:10 PT), ID, isolation < 0.25, the pileup rule and the beam width in the dxy error.
DESIGN.md also holds the definition of the 0.25 isolation (cone 0.3, tracks above 0.8 GeV, |dz0| < 0.05 cm, over the muon pT) and the rule that ID, isolation and impact parameter are separate outputs and the path decides (17 Dec 17:04 PT).

Design decisions that DESIGN.md does not record.
- 16 Dec after 12:19 PT, ".95 is good". Cut scale 0.95 with the new z table (studies/io-match/2026-12-16-z-table, out/tables-scale0.95.npz).
- 16 Dec 12:13 PT or later, "agree w plan". Our standalone keeps chi2 cut 20 in the barrel for pairs below 10 GeV (his words 11:54 PT, "agree w 20 in barrel"), overlap and endcap stay at 10, and today's errors. Decided for the 16 Dec standalone. Whether it applies to the 17 Dec standalone is not recorded. Corrected errors and three starts are left out.
- 17 Dec before 12:56 PT, "3. agree", to "chi2 and isolation above 200 GeV". Above 200 GeV no chi2 cut and no isolation.
- 14 Dec about 14:15 PT, "on 4. in case we have a track of >200GeV and consistent muon hits, we pass it. These should be rare (need to check.."
- 14 Dec about 12:04 PT, "in general I see three regions. lowpT <10, med pT 10-200, high pT >200 (roughly of course) we will need to manage these individually." About 12:06, "note that we need in mid-range the W/Z leptons.. so need to go to abot 40 GeV". About 14:15, "on 3, from your table 10 seemed reasonable if not lower. It also seems a pT dependense below that is not silly as the spectrum drops exp and the bending is hard.." The medium-pT edge is 10 GeV.
- 15 Dec 12:42 to 13:02 PT, "this is bad. we already saw that we need diff treatment of 3-4, 4-5, 5-10, 10-200, >200". Inside-out station windows are set per track-pT bin 3-4, 4-5, 5-10, 10-200, above 200 GeV, at 99.5% of true prompt muons per station, from even events.
- 15 Dec, isolation. About 13:20 PT, "for isolation, tracks are trivial sum around the muon in the relevant cone and vertex con[straint]". About 13:24, "we can add calorimeter depos (ecal/hcal) from towers intersected..". About 13:26, "no HGCal clusters." About 13:27, "we'll use our TOCLUS", "forget TICL too". 13:48, "6. yes", TOCLUS is the HGCAL towers of his HLT design. About 13:25, "and even do a cheap PF-like subtraction", a direction with its form open.
- 19 Dec, calorimeter isolation. Read 12:53 PT, "for calorimetry iso, we sum towers in the same cone" (cone 0.3 of the track isolation). Read 12:54 PT, "yes to iso proposals", answering the proposals of 12:53. ECAL plus HCAL towers in the barrel, TOCLUS in the endcap, the muon's own deposit left out with a small inner veto cone. The threshold per tower and the pileup correction get values when it is measured. Not measured.
- 13 Dec about 09:58 PT, "2. yes". Truth muons are prompt only by default (production radius < 1 cm). Decays in flight are shown separately.
- 14 Dec about 13:38 PT, "decay in flight are 'real'muons but backgrounds to any physics wre do. so I would NOT add them as signal". Pileup muons count as background too.

What ours is and how it is compared.
- 15 Dec about 12:09 to 12:12 PT, "so we reset, we do muon reco independent of L1 seeding. but based on hits and tracks".
- 15 Dec 13:48 PT, "3. yes (but we reco all for other paths)". A trigger path's HLT muon must match the L1 muon that fired it. Exception, his "yes to all" of 16 Dec after 13:10 PT, dimuon triggers ask for the L1 match on one muon only.
- 15 Dec 17:14 PT, "ours as designed has two fold approach. ALL muons reco for all downdtream modules AND L1 match for trigger decision(s)". The comparison with the release shows both uses, each system as it is in its own path.
- 12 Dec 13:37 PT, "No new track reco. just usage of general tracks." He later approved one exception, the tracker track of displaced muons from the offline outside-in tracking (17 Dec, DESIGN.md). The 12 Dec "no global fits" was replaced by the Kalman pass for displaced muons (17 Dec, "do 1 & 2").
- 15 Dec 17:24 PT, "compare always w release #s". Every result table carries the release HLT numbers, same events and rules.
- 17 Dec before 08:20 PT, "do 1 & 2. hold off slides." The hold on slides ended before 10:46 PT the same day ("document the steps/reasoning and bottom line in 1-2 slides"). Item 1, the comparison with the release uses the release L1 threshold, 3.5 GeV. The 2 GeV design is shown separately with its fakes.
- 16 Dec afternoon (recorded 17:30 PT), "we should absolutely use the offline displaced as benchmark".
- 17 Dec before 08:55 PT, "use cone of 1 for displaced, wait with timing until we settle the missing oarts." Cone 1.0 to the true muon for displaced, ours and offline. Timing waits.
- 14 Dec about 14:15 PT, "Timing will be fast as we dont do anything fancy and our choices have it oin mind. I'd wait till we are done."

How to work.
- 15 Dec 14:51 PT, "stop running sideways!!", "there IS a direction", "you shoukd just folklow it". Follow the main line without asking at each step. No side studies. Large submissions, deletes and choices that change a result still need his word.
- 17 Dec before 12:51 PT, "do not go anywhere else. we finish design first. what else is there to discuss?" No new samples. His later "yes" of 17 Dec 18:05 PT allowed the ttbar sample.
- 17 Dec about 12:57 PT, "learn to stay focus and not scatter". One design item at a time, finished and shown before the next.
- 17 Dec before 13:40 PT, "no / these are diplaced / its expected... / I got confused". Few tracker tracks for displaced barrel muons are expected. The barrel check is dropped.
- 15 Dec 22:17 PT, "junk". Tracing the 3547 against 3549 barrel muons of the 15 Dec slide 12 is dropped and not to be proposed again.
- 14 Dec 17:30 PT, "no to more sim hits. seems like punch through is not a big deal". No sim hits for all particles.
- 17 Dec 18:54 PT, "yes to all", item 7. The three empty copy logs of the failed first ttbar copy are left in place.
- 15 Dec about 11:07 PT, "No. the main part of the deck is a complete review and redesign of how muons get used in CMS HLT. The bug fixes are incidental."
- 14 Dec about 16:24 PT, "indicate on slides that this is post bug fix and refer to backup for details."
- 15 Dec 10:40 PT, "20 and 23 is the same number. just say ~20 or whatever. do not nit pick. start each topic/slide with its topic and the bottom line message. all the details small print or packup slide referred to. add plot and or table to show the main point and justify it." About 11:00, "slide 20 is in the weeds. such go into backup."
- 15 Dec about 14:37 PT, "fix slides. speak like me and dont use silly graphics and styles. simple and clean". Plain decks, no boxes, no colors, his voice.
- 15 Dec 18:25 PT, "on slides, get a review and make sure text in plots is visible. its a constant weak point". Text in plots at least 24 px on the slide.
- 17 Dec before 11:06 PT, "please change representation. show N only in 1st column and %s in others." and "the column headers use weird language I dont get". Columns are named by the L1 muons used (Release HLT, New L1 tracker > 3.5 GeV, New L1 tracker > 2 GeV, New plus L1 standalone).
- 13 Dec 12:43 PT, "1. no". No status lines on slides. Every unchecked number is marked, with "not checked" next to it or printed grey with a note in the footer (19 Dec slides).
- 14 Dec about 14:02 PT, "this kinf of list is for the chat here, not the slides". Open lists go in the chat and in STATE.
- 14 Dec about 14:00 PT, "do not send me as a rule to look for something you can show me here".
- 14 Dec 08:01 PT, "always include in plots over/underflow bin/counts".
- 14 Dec about 07:53 PT, "I want to be able to see them as you report. most 1 click". The live page, newest first, republished with every report that has plots or slides.

Replaced, listed to avoid confusion.
- The isolation cut set on ttbar W muons (17 Dec 18:54) is replaced by < 0.25 from W/Z muons (19 Dec 12:02).
- Keeping L1 standalone muons without a track (17 Dec 10:34, "1. yes") is replaced by rule B.
- Leaving the standalone out of prompt muons (16 Dec 13:10, "yes to all", item 3) is replaced by the two prompt starts (17 Dec 10:17).
- No rerun of the release with the fixed L1 (15 Dec 14:47) is replaced by the rerun (15 Dec 17:37).
- The plots page of 13 Dec is replaced by the live page.

## Do not quote
- 84 against 44 ms (MinBias), 119 against 47 ms (BsToMuMu), or "half the time". Ours had no standalone muon, fit, ID or isolation and did not count global tracking. Withdrawn 15 Dec 22:27 PT. Slides 2, 7 and 14 of decks/muhlt-results-2026-12-15-v1-draft still carry it.
- 0.06 against 50 ms for the matching. Different work.
- Any comparison of new against today from 15 Dec (reviews/audit-2026-12-15). Not like with like.
- Ours without L1 or with the fixed L1 against the release with the released L1. Different L1.
- "Ours finds more muons than the release", and 2981 or 2975 against 2927. The release starts only from an L1 muon above 3.5 GeV, ours from 2 GeV (17 Dec 07:30).
- 1.14, 1.6 and 1.22 MinBias objects per event of 15 Dec. Properties of the wide windows.

## Lessons that still change how a session works
- Read the clock before every time stamp, also in short status lines and on the live page. Broken in two incidents on 19 Dec (five stamps).
- Publish an artifact from a copy in ~/csa28/muhlt or the scratch folder, the publish tool reads only the working folder.
- While a blind check runs no result goes on a command line. Write it to a file first. The 17 Dec three-station check was not fully blind because of this.
- A caveat in small print does not repair an unequal comparison. If two columns do different work, give no total and no headline.
- Inherited cuts must follow his recorded pT-bin and region decisions. Broken 15 Dec 12:44.
- MinBias events share pileup. Errors on fakes are about 1.2 times sqrt(N) (NOT CHECKED, 15 Dec). MinBias and signal estimates share pileup too.
- Check file sizes before every push. Large tables go gzipped. Agents' verbose logs go to /ceph, outside the study folder.
- Agent briefs forbid deletes, also from inside scripts, and kill or pkill.
- Slide numbers are written into each slide. Check decks in the real viewer. Artifact titles carry date and time.
- A per-bin table says whether it counts standalone muons or truth muons.

## Where files are
- Record repo ~/csa28/exchange/muhlt (IHateLinus/csa28-muhlt). Work area ~/csa28/muhlt.
- DESIGN.md, STATE-history.md, ISSUES.md, SUMMARY-2026-12-18-morning.md in the repo top folder.
- Slides decks/muhlt-design-2026-12-19-v5-draft (code/build.py, render/). v3 and v4 beside it. Reader report of v3 in decks/muhlt-design-2026-12-19-v3-draft/reader-report.md.
- Prompt and displaced combined, rule B, studies/io-match/2026-12-17-combined (code/ruleb.py, out/ruleb.csv). The 17 Dec design studies are the other studies/io-match/2026-12-17-* folders.
- ID and isolation studies/id/2026-12-18-bdt-ttbar, studies/iso/2026-12-18-track-iso-ttbar, studies/iso/2026-12-19-iso-cut-0.25, studies/iso/2026-12-19-iso-ip. Beam spot studies/id/2026-12-17-bdt-quality/beamspot.md.
- Matching tables studies/io-match/2026-12-16-z-table. CMSSW module studies/timing/2026-12-16-module-v3 (the 16 Dec matching only, not the 17 Dec design).
- Blind checks reviews/check-grey-2026-12-19, reviews/check-grey2-2026-12-19, reviews/check-id-iso-2026-12-18, reviews/check-final-2026-12-17. Audit reviews/audit-2026-12-15. Blind keys ~/csa28/muhlt/blind-keys.
- Ntuples /ceph/users/yagil/muhlt/probe-v15-prod-v1 (ttbar in RelValTTbar_14TeV). Displaced gun /ceph/users/yagil/muhlt/displaced-gun-50cm and displaced-kf.
- Blind check outputs /ceph/users/yagil/muhlt/blind-2026-12-19-grey and blind-2026-12-19-grey2.
- Samples /ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5. Release area /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5.
- Live page 'muhlt live', slug 8799bf4e-1ca0-4779-af78-658160b43fc9. Before 19 Dec it was made by code/pages/make_live.py from ~/csa28/muhlt/pages/live/spec.json (general generator ~/csa28/exchange/tools/make_live.py, not committed to the shared repo, commit only on his word). Since 19 Dec it is edited directly, with slide images as files of the page (img/2026-12-19-v4, img/2026-12-19-v5), so spec.json is behind. URL https://claude.ai/artifact/HkBd8YwgD3k5nHQ4iTr6JL.
- His design documents in inputs-from-ayagil/. Go files in messages/to-cc/. Compare hook code/compare-gate.
