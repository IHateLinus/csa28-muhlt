# Prompt design with muons without L1. 17 Dec 2026. NOT CHECKED
A. Yagil, 17 Dec, "1. agree" (muons without L1) and "3. agree" (no chi2 cut above 200 GeV). Definitions in code/nol1.py. Odd events, PU200, pT > 3.
| | N | Release HLT | New, L1 muons only | New, with muons without L1 | L1 muons only, release L1 condition | with muons without L1, release L1 condition |
|---|---|---|---|---|---|---|
| BsToMuMu muons | 3720 | 78.7% | 82.6% | 86.0% | 80.2% | 82.9% |
| Z muons | 649 | 95.5% | 98.9% | 99.5% | 98.5% | 99.1% |
| BsToMuMu pairs | 1365 | 66.1% | 68.9% | 74.4% | 68.7% | 74.0% |
| Z pairs | 254 | 93.3% | 96.5% | 98.0% | 96.5% | 98.0% |
| fakes per MinBias event | 2750 | 9.4% | 5.9% | 7.1% | 4.0% | 4.7% |
| MinBias events with a pair | 2750 | 0.25% | 0.18% | 0.25% | 0.15% | 0.22% |
Pairs have opposite charge, dz < 0.71 cm and at least one muon with L1. A standalone muon without a track has no dz and is not used in pairs. Even events agree, out/nol1.csv. The L1-only column reproduces clean.py of 2026-12-17-prompt-duplicates.
