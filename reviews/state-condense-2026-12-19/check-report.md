# Check of the STATE condensation, 19 Dec 2026

Time 19 Dec 2026 12:54 PT (date read). Model Claude Opus 5.5 (claude-opus-5-5). how-ayagil-works SKILL.md is 19932 bytes, file date 1 Jan 1980 (synced copy).

Files read in full: STATE-history.md (old lines below count without its header line, the same numbering as the current STATE.md, which is identical to it), STATE-draft.md, linemap.md, DESIGN.md (working copy, which has an uncommitted 19 Dec edit), ~/csa28/muhlt/CLAUDE.md, SUMMARY-2026-12-18-morning.md. Also read: the live page (to test draft lines 11 and 112), the 17 Dec displaced-track README, git status, ps of user yagil.

Mechanical checks.
- Every non-blank old line has exactly one row in linemap.md. No line is missing and no row is extra.
- Every quoted phrase in the draft was searched in the old file. All of his quoted phrases appear verbatim, with two exceptions noted below (draft line 12 and draft line 23).

## 1. Lost

1.1 Old line 127. "The central displaced file has the older cut-based track selection of CMSSW_20_0_0_patch2, so its track and release counts do not test our release." Linemap calls it a finished correction. It is a do-not-use item. Open item 7 (displaced tracks at pileup 200) is exactly where a fresh session would reach for a central displaced sample with pileup. Add it to "Do not quote", or to Open item 7.

1.2 Old line 598. His words "and you generalize it to ALL such projects and agents" about the compare hook. Draft line 25 keeps only "not installed, he installs it". Add his words to Open item 10.

1.3 Old line 454. The general live page generator "Not committed to the csa28-exchange repo (a shared repo; commit only on his word)". Draft line 112 keeps the path and drops the restriction. Add "commit only on his word".

1.4 Old lines 458 and 459. GE1/1 and GE2/1 build no segments in HLT_75e33 (enableGE12 default False), and his words "good catch. remove GE1/2". Old lines 581 (4) and 614 give the GEM segment cost, 19.5 to 23 ms, unused by our matching. Linemap row 459 says "study-specific". They are the starting facts for the GEM item, which is first in his order. Add one line to Open item 2 pointing to old lines 458, 459, 581, 614.

1.5 Old line 581, choices (2) and (3). Today's isolation around every muon or only after a muon above 24 GeV, and the standalone muon in every event or not. Linemap says they "wait with timing". Draft Open item 2 says only "timing". Name them in Open item 2, or point to old line 581.

1.6 Old line 596 and old line 588. The direction cut. His 14:51 decision named it as part of the main line ("clean (direction cut)"). Its working point was never decided, and DESIGN.md does not mention it. Linemap row 596 says "see the unsure list", and no unsure list exists (rows 165, 565 and 596 all point to it). A fresh session cannot tell whether the direction cut is dropped or pending. Add it to Open, or to "Replaced" with what replaced it, once he says which. Also write the missing unsure list or remove the three references.

1.7 Old line 60. The line says "Points of the checker to keep" and lists three. The draft keeps only the third (0.14 L1 standalone muons, Open item 6). Lost are (a) most of the displaced gap to offline is the price of three stations in pass 2 (65 +- 10 with two stations, 257 with three), and (b) many MinBias candidates called real sit on a true muon below 5 GeV, so "not real" understates wrong high pT. Keep both, (a) beside the displaced table, (b) in Open item 1.

1.8 Old line 57 and old line 497. The Kalman check warned "MinBias pileup repeats between events", and the 14 Dec study found pileup reused in blocks across MinBias events. Draft Open item 1 (MinBias candidates repeat at the same eta and phi in different events) says "Not looked into". The likely cause is already in the old file. Add the pointer to Open item 1. The same old line 57 warning "the fit follows our start muon by muon (slope 0.5, offline 0.3)" was never closed and is also lost.

1.9 Old line 52. Warning of the displaced check, "ours has a 12.5 ns cut and offline none". It qualifies the ours-against-offline comparison in DESIGN.md. Not in the draft, not in DESIGN.md. Add it beside the displaced table or to the lessons.

1.10 Old lines 426, 438, 612. Publishing works from a copy in the work area, because the publish tool reads only the working folder (~/csa28/muhlt), while the repo is ~/csa28/exchange/muhlt. The draft does not say this. A fresh session that publishes slides needs it. Add one line to "Where files are" or Lessons.

