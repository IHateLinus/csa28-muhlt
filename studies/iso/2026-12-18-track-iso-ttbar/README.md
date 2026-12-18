# Track isolation of HLT muon candidates with ttbar, PU200. Second pass. NOT CHECKED

Nothing here is recomputed independently. The per-candidate tables for that check are out/cands_1.csv (odd) and out/cands_0.csv (even).

A. Yagil, 17 Dec 2026, "yes to all": |dz0| < 0.05 cm fixed. Relative isolation cut = the cut that keeps 99% of ttbar W muons in even events, applied on odd events.
W/Z muons with tp_motherId ±13 produced within 1 cm count as prompt. Cone ΔR < 0.3. Isolation is a separate output from the ID.

## Definitions
- Data. probe/t ntuples, PU200, CMSSW_20_1_0_pre5, D128. TTbar = RelValTTbar_14TeV, 30 files in /ceph/users/yagil/muhlt/probe-v15-prod-v1/RelValTTbar_14TeV (1500 odd events). WToMuNu 10 files, ZMM 10, BsToMuMu 45, MinBias 55 as the first pass.
- Muon candidate and relative isolation as the first pass (iso/2026-12-17-track-iso), with |dz0| < 0.05 cm only.
- Classes, by trk_tp of the own track and tp_motherId of that tp. Production radius r = hypot(tp_vx, tp_vy).
  - W/Z prompt: |mother| 23 or 24, or |mother| 13 with r < 1 cm.
  - ttbar W: |mother| 24. b to mu X: mother 5xx or 5xxx. c to mu X: mother 4xx or 4xxx (charmonium included, 6 J/psi). tau: |mother| 15.
  - ttbar mother ±13 (140) and other mothers (20) are left out.
  - pileup muon (MinBias, ttbar): no tp, a pumu with bx 0 within ΔR < 0.05. fake: no tp, no such pumu. trk_any_pdg is kept in the table as a cross-check.
  - BsToMuMu b decay: shown only, as a check.
- 99% cut = np.quantile(..., 0.99, method='higher') of even events. Errors: tables binomial, plots 68% Clopper-Pearson.
- Track count stand-in for vertices: tracks pT > 0.8 GeV in the event. Bins = ttbar W quintiles (odd) rounded to 10.

## Results
See out/ana.log (all tables), out/eff_cuts.csv, out/eff_bins.csv, out/cutspread.log (stability of the 99% cut).
Plots: out/reliso_dz0.05.png, out/eff_vs_pt_dz0.05.png, out/eff_vs_ntrk_dz0.05.png.

## Commands
    code/run.sh                       # cands.py 5 1 (all samples, odd), then SAMPLES='WToMuNu ZMM TTbar' cands.py 5 0 (even). About 2 min.
    nice -19 python3 code/ana.py > out/ana.log
    nice -19 python3 code/cutspread.py > out/cutspread.log
(after source ~/csa28/exchange/muhlt/studies/timing/2026-12-15-two-paths-consistent/code/env.sh and OMP/OPENBLAS/MKL_NUM_THREADS=1)
