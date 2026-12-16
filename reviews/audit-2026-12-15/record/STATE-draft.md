# muhlt STATE (DRAFT replacement, written by the record auditor, 15 Dec 2026 15:30 PT)

This is a draft for A. Yagil to cut. It replaces nothing until they say so. The present STATE.md (463 lines) would move to earlier/STATE-2026-12-15.md as the history. Every quote below was compared with the session transcripts. Times are the transcript times in PT.

## 1. Goal
A. Yagil is guiding a complete rethinking of how CMS does the HLT after Run 3. muhlt is the muon slice. The session does the coding.
- 15 Dec 11:06, "the main part of the deck is a complete review and redesign of how muons get used in CMS HLT. The bug fixes are incidental."
- 15 Dec 13:00, "I want you to internalize the overarching goal. not just the technical work. You do all the coding, but I try to guide a complete rethinking and redesign of how CMS does things, psot run3", "it wont work otherwise in run4".
- 15 Dec 14:47 to 14:51, "stop running sideways!!", "there IS a direction", "you shoukd just folklow it".
- Their context documents are in inputs-from-ayagil/ (HLT time budget 2026-11-15-v5, Muons at the HLT 2026-11-14-v5). The 30 ms for muons is "my thumb. I want to see what it is when we do it. I actuallyt expect much less.." (15 Dec 11:59).

## 2. Status at 15:16 PT, 15 Dec. EVERYTHING IS STOPPED
- 15:15, their words: "stupid", "wasting my time again", "stop", "just stop everything". The session then killed its own jobs.
- Nothing of muhlt runs. Probe v14 production stopped at 91 of 150 files: BsToMuMu 45, EtaB 10, Upsilon 10, W 10, ZMM 10, Zp 5, SingleMuPt1000 1 of 5, MinBias 0 of 55. Nine partial .root files (5 MinBias, 4 SingleMuPt1000) sit in /ceph/users/yagil/muhlt/probe-v14-prod-v1 and must not be read as good. A good file has "RUN END rc=0" in its log.
- The direction cut and the MinBias run of the light matching were queued behind the production and were killed with it. Neither has a result.
- Start nothing until A. Yagil says what resumes.

## 3. Live decisions (their words)
Design
1. No new track reconstruction, only the HLT general (global) tracks. 12 Dec 13:37, "No new track reco. just usage of general tracks." Cheap and fast, no global fits (12 Dec 15:43).
2. Muon reconstruction is independent of L1. 15 Dec 12:02, "can do all muons all the time for everything as they are so rare..". 12:08, "so we reset, we do muon reco independent of L1 seeding. but based on hits and tracks". 12:10, "my take is we do reco and decide which of these we trigger on".
3. A trigger path's HLT muon must match the L1 muon that fired it. 15 Dec 13:48, "3. yes (but we reco all for other paths)". Warning of 12:06, "we need to be careful of the muon trigger rates at HL-LHC..".
4. Our own standalone muon. 15 Dec 12:09, "make our own SA and time that". 12:13, "ok w 1 but prefer 2 on SA" (1 = the existing CMSSW standalone fit as reference, 2 = our own light one). The design draft put to them at 12:13 was never answered.
5. Matching takes global tracks above 3 GeV (15 Dec 14:38, ">3 GeV"). Low pT starts at 3 GeV (14 Dec 16:31, "yes").
6. Treatment differs by pT. 15 Dec 12:53, "we already saw that we need diff treatment of 3-4, 4-5, 5-10, 10-200, >200", "window size will differ a lot". Working points at 99.5% of true muons (12:57, "and you determine the ranges by e.g. 99.5%eff?" then "good. go.").
7. Matching cut is the pull cut at about 1% fewer muons. 15 Dec 13:48, "1. yes", to "Pull cut or windows in p, and at which efficiency? I recommend the pull at 1% fewer muons."
8. Above 200 GeV. 14 Dec 14:11, "in case we have a track of >200GeV and consistent muon hits, we pass it. These should be rare (need to check..".
9. W and Z leptons. 14 Dec 12:11, "we need in mid-range the W/Z leptons.. so need to go to abot 40 GeV".
10. Isolation. 15 Dec 13:23 to 13:25, "for isolation, tracks are trivial sum around the muon in the relevant cone and vertex con", "we can add calorimeter depos (ecal/hcal) from towers intersected..", "and even do a cheap PF-like subtraction", "no HGCal clusters.", "we'll use our TOCLUS", "forget TICL too". TOCLUS = the HGCAL towers of their design (13:48, "6. yes").
11. Muon local reconstruction "can be offloaded to GPU or vectoriuzed in CPU" (15 Dec 12:12).
12. Decays in flight and pileup muons are background. 14 Dec 13:49, "decay in flight are 'real'muons but backgrounds to any physics wre do. so I would NOT add them as signal".
13. L1 bugs. 15 Dec 14:46, "I dont care to quantify it. its a bug. we fixed it and move on." coord2 scale is a bug fix (08:21). No change proposed to cleaning or window (11:03). All L1 issues are reported together, later (13 Dec 12:02). Nothing has been sent outside.
14. GE1/1 and GE2/1 are out of the matching (14 Dec 11:48, "good catch. remove GE1/2"). No sim hits for all particles, "seems like punch through is not a big deal" (14 Dec 17:30).
15. Timing. 15 Dec 13:12, "check timing! the two paths first diagrams, then same machine, same events, two jobs at same time..".

