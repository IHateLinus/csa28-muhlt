# Duplicate fix with the link rule, 26 Dec 2026. NOT CHECKED by a second reader. Replaces the "more hits" rule of RESULT.md.
His words, relayed by the HLT menu session 15:59 PT: "what about which one has the better link to the muon hits/segments?", "that is the best metric IMO".
Link = sum of pull^2 / number of measurements, over all segments matched to the track. Pull = (segment - track prediction) / sqrt(segment variance + prediction variance), for x and dx/dz, and y and dy/dz when the segment has them. No unit, smaller is better, the same differences and uncertainties as the matching cuts. The prediction uncertainty comes from the table in pT, not from the fit of the track.
Tie: equal after rounding to 0.01 (a choice of ours, not tuned), then more valid hits, then lower chi2/ndof. No pair is a tie.
Same 14 pairs removed as before. Clear pair = exactly one track within dR 0.01 and 15 % in pT of a generator muon: 8 pairs, link right in 7, nearer to L1 7, more hits 5.
Wrong: tt-bar 7141 keeps 6.0 GeV, 7 hits, link 1.37, drops 6.8 GeV, 16 hits, link 1.82, generator 6.8 GeV.
Path decisions, duplicate fix alone: TriMu tt-bar 7598 lost (the false accept). Mu37_Mu27 tt-bar 352 lost: the kept track has 26.7 GeV, the dropped one 30.4, the generator muon 26.4, below the 27 GeV cut.
All muon rules on together (duplicates, own L1 muon fired the seed): the losses add, nothing else changes. Files out/linkcmp_*.txt, out/link_*.txt, out/paths_dup_*.txt, out/paths_all_*.txt.
Area /ceph/users/yagil/muhlt/duplink-2026-12-26. No full menu job was run.
