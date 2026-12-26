# L1 match of the muon path legs, 26 Dec 2026. NOT CHECKED by a second reader.
His words, relayed by the HLT menu session 15:22 PT: "yes to all three muon points". All options are off by default.
1. A muon with no L1 tracker muon (type 4) is no path leg. 2. Nor is a muon with an L1 standalone only (type 2). 3. The leg's own L1 muon must have fired the seed.

Code: MuhltPromptMuons V5 option l1Matched, Muhlt/PromptMuons/python/l1Matched.py (apply = points 1 and 2, seedMatched = all three), plugin MuhltL1SeedMuFilter.
Test: the muon part of the six paths remade on the stored 23 Dec outputs (ours, corrected L1, R03 isolation 0.1, type 2 on). The tau legs of IsoMu20+tau are not remade, its stored decision is combined with the muon leg. No full HLT job was run.
Result: the remade decisions equal the stored ones in every event. Of 7534 events (Z to mumu 1288, W 1000, Z' 250, tt-bar 3000, QCD mu 50-80 1000 and 80-120 996; QCD 30-50 and 50-80, with 3 accepts together, were not run), 7 path accepts in 5 events are lost, the same 7 with apply and with seedMatched.
| event | path | our leg | generator muon |
|---|---|---|---|
| W 7124 | IsoMu24 | type 4, 43.5 GeV, eta 0.25 | prompt, 43.4 |
| tt-bar 4024 | IsoMu24, IsoMu20+tau | type 4, 38.5 GeV, eta 0.18 | prompt, 38.6 |
| tt-bar 4490 | IsoMu24, Mu50 | type 2, 66.6 GeV, eta 0.78 | 67.8 |
| tt-bar 2065 | TriMu | type 4, 5.5 GeV, eta 1.68 | none within 0.05 |
| tt-bar 7481 | TriMu | type 4, 8.8 GeV, eta 1.23 | none within 0.05 |
The independent count from the trigger objects (code/seed_legs.py) gives the same 7. Files: out/legs_*.txt (apply), out/seedfilter_*.txt (seedMatched), out/seed_*.txt (count).
