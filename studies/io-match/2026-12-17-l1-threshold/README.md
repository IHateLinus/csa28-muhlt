# Release against ours with the L1 threshold of the release. 17 Dec 2026
A. Yagil, 17 Dec, "do 1 & 2", item 1. Definitions in code/count.py. All odd events, fixed L1, pT > 3, ours with the 12.5 ns cut. Differences to the release with paired errors.
| | release | ours, same start | ours, each L1 above 3.5 GeV | ours, 2 GeV design |
|---|---|---|---|---|
| BsToMuMu muons found of 3720 | 2927 | 2901 (-26 +- 12) | 2738 (-189 +- 16) | 2975 (+48 +- 15) |
| ZMM muons found of 649 | 620 | 619 (-1 +- 3) | 618 (-2 +- 3) | 619 (-1 +- 3) |
| fakes in 2750 MinBias events | 259 | 104 (-155 +- 15) | 90 (-169 +- 16) | 150 (-109 +- 17) |
The release needs one L1 muon of 3.5 GeV in the event, after that it keeps muons near L1 muons down to 2 GeV. "Same start" is this condition and is the fair comparison. The columns release, same start and 2 GeV are CHECKED (reviews/check-timecut-pairs-2026-12-17), the column each 3.5 and the pT bins are not.
The 2 GeV design gains and loses only at true pT 3 to 4 GeV, 596 against 522 muons of 1106. Above 4 GeV all three of ours are the same.
