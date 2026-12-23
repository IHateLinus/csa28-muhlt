# Why the type-2 muons get no chamber match and no global fit (23 Dec 2026), NOT CHECKED

Question: his 12:07 PT "agree" (keep type 2 on, muhlt finds in python why MuhltGlobalFit gives no chamber match for type-2 muons), relayed by hltmenu.
Data: the master's integration test /ceph/users/yagil/hltmenu/muint-2026-12-23/muint-c8ad906 (type 2 on), 7 samples, 1063 events. Python only.
Code: code/dump_t2.py. Output: out/dump_t2_c8ad906.txt (every type-2 muon, 50).

## The 3 prompt muons [M]
| event | muon pT, eta | gen | HCAL deposit on the track | segments (standalone) | segment minus track prediction, local x |
|---|---|---|---|---|---|
| tt 1:29:2828 | 26.9, 0.04 | W muon, 27.0 GeV | 18.5 GeV | DT1-4 | -11.4, -16.8, -22.5 cm (errors 1.5-2.9) |
| zmm 1:130:12921 | 27.0, 0.55 | Z muon, 27.1 GeV | 20.1 GeV | DT1-4 | -8.8, -12.5, -16.4, -19.3 cm (errors 1.5-3.7) |
| zmm 1:130:12992 | 40.1, -0.74 | Z muon (after FSR), 39.5 GeV | 38.0 GeV | DT1-4 | -6.1, -9.0, -11.9, -14.1 cm (errors 1.1-2.7) |

- The tracker track is the muon's own (gen dR 0.000, track pT within 1 % of gen).
- The segments are the muon's: one per station in all four DT stations, all on one side of the prediction. The offset grows steadily from station 1 to station 4, by 4 to 7 standard deviations.
- Each muon left 18 to 38 GeV in the HCAL, which is 50 to 95 % of its energy. A typical muon leaves about 2 GeV.
- [I] These muons lost most of their energy in the calorimeter, most likely by one hard radiation. Outside the calorimeter they bend more than the tracker momentum predicts, so the extrapolated tracker track misses their segments by more and more at each station.
- Consequences:
  - Type 1 cannot match them, because its windows are built from the tracker track. Type 2 finds them, because it builds a standalone muon from the segments first.
  - MuhltGlobalFit then works from the tracker track's prediction.
    - The release chamber search finds DT1 to DT4 crossed, but with 0 segments within its windows.
    - The outlier filter (chi2 25 against the tracker-track prediction) rejects every segment. Fewer than 3 muon hits are left, so there is no standalone fit and no global fit.
  - Segment compatibility is 0.00 to 0.02, and calo compatibility 0.02 to 0.23, because of the large HCAL deposit. So the muon is neither GlobalTight nor TrackerTight, and PF does not make it a PF muon.

## The extra fit skips [M]
Muons skipped for fewer than 3 muon hits, from the MuhltGlobalFit summaries: 31 with type 2 off (calocompat-15a55ac), 56 with type 2 on (muint-c8ad906). That is 25 extra skips, not 49.
- 26 of the 50 type-2 muons get no standalone fit and 24 get one. The 26 are the 25 extra skips plus, per the summaries, 1 standalone fit that failed.
- In most of the 26 the segments lie 25 to 100 cm from the track prediction (3 to 10 standard deviations). In a few, the chambers are not crossed by the track extrapolation at all.
- Most of these 26 are non-prompt or have no generator muon.

## What could be done (proposals, his word needed)
- [P1] For type-2 muons, run the global fit from the standalone's own state (its segments, its curvature) instead of the tracker track's. The outlier filter and the chamber search would then judge the segments against a muon that bends like the one in the chambers.
- [P2] For type-2 muons, skip the outlier filter and the chamber search, and keep the type-2 segments as the matches.
- [P3] Leave it as is. The 3 prompt muons are found by the trigger paths (L3) but stay non-PF, so they count as charged hadrons in PF.
- P1 or P2 would make some of the 26 non-prompt type-2 muons fit as well. So each needs a check of what PF does with them (the +16 non-prompt and pileup PF muons already seen).