Earlier decisions that the 15 Dec reset leaves in doubt. They need A. Yagil's word before reuse
- The union of outside-in and L1-seeded inside-out as headline metric (14 Dec 17:39). Inside-out seeded by an L1 object (14 Dec 12:59). Outside-in from L1 standalone muons with the bypass list and plain dedup (13 Dec 15:09). Cone dR < 0.025 (14 Dec 16:25).

Slides and replies
- Topic and bottom line first, a plot or table that proves it, details in small print or backup, no nit picking (15 Dec 10:40). "stop the fancy stuff. I want simple." (13:48). "speak like me and dont use silly graphics and styles. simple and clean" (14:38).
- Open lists belong in the chat (14 Dec 14:00). Show the thing in the reply (14 Dec 13:59). All plots on the pinned page "muhlt live" (14 Dec 07:52). Under and overflow bins on every histogram, in the original colours (14 Dec 08:02, 08:09).
- Never idle quietly (14 Dec 16:51). Thread count = threads a job is set to use (15 Dec 09:18).

## 4. What exists
Checked by a blind recomputation that is on disk
- L1 barrel stub eta bug and fix (studies/io-seed/2026-12-14-l1-barrel-stub-test-recompute, -v2-recompute, io-match/2026-12-14-postfix-recompute).
- probe v13 ntuples (io-seed/2026-12-14-probe-v13-recheck). 170 files in /ceph/users/yagil/muhlt/probe-v13-prod-v1.
- L1 patch test parts 2, 3, 4 and the union with coord2 (io-seed/2026-12-15-l1-patch-test/recompute-blind, -part3, -part4).
- Matching without L1, pT-binned windows and pull cut (io-match/2026-12-15-pull-direction-scan/recompute-blind). BsToMuMu odd events, muons above 3 GeV: pull cut at f = 0.99 finds 3054 of 3720 with 0.37 MinBias objects per event. With an L1 muon nearby 2857 and 0.15. Limit: the check recounts tables extracted by our code. 331 of the 3720 muons have a track that is missing from the track table and count as not found.

Not checked
- Timing: local reco about 37 ms, existing standalone fit 42 to 48 ms, two chains 114 (today) against 136 ms (new, CMSSW stand-ins) before isolation, track isolation 217 ms (studies/timing/).
- Today's release on the same events, 58% and 0.13 (io-match/2026-12-15-direction-cut, no README).
- Light matching prototype, 0.06 ms, 3105 of 3720, MinBias on 50 events only (io-match/2026-12-15-light-match). "86 ms" is a sum that uses it.
- Light standalone step 1, with truth-picked segments (io-match/2026-12-15-light-standalone).
- probe v14 pilot, pileup muons 0.29 per event on 200 events (io-match/2026-12-15-probe-v14).
- Overall efficiency on 150 files, cause labels, release comparison with fake rates (14 Dec).

Decks, all drafts, none reviewed by A. Yagil to the end
- decks/muhlt-redesign-2026-12-15-v2-draft (16 slides, plain style). Slides 9 and 11 were changed at 15:15 without a reader.
- decks/l1-emulator-issues-2026-12-15-v6 (L1 bugs, backup material).
- 14 Dec strategy and backup drafts, parked.

## 5. Open, for A. Yagil
1. What resumes after the stop, and in what order. Finish the v14 ntuples (59 files, 55 of them MinBias, needs a new go)?
2. From the timing: isolation around every muon or only in a path. Standalone muon in every event or not. GEM segments in or out (about 20 ms, not used by the matching).
3. The design of our own standalone muon (draft of 15 Dec 12:13, not answered).
4. Which earlier decisions survive the reset (list in section 3).
5. What to compare with CMSSW, like for like. The seeded against unseeded MinBias comparison was rejected at 15:14.
6. Independent check of the timing numbers before they are used.
7. Two logs of 62 and 70 MB and a 21 MB table are in the repo history by mistake. Removing them needs a force push by A. Yagil.
8. The Dropbox full-access token: confirm it is revoked at Dropbox. Its config file and a pasted copy are still on cgpu-1.

## 6. Where files are
- Record repo ~/csa28/exchange/muhlt (IHateLinus/csa28-muhlt). Work area ~/csa28/muhlt. Go files messages/to-cc/.
- Ntuples /ceph/users/yagil/muhlt/probe-v13-prod-v1 (complete), probe-v14-prod-v1 (91 of 150). Samples /ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5.
- Release areas /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5, v13/, l1test/ (patched L1), code/probe-v14, code/light-match.
- Blind keys ~/csa28/muhlt/blind-keys/. Critical review reviews/critical-review-2026-12-15.md. This audit reviews/audit-2026-12-15/.
- History: earlier/STATE-2026-12-15.md (to be made on A. Yagil's word).
