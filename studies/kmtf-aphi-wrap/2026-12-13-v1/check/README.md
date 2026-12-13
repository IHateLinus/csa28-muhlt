Independent recomputation (fresh agent, Opus 5.5, report 12:07 PT 13 Dec 2026) from the four CSV tables only, own code.
Agrees with the study on: conversions (aPhi[0], aPhiB[0], bPhiB[0] lost), fields changed (only phiAtVertex, 137/137 and 113/113;
0 SA muon differences), prompt medians (SingleMu -0.229 -> +0.066, ZMM -0.065 -> +0.014), fixed closer 52/64 and 41/54, ZMM prompt
|dphi| q95 0.136 -> 0.230, the 2 exceptions to 4K from the released 16-bit product overflow.
New: displaced-list tracks do not clearly improve with the fix (closer 39/72 and 33/56) and get large tails (ZMM |dphi| q95 2.20 rad).
bPhiB[0] = -1 is put into an unsigned type (no effect, overwritten). K at the muon reaches 22082, above the KBound 8191 used elsewhere.
Caveats: gen match taken from the tables; per-track bootstrap ignores tracks sharing a gen muon.
