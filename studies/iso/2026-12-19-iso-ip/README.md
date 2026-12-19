# Isolation and impact parameter together. 19 Dec 2026. NOT CHECKED (blind check running, reviews/check-grey2-2026-12-19)

A. Yagil, 19 Dec 2026, read 12:33 PT: "chedk iso+IP".
- Isolation: relative track isolation < 0.25 (decided 19 Dec 12:02 PT), table of 2026-12-19-iso-cut-0.25 (one pileup rule, J/psi out of c).
- Impact parameter: |dxy|/error' < 3, error' = track dxy error with the beam width added in quadrature (ID study, studies/id/2026-12-18-bdt-ttbar).
- Joined row by row by sample, file, evt, pT. Every row joins.
Sample: PU200, CMSSW_20_1_0_pre5, D128, odd events. HLT muon candidates, track pT > 3, |eta| < 2.4, with segments. No ID and no chi2 cut applied here.

## Result (out/isoip.log, out/isoip_odd.csv)
| Odd half | N | isolation < 0.25 | IP < 3 | both |
|---|---|---|---|---|
| W/Z sample muons | 965 | 959 (99.4 ± 0.3%) | 957 (99.2 ± 0.3%) | 951 (98.5 ± 0.4%) |
| ttbar W muons | 154 | 149 (96.8 ± 1.4%) | 154 (100%) | 149 (96.8 ± 1.4%) |
| ttbar b to mu X | 227 | 100 (44.1 ± 3.3%) | 62 (27.3 ± 3.0%) | 22 (9.7 ± 2.0%) |
| ttbar c to mu X | 224 | 67 (29.9 ± 3.1%) | 56 (25.0 ± 2.9%) | 12 (5.4 ± 1.5%) |
| ttbar fakes | 384 | 149 (38.8 ± 2.5%) | 285 (74.2 ± 2.2%) | 99 (25.8 ± 2.2%) |
| MinBias fakes | 274 | 160 (58.4 ± 3.0%) | 239 (87.2 ± 2.0%) | 135 (49.3 ± 3.0%) |
| ttbar pileup muons | 186 | 133 (71.5 ± 3.3%) | 97 (52.2 ± 3.7%) | 61 (32.8 ± 3.4%) |
| MinBias pileup muons | 289 | 204 (70.6 ± 2.7%) | 161 (55.7 ± 2.9%) | 106 (36.7 ± 2.8%) |
| BsToMuMu b decay | 3277 | 3017 (92.1 ± 0.5%) | 835 (25.5 ± 0.8%) | 769 (23.5 ± 0.7%) |
The single-cut columns equal iso_0.25_odd.csv and the ID study's dxy_eff.csv.

## Commands
    source studies/timing/2026-12-15-two-paths-consistent/code/env.sh; OMP/OPENBLAS/MKL_NUM_THREADS=1
    cd studies/iso/2026-12-19-iso-ip/code; python3 isoip.py > ../out/isoip.log
