# PF muons with no generator match, what they are, 23 Dec 2026

The question, in his words of 23 Dec 06:38 relayed by the master: "ask muhlt what the unmatched muons are and see if we can reduce this rate".
Everything comes from offline reads of the study B files (side M, 1063 events) with python. There were no jobs and no builds.
All numbers are NOT CHECKED.

## What the files allow
The files hold only the hard-scatter generator particles and their vertex. They hold no pileup or simulation truth, and no HLT vertices.

The classes are assigned in this order:
1. **Generator muon.** A generator muon of any pT lies within dR < 0.1 (the flow table's match needs pT > 3).
2. **Pileup.** |muon track vz - generator vertex z| > 0.1 cm. For prompt muons, 99 % lie within 0.037 cm.
3. **Hadron.** A generator charged hadron lies within dR < 0.05. Decay in flight and punch-through cannot be told apart without simulation truth.
4. **Duplicate.** Another of our muons lies within dR < 0.1.

"PF muon" means a PF candidate linked to the muon. "With R03" means the release R03 isolation is filled. That step is inferred from the isMuon flow (see NOTE.md), and PF was not rerun.

| Muons with no generator match | N | Pileup | Hadron π / K / p | Generator muon below 3 GeV | Duplicate | Unexplained |
|---|---|---|---|---|---|---|
| All our muons | 267 | 213 | 30 / 12 / 3 | 8 | 0 | 1 |
| PF muons today | 161 | 135 | 17 / 1 / 1 | 6 | 0 | 1 |
| PF muons with R03 | 182 | 156 | 17 / 1 / 1 | 6 | 0 | 1 |

Findings:
- **Pileup.** 86 % (156 of 182) come from other vertices, with median |dz| 3.8 cm. Most have 3 to 5 stations, so they look like real muons from pileup collisions. [I]
- **Hadrons.** The 17 matched to pions carry the pion's pT (ratio 1.00-1.06). They are decays in flight or punch-through.
- **Duplicates.** There are none.
- **pT.** They are soft: 132 of 182 are below 5 GeV and 1 is above 20 GeV.
- **Per sample.** QCD50 60, QCD80 49, TTbar 52, ZMM 21, out of 300, 300, 300 and 163 events.

## Can the rate be reduced without losing prompt muons?
The pileup part can, with a cut on the muon's z distance to the event vertex.
- The HLT pixel vertices are not stored. So I tested two vertices: a crude one made from the stored tracks (the 0.1 cm z window with the largest sum pT²), and the generator vertex as the best case.
- The table uses the PF muons with R03 filled, and |dz| < 0.1 cm. Intervals are 68 % Clopper-Pearson.

| Vertex | Prompt kept | Non-prompt kept | No generator match kept |
|---|---|---|---|
| Generator vertex (best case) | 308/310 = 0.994 [0.985, 0.998] | 468/558 = 0.84 [0.82, 0.85] | 23/182 = 0.13 [0.10, 0.16] |
| Crude track vertex | 290/310 = 0.935 [0.918, 0.949] | 413/558 = 0.74 [0.72, 0.76] | 20/182 = 0.11 [0.09, 0.14] |

What the table says:
- With a correct vertex, the cut removes about 87 % of the muons with no generator match and loses 2 of 310 prompt muons.
- My crude vertex picks the wrong vertex in about 6 % of events and loses 20 prompt muons. A real HLT vertex would sit between the two rows. That is not measured.
- The cut also removes 16 % of the non-prompt muons from the hard collision. This follows from their own displacement.
- Other cuts that could be tested (stations, chi2, calorimeter energy) do not touch the main class. The pileup muons are real muons.

## The question for him [P]
- **Do these muons need to go?** A pileup muon that PF calls a muon is a real charged particle from pileup. Pileup charged particles are normally removed downstream by vertex association (CHS or PUPPI), whatever PF calls them. [I]
- **If yes**, where to cut. One place is in the PF muon input, with the vertex, which needs the vertex as a new input. The other is downstream, where it already happens for jets and MET.
- **Recommendation.** No cut on the muons themselves. If he wants the number, a short test of the HLT pixel vertex would replace my crude one. It needs a cmsRun job, which needs his go.

## Files
- Code: code/unmatched.py (per-muon read) and code/tab_unmatched.py (join with the flow and R03 rows).
- Per-muon rows: out/unm/*.json. Class table: out/unmatched_classes.txt. Cut table: out/unmatched_dzcut.txt.
