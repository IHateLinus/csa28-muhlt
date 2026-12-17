# Ours against offline, both with their inside-out part. 17 Dec 2026. CHECKED (reviews/check-three-stations-2026-12-17, not fully blind for the found totals)
A. Yagil, 17 Dec, "3 in 2nd pass OK. I want to see the comparison to offline that includes the in-out part." Definitions in code/compare.py. Guns without pileup, odd events, true pT > 3. Full offline muons rerun on the gun files with offmu_cfg.py (release settings), files in /ceph/users/yagil/muhlt/offmu-v1.
| | muons | ours in-out | ours standalone | ours all | offline in-out, muons1stStep | offline tracker tracks incl. displacedMuons | offline standalone | offline all |
|---|---|---|---|---|---|---|---|---|
| prompt gun, found | 3364 | 3302 | 3263 | 3323 | 3342 | 3343 | 3268 | 3347 |
| displaced gun, found | 4326 | 137 | 3969 | 3975 | 53 | 1053 | 4232 | 4232 |
Ours all minus offline all, prompt -24 +- 5 (13 of them at true pT 3-4, barrel and overlap), displaced -257 +- 17.
The offline displaced tracker tracks are outside-in, built from the displaced standalone muon (muonSeededTracksOutInDisplaced in RecoMuon/Configuration/python/DisplacedMuonSeededStep_cff.py). They find no extra muon but measure pT far better. Same 983 muons above 10 GeV, half width of pT over true 0.07 with the track, 0.32 offline standalone, 0.48 ours.
No ID on either side. Ours has a time cut of 12.5 ns, offline none. Nothing here says anything about fakes.
Cost of offline muons at pileup 200, pilot of 12 BsToMuMu events, 322 CPU s = 27 s per event, 8.5 GB with 4 threads.
