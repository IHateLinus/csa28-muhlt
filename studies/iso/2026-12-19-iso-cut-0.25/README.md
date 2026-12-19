# Isolation at the decided cut 0.25, one pileup rule. 19 Dec 2026. NOT CHECKED

A. Yagil, 19 Dec 2026, read 12:02 PT: ".25 for W/Z muons", "agree w recomendations in 2."
- Relative track isolation < 0.25 (cone 0.3, tracks pT > 0.8 GeV, |dz0| < 0.05 cm, muon track excluded, sum over muon pT).
- One pileup rule, as the ID study: a candidate without a signal-event muon is a pileup muon when its own track's hit-matched particle is a muon (|trk_any_pdg| 13), else a fake.
- Charmonium mothers (44x, the 6 J/psi) left out of c to mu X.

Input: per-candidate tables of studies/iso/2026-12-18-track-iso-ttbar/out (blind-checked 18 Dec, reviews/check-id-iso-2026-12-18). Only labels and the cut change here.
Sample: PU200, CMSSW_20_1_0_pre5, D128, odd events. HLT muon track pT > 3, |eta| < 2.4, with segments.

## Result (out/recount.log, out/iso_0.25_odd.csv)
| Odd half | N | isolation < 0.25 |
|---|---|---|
| W/Z sample muons | 965 | 99.4 ± 0.3% |
| ttbar W muons | 154 | 96.8 ± 1.4% |
| ttbar b to mu X | 227 | 44.1 ± 3.3% |
| ttbar c to mu X | 224 | 29.9 ± 3.1% |
| ttbar fakes | 384 | 38.8 ± 2.5% |
| MinBias fakes | 274 | 58.4 ± 3.0% |
| ttbar pileup muons | 186 | 71.5 ± 3.3% |
| MinBias pileup muons | 289 | 70.6 ± 2.7% |
| BsToMuMu b decay (check) | 3277 | 92.1 ± 0.5% |
Even W/Z sample muons pass 0.25 at 900/909 = 99.0%.

## Consistency with the ID study (out/joincheck.log)
All 2703 odd candidates of these classes join row by row to the ID table (studies/id/2026-12-18-bdt-ttbar) and get the same class. The N values now agree in every row.

## Commands
    source studies/timing/2026-12-15-two-paths-consistent/code/env.sh; OMP/OPENBLAS/MKL_NUM_THREADS=1
    cd code; python3 recount.py > ../out/recount.log; python3 joincheck.py > ../out/joincheck.log
