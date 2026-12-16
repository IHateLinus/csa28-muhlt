Tue 15 Dec 2026 17:15 PT. Model Fable 5.2 (claude-fable-5-2). Skill file how-ayagil-works/SKILL.md, 19932 bytes, 15 Dec 2026 08:08. performance-comparison-method and code-and-jobs also loaded.

Equal conditions FAIL (one item, the L2 gate of A). Numbers PASS (every count reproduced exactly with independent code).

All numbers are measured [M] on probe v14, CMSSW_20_1_0_pre5, PU 200, odd events unless said. BsToMuMu 3720 true muons, ZMM 649, MinBias 2750 events. Stage 1 was saved (out/stage1_numbers.csv) before the study folder was opened.

# Conditions

1. L1 collection. Same. Both use l1tTkMuonsGmt of process HLT, the only instance in the RAW file (edmDumpEventContent, edmProvDump of one MinBias file). A reads it in hltPhase2L3FromL1TkMuonPixelTracksTrackingRegions and hltL2MuonSeedsFromL1TkMuon. B reads it as l1tk_* (probe_cfg.py, l1TkMuons). No quality cut on either side. The pT > 2 of B (compare.py line 29) removes nothing that matters, the stored minimum is 2.0 and using all L1 gives the same counts. 2788 of 2819 A objects in BsToMuMu and 356 of 363 in MinBias lie within 0.025 of an L1. Replacing dR 0.025 for B by the window of A (|deta| < 0.035, |dphi| < 0.02) gives B 2176 found and 120 fakes. No effect.

2. Requirement A has and B lacks. DIFFERENT. A keeps an inside-out track only inside a loop over L2 muons (Phase2HLTMuonSelectorForL3.cc lines 122 to 181, IOFirst = true in the stored configuration). An event with no L2 muon gives no A muon at all. L2 seeds need an L1 with p > 3.5 GeV (hltL2MuonSeedsFromL1TkMuon, minPL1Tk). Data. 773 of 2542 odd BsToMuMu events and 2264 of 2750 odd MinBias events have no L2 muon. They hold 2865 and 5185 L1 tracker muons and zero A objects of any pT. 837 of the 3720 true muons are in such events. B finds 115 of them (88 in the endcap) and has 51 of its 118 fakes there (50 in the endcap).
   - In events with an L2 muon. A finds 2176, B 2060 of 3720 (A only 134, B only 18). Fakes A 218, B 67.
   - So "both find the same number of muons" is the sum of two opposite effects of about 115 muons each. B applied where A runs is 3.1 points lower in efficiency, with 0.024 fakes per event against 0.079.
   - A is kept as released, which is the rule. The claim "same L1 conditions" does not describe this gate.

3. Identification. Different by construction, this is the method difference. A. Loose trigger ID (MuonIDFilterProducerForHLT.cc line 69, MuonSelectors.cc line 938). One station with a tight segment match, more than 5 tracker layers, 2 stations only above 8 GeV. Track quality in the selector, chi2 < 5, at least 1 pixel hit, 6 layers. B. 2 stations at every pT, pull and direction cuts, no track quality cut. Of the 218 A fakes, 213 have a general track within 0.01, 94 of those pass 2 stations with the pull cut and 66 with the direction cut too. 63 fakes are common to A and B.

4. Found rule. Neutral. Same code line for both (compare.py lines 36 to 39). dR 0.01, 0.02, 0.03, 0.1 give A 2174, 2175, 2176, 2178 and B 2171, 2173, 2174, 2176. One object per muon changes nothing.

5. Fake rule. Neutral. Same truth list and line for both (compare.py line 31). No reading reverses the result.
   | reading | A fakes | B fakes | A minus B per event |
   |---|---|---|---|
   | as claimed | 218 | 118 | 0.036 +- 0.006 |
   | truth pT > 0.5 | 215 | 118 | 0.035 +- 0.006 |
   | prompt truth only, decays in flight are fakes | 226 | 136 | 0.033 +- 0.006 |
   | dR 0.02 | 225 | 132 | 0.034 +- 0.006 |
   | dR 0.1 | 208 | 106 | 0.037 +- 0.006 |
   | all objects, no truth | 363 | 310 | 0.019 +- 0.007 |
   | hit truth, muon or hadron decaying to a muon is real | 161 | 55 | not computed |
   | objects and muons pT > 4 | 83 | 24 | 0.022 +- 0.003 |
   | events with at least one fake | 187 | 114 | |
   The weakest reading is the plain object count, 0.132 against 0.113 per event. B has more real muons in MinBias (192 against 145), as it has no L2 gate.

6. Duplicates and decays in flight. Alike. Objects within 0.05 of a higher pT object of the same method. A 7 of 2819 in BsToMuMu and 3 of 363 in MinBias, B 1 and 1. Fakes after removal 216 and 118. Decays in flight follow the same rule for both. 57 A fakes and 63 B fakes sit on a muon or a hadron decaying to a muon by hit truth.

