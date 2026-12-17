# Prompt design, chi2 cut and duplicates. 17 Dec 2026. NOT CHECKED
A. Yagil, 17 Dec, "ok" to chi2/ndof < 2.04. Duplicates, code/look.py on even events, code/clean.py on odd events.
Nearly all duplicates are a standalone muon without a track next to a muon already found from L1 tracker. Rule, drop it within 0.2. Two L1 standalone muons with the same track count once. The 0.2 is from even events.
| odd events, PU200 | N | Release HLT | before | chi2 | chi2, no duplicates | same, release L1 condition |
|---|---|---|---|---|---|---|
| BsToMuMu | 3720 | 78.7% | 83.6% | 82.6% | 82.6% | 80.2% |
| Z | 649 | 95.5% | 99.1% | 98.9% | 98.9% | 98.5% |
| fakes per MinBias event | 2750 | 9.4% | 6.6% | 6.0% | 5.9% | 4.0% |
BsToMuMu muons found more than once 42 to 3, Z 6 to 0. No true muon is lost by the cleaning.
