# Light standalone muon, step 1, pT from two segments (15 Dec 2026). NOT CHECKED
Question. Can two segments alone give the pT with a simple formula, so that the 48 ms standalone fit can go?
Method in the header of code/sa_pt.py. Tables on even signal events, numbers on odd. Segments are picked with truth, so this is the best case. No pairing and no fakes yet.
Result out/sa_pt.csv. Spread of 1/pT for 5 to 30 GeV is 11 to 14% in the barrel, about 20% in the overlap, 21 to 23% in the endcap. Above 60 GeV it does not measure pT.
Segments come from chambers near a global track (io_seg), so muons without a track are not tested.
Next. Form the pairs without truth and count candidates in MinBias.