1.11 Old line 85 (his 17 Dec 17:04 spec) and old line 92 ("IP is a separate matter"). ID and isolation stay two outputs and the path decides. The isolation definition of the 0.25 cut (cone 0.3, tracks pT > 0.8 GeV, |dz0| < 0.05 cm, old line 35) is given in the old file. In DESIGN.md both sit only in the section headed "NOT CHECKED, first passes, replaced by the section above" (DESIGN lines 77 and 80). Draft line 8 says the cut is "in DESIGN.md". A fresh session may read the definition as replaced. Put the definition and the "three separate outputs" rule into the draft or into the current DESIGN.md section.

1.12 Old line 370. His words 13 Dec 12:04 PT "record all issues found and put on one slide each. we will repeort all results together." Draft Open item 13 says only "Whether they go to the GMT or L1 developers is his word". His words already say they will be reported together, so the open part is when and to whom. Quote his words in Open item 13.

1.13 Old line 497. "out/pileup_reuse 75 MB NOT pushed, his call." Never closed. Small. Either list it or say in the linemap why it no longer matters.

History-only rows sampled. I read every history-only row about decisions, open items and lessons. Apart from the rows named above (127, 454, 459, 497, 581, 596, and the "unsure list" rows 165, 565, 596), the stated reasons hold in the old text. Two reasons are imprecise but harmless. Row 61, offline with pileup 200 was deferred by "no jobs. lets discuss the basics first", which is a pause, not a decision against it. Rows 332 and 337, the barrel L1 tracker muon loss was closed by the barrel L1 stub bug (old line 501), not by the reset.

## 2. Weakened or different

2.1 Draft line 35, old lines 106 and 113. Old decision "chi2 cut 20 in the barrel for pairs below 10 GeV, overlap and endcap stay at 10". The draft drops "overlap and endcap stay at 10". Restore it. See also 4.2 on whether it still applies.

2.2 Draft line 56, old line 588. The old decision reads "Follow the main line without asking at each step", and "Large submissions, deletes and choices that change a result still need his word". The draft has only "Follow the main line. No side studies." Restore "without asking at each step" and the exception, or the line reads narrower than he set it.

2.3 Draft line 39, old line 170. The old decision set "Inside-out station windows per track-pT bin 3-4, 4-5, 5-10, 10-200, >200 GeV, 99.5% of true prompt muons per station". The draft generalizes it to "Cuts are set per track-pT bin". The windows were later replaced by the pull cut (old line 565), then by our own matching and the z table (DESIGN item 1). His quoted words support a general principle, but the draft states it as a rule he did not word that way. Say "his principle, first applied to the inside-out windows" and leave the general form to his word.

2.4 Draft line 46, old line 567 against old line 121 (1). "A trigger path's HLT muon must match the L1 muon that fired it" is narrowed for dimuon triggers by his 16 Dec 13:10 "yes to all", item 1 (L1 on one muon only), which DESIGN item 3 records. Add the dimuon exception to draft line 46, so the two lines do not appear to conflict.

2.5 Draft line 51, old line 129. "16 Dec 17:30 PT" is the time the session recorded it. The old line says "his message of the afternoon". Write "16 Dec afternoon, recorded 17:30 PT".

2.6 Draft line 61, old line 521. "no to more sim hits" decided "no sim hits for all particles". The draft drops what the sim hits were for. Add "for all particles".

2.7 Draft line 38, old line 462. His "note that we need in mid-range the W/Z leptons.. so need to go to abot 40 GeV" was read as "medium range must be at max efficiency for W/Z leptons". The draft gives the quote without the meaning. Add the reading.

Dates, times and questions answered. All other dated decisions in the draft match the old file in date, time and question answered.

## 3. Added

3.1 Draft line 12. "do and condense" is not in the old file. It matches his message as relayed to me and the 12:42 time in the history header. Fine, but it cannot be checked from the files.

3.2 Draft line 11 and draft line 112. The v5 live page entry (12:39 PT), "edited directly", the img/2026-12-19-v5 files and "spec.json is behind" are not in the old file. I checked the live page. It has the v5 entry stamped 12:39 PT and the img/2026-12-19-v5 files, and spec.json was last changed 18 Dec 00:01. The statements are true, they are just not from the old file.

