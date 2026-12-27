# Muon rows of the path signature table, 26 Dec 2026 (answer to the master's 16:26 PT)

Generator counts are ours, code/count_gen.py on RelVal pre5 D128. NOT CHECKED by a second reader. Definitions are proposals [P], his to decide.

## Common to all rows
- Prompt muon: status 1, isPromptFinalState, or from a prompt tau. |eta| < 2.4 (2.1 for the tau cross path).
- No generator isolation. The isolation loss is part of the efficiency we want to see.
- Generator pT: path threshold + 10%. The + 5 GeV rule suits 24 to 50 GeV but doubles the 5 GeV legs of TriMu. The turn-on is shown next to the number.
- Match: one track to one generator muon, nearest first, within 0.1. Without one-to-one, a duplicate track counts as a second or third muon (tt-bar event 7598 passed TriMu that way).
- Each leg is matched at the filter that cuts on it. The last filter is not enough on two paths, see rows 12 and 15.

## Rows
| row | signature | generator muons asked for | signal sample | events that have them |
|---|---|---|---|---|
| 10 IsoMu24 | one prompt isolated muon | 1 prompt, 26.4 GeV | ZMM, W to mu nu, tt-bar | 926 of 1288, 425 of 1000, 386 of 2500 |
| 11 Mu50 | one high pT prompt muon | 1 prompt, 55 GeV | Z' 6 TeV, SingleMu 1000, ZMM, tt-bar | 229 of 250, 422 of 500, 127 of 1288, 178 of 2500 |
| 12 Mu37_Mu27 | two high pT prompt muons | 2 prompt, 40.7 and 29.7 GeV | ZMM, Z' 6 TeV | 369 of 1288, 209 of 250 |
| 13 Mu17_Mu8 iso DZ | two prompt isolated muons, one vertex | 2 prompt, 18.7 and 8.8 GeV | ZMM | 713 of 1288 |
| 14 TriMu 10_5_5 DZ | three muons from one vertex, no isolation | 3 muons, 11, 5.5 and 5.5 GeV. J/psi muons are not "prompt" in the generator flags, so the mother must be J/psi here | EtaB to J/psi J/psi | 33 of 206 (any mother) |
| 15 IsoMu20 + tau27 | prompt isolated muon and a hadronic tau | 1 prompt, 22 GeV, eta 2.1. Tau side from tauhlt | none good on disk | see below |

## Corrections to the draft
- Row 14. Bs to mumu has two signal muons, so it cannot measure a three-muon path. Remove it. EtaB is the only signal, 33 events, so the efficiency has an error of about 9 points.
  tt-bar has 0 of 2500 events with three prompt muons above 10, 5 and 5 GeV.
- Row 12. The last filter keeps only the muons above 37 GeV. The second muon must be matched at the 27 GeV filter.
- Row 15. The last filter is the tau. The muon must be matched at its isolation filter. The RelVal Z to tau tau is all-hadronic, so it has no muon + tau events (the master's own tau note).
- Row 11. Mu50 was not built for the W and Z. ZMM checks the threshold region only.

## Rate
- MinBias cannot do it for muons. 5500 events on disk, so one accepted event is about 5 to 6 kHz.
- Muon rates come from QCD MuEnriched, weighted by cross section and pT-hat bin, plus W and Z for rows 10 to 13. Only two of its bins (50 to 80, 80 to 120) have stored outputs on both sides, about 1000 events each. That is too little for a rate, and the lower bins are missing.
- Bins, events and jobs for a real rate need a plan and his go.
