# SA-only prompt muons, with and without a search for their tracker track. 17 Dec 2026. NOT CHECKED
A. Yagil, 17 Dec, "check 2 and report performance of SA only w and wo it" / "agree w 3. that is what I had in mind too." / "agree w 1." Definitions in code/objects.py and count.py. Pileup 200, odd events, windows from even events, pT > 3. SA = ours with the beam spot, started by an L1 standalone muon, on the segments our tracker muons leave. Numbers are what is ADDED to tracker plus segments.
| | tracker + segments | SA kept as it is | only SA with a track | track first, else SA | release |
|---|---|---|---|---|---|
| BsToMuMu of 3720 | 2975 | +133 | +96 | +133 | 2927 |
| ZMM of 649 | 619 | +24 | +18 | +24 | 620 |
| MinBias, 2750 events, fake | 150 | +23 | +20 | +30 | 259 |
| MinBias, real | 253 | +28 | +6 | +18 | 199 |
| pT spread of the added, Bs | | 12% | 1.1% | | |
Most added muons have no L1 tracker muon, 111 of 133 and 20 of 24. The release starts only from L1 tracker muons, so its column is a reference with a different start.
A track exists for 128 of 133 and 19 of 24. A new inward tracking could add at most 5 and 5 tracks. The search misses 32 of the 128 for Bs, mostly because the track lies outside a window (why.py, even).
Asking the track for a muon segment as well loses more true muons (even, 101 to 85) and is not used.
In MinBias half of the tracks counted as fake belong to an SA that was near a true muon (even, 10 of 20). Not understood, decays in flight are a candidate.
L1 standalone muons are rare in MinBias because the muons are soft. Of true muons of 3 to 5 GeV that our SA finds, 61 of 172 have one, endcap 16 of 110. The list starts at 3 GeV.
Without any L1 for the SA, reference only. Bs +271, ZMM +28, MinBias +77 fake and +112 real.