3.3 Draft line 13. "Nothing runs." The old file last says so at 12:27 (old line 42). It is true now, ps shows no muhlt job of user yagil.

3.4 Draft line 31. "the frozen prompt design". DESIGN.md does not record his "freeze for now" (old line 76), and that freeze was for the step before combining. Drop "frozen" or quote his words with "for now".

3.5 Draft line 91. "Broken three times on 19 Dec." The old file records two incidents (old line 38, three status lines and the first "Last updated", and old line 43, the live page stamp). Write "twice, five stamps".

No other statement of the draft lacks support in the old file, DESIGN.md or CLAUDE.md.

## 4. Wrong status

4.1 Draft line 50. "do 1 & 2. hold off slides." is listed as in force. "hold off slides" was ended by his request for slides at 10:46 PT the same day (old line 66), as the linemap itself says. Cut "hold off slides" from the quote, or mark it as ended.

4.2 Draft line 35. The chi2 20 decision was for the 16 Dec light standalone. That standalone was left out of the trigger (old line 121 (3)) and a new standalone with the beam spot came on 17 Dec (old line 63, DESIGN item 2). The old file does not say whether the chi2 20 cut applies to the 17 Dec standalone. Listing it as in force may be wrong. Mark it "status for the 17 Dec standalone not recorded" and ask him.

4.3 Draft line 48. "No new track reco. just usage of general tracks." is listed as in force without exception. The displaced tracker track (DESIGN item 4, his 17 Dec "4. i would add it when found but not require it", old line 73) runs the offline displaced outside-in tracking step (studies/io-match/2026-12-17-displaced-track/README, line 3). Add "the displaced path's tracker track is the exception he approved 17 Dec". In the same way his 12 Dec "no global fits" (old line 316) was ended by the Kalman pass.

4.4 Draft line 85. "Any comparison of new against today from 15 Dec before the audit." Comparisons made after the audit on 15 Dec (old lines 597, 616, 618, the final table of old lines 9 to 14, the results deck) use the old two-station rule and the L1 threshold mismatch found 17 Dec (old line 51). They are superseded by DESIGN.md. As worded, the line suggests the post-audit 15 Dec numbers may be quoted. Write "Any 15 Dec comparison of new against today. Superseded by DESIGN.md."

4.5 Draft line 83. The withdrawn two-path time comparison also has BsToMuMu 119 against 47 ms (old line 614). Add it beside 84 against 44.

4.6 Draft line 107. "CMSSW module studies/timing/2026-12-16-module-v3." Module v3 holds the 16 Dec matching (new z table, station rule, 12.5 ns, old line 124). None of the 17 Dec design (standalone start, displaced path, chi2 cut, duplicates, rule B) is in it, as far as the old file records. Say so, so a fresh session does not time it as the design.

## 5. Unclear

5.1 Draft line 23. "still to do" is in quotes, which reads as his words. It is the session's text in old line 107. Drop the quotes.

5.2 Draft line 62. "The three empty logs are left in place." Name them. They are the three copy logs with spaces in their names from the failed first ttbar copy (old line 90), under /ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5/logs/.

5.3 Draft line 17. "Timing waits until the missing parts are settled." Old line 58 defines them as fit, ID and isolation. Fit, ID and prompt isolation are now settled, so a fresh session cannot tell what still blocks timing. Name the parts and say which remain, or point to his order (GEM first).

5.4 Draft line 69. "'not checked' stays next to every unchecked number." The 19 Dec slides v3 and v4 printed unchecked numbers grey instead (old line 37). Since v5 is all checked it does not matter now, but the line and the practice differ. Say which holds.

5.5 DESIGN.md line 1 still reads "as of 17 Dec 2026 17:10 PT (rule B)" although it now carries 19 Dec decisions. A fresh session sent to DESIGN.md by draft line 5 may take it as two days old.

5.6 Draft line 3 has no time on the "Last updated" stamp.

5.7 Draft line 104. No fresh reader of v4 or v5 is recorded, only of v3. Not a loss from the old file, but a fresh session may think v5 was read.

## Before the draft replaces STATE.md

- DESIGN.md has an uncommitted 19 Dec edit, and STATE-history.md and inputs-from-ayagil/ are untracked (git status). The draft depends on all three ("the history file available for detail"). A checker reads only what is in the repo. They need to be committed and pushed together with the new STATE.md.
