# The duplicate link rule as a menu switch, 26 Dec 2026

Decision: A. Yagil, 26 Dec 17:12 PT, "yes" (relayed by the hltmenu master) to the rule as a switch, off in S7 and on in the complete menu. NOT CHECKED by a second reader.

- The rule is oneMuonPerL1 of MuhltPromptMuons, default off, in csa28-muhlt since 613ecdd, with fillDescriptions since ffb6fe4. No change of the C++ code today after ffb6fe4.
- The switch is HM_MUHLTONEPERL1=1 in customiseMuhlt.py. Unset or 0 is off. Any other value stops. An area with an older muhlt library stops when the switch is on.
- Patch: code/customiseMuhlt_oneperl1.patch, against hltmenu 4dd7b85.
- Rule: of the tracks linked to the same L1 tracker muon keep the one with the better link to the muon segments, more hits only on a tie.
- Known weak spot: tt-bar event 7141 of the recount keeps the wrong track (../2026-12-26-duplicates/RESULT_link.md).

## Known answer, area demo-int, full S7 menu
- Configuration. Unpatched, patched with the switch unset, and patched with 0 are the same text. With 1, one line is added, oneMuonPerL1 = True.
- Events: out/ttbar_today_vs_off.txt, out/zmm_today_vs_off.txt, out/ttbar_off_vs_on.txt. "Today" is the master's own run, made with the demo-dev area.
  For Z to mumu it is the run with both muon settings on, made before the five unused HGCAL modules left IsoMu24.

## Files
code/run.sh, dup_cfg.py, same_menu.py. Output: /ceph/users/yagil/muhlt/dupswitch-2026-12-26.