7. Cuts of B tuned on the tested events. Not tuned. Pull table from even signal events (DEFINITIONS.md of the blind recompute). Direction thresholds from even events (dir_scan.py line 45). I rederived them and got the same counts. Thresholds derived on odd and applied to odd give 2182 found, 117 fakes. The chosen values sit on a flat region. Direction quantile 0.99, 0.98, 0.95 gives 2189, 2175, 2133 found and 120, 118, 102 fakes. L1 dR 0.015 to 0.05 gives 2174 to 2177 found and 118 to 123 fakes. 15 of 240 direction cells have fewer than 200 entries even after pooling.
   MinBias even events entered no derivation. There A has 262 fakes, B 129, difference 0.048 +- 0.006 per event.

8. pT. Same kind, different track. A uses the regional L3 track (global fit only above 200 GeV), B the general track. For A objects with a general track within 0.01, the pT ratio has median 1.0000 and 16 to 84 % range 0.997 to 1.003. 13 A objects above 3 GeV have that track at or below 3, and 5 the other way. No effect.

9. Events skipped. Both products exist in every event. A is empty in every event with no L2 muon, see 2.

10. Fake difference against its uncertainty, same events. A minus B = 0.0364 +- 0.0057 per event, paired, 6 sigma. Bootstrap over events, 95 % range 0.025 to 0.048. Barrel 20 against 5 (0.0055 +- 0.0016), overlap 18 against 8 (0.0036 +- 0.0014), endcap 180 against 105 (0.0273 +- 0.0052).

11. Operating points. Equal in total only. Per region and pT they differ beyond the paired error.
   | BsToMuMu | A | B | of | B minus A |
   |---|---|---|---|---|
   | barrel | 336 | 323 | 1377 | -0.009 +- 0.004 |
   | overlap | 421 | 390 | 694 | -0.045 +- 0.014 |
   | overlap 3-4 GeV | 73 | 50 | 224 | -0.103 +- 0.029 |
   | endcap | 1419 | 1462 | 1649 | +0.026 +- 0.007 |
   | endcap 3-4 GeV | 322 | 390 | 480 | +0.142 +- 0.020 |
   | endcap 4-5 GeV | 317 | 307 | 349 | -0.029 +- 0.011 |
   The README line "With the same L1 both find the same number of muons, in every signal sample" is true for the totals and hides this.
   Efficiency at equal fakes. B has no knob that reaches the fake rate of A while staying near an L1. Without the direction cut and with L1 dR < 0.3, B finds 2252 (60.5 %) at 225 fakes, A 2176 (58.5 %) at 218. Paired error of that difference not computed. In barrel and overlap no L1 dR up to 0.3 brings B to the efficiency of A (barrel 329 against 336 at 5 against 20 fakes, overlap 395 against 421 at 9 against 18).

# Numbers, mine next to theirs

| | mine A | theirs A | mine B | theirs B |
|---|---|---|---|---|
| BsToMuMu found of 3720 | 2176 | 2176 | 2175 | 2175 |
| barrel, overlap, endcap | 336, 421, 1419 | 336, 421, 1419 | 323, 390, 1462 | 323, 390, 1462 |
| ZMM found of 649 | 446 | 446 | 443 | 443 |
| barrel, overlap, endcap | 76, 80, 290 | 76, 80, 290 | 76, 81, 286 | 76, 81, 286 |
| MinBias fakes of 2750 events | 218 | 218 | 118 | 118 |
| per event | 0.0793 +- 0.0062 | 0.0793 +- 0.0060 | 0.0429 +- 0.0041 | 0.0429 +- 0.0040 |
| barrel, overlap, endcap | 20, 18, 180 | 20, 18, 180 | 5, 8, 105 | 5, 8, 105 |
| real muons in MinBias | 145 | 145 | 192 | 192 |
Regions of ZMM for theirs are sums of out/cells.csv. The other five signal samples also agree (EtaB 128, 127 of 233. SingleMu 334, 332 of 438. Upsilon 181, 182 of 298. W 227, 228 of 329. Zp 127, 122 of 223).

# Not checked
- A without the L2 gate. It needs an HLT rerun, which was outside the rules of this check.
- The cause of the gate is read from the code and matches the data (zero A objects in 3037 events without L2). The stored L2 list in the ntuple is hltL2MuonsFromL1TkMuon, the selector reads its UpdatedAtVtx copy.
- Hit truth for A objects. The ntuple has none, the nearest general track was used.
- The pull table itself was taken as given. Only its derivation rule was read.
- Paired error for the equal-fakes point, and efficiency at equal fakes per region.
- The rows "barrel eta fixed" and "none" of their table, and timing.
- The variants were run once with one code, no second implementation.

Files. /home/users/yagil/csa28/exchange/muhlt/reviews/deep-check-same-l1-2026-12-15/ code/ (extract.py, lib.py, stage1.py, stage2_tables.py, stage2_tests.py, stage2_extra.py), out/stage1_numbers.csv, out/stage2_tests.txt, out/stage2_extra.txt, logs/. Nothing existing was changed, nothing committed.
