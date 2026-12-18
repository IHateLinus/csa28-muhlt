23:35 PT, 17 Dec 2026. Model Opus 5.5 (claude-opus-5-5). how-ayagil-works SKILL.md is 19932 bytes, dated 1 Jan 1980 (the synced copy has no real date). I loaded how-ayagil-works, performance-comparison-method and code-and-jobs.

# Muon track isolation with ttbar, second pass. NOT CHECKED

Nothing here has been recomputed independently. A fresh agent can recompute everything from out/cands_1.csv and out/cands_0.csv. This result is one he would rely on, so that check should be offered to him.

**Bottom line**
- **The 99% cut from ttbar W muons is 0.701, but the sample cannot fix it.** It is the 99% quantile of only 147 even-event W muons, so it is the second-largest value.
  - The six largest values are 0.135, 0.136, 0.152, 0.201, 0.701 and 1.191.
  - A bootstrap 16-84% range for this cut is 0.15 to 1.19.
  - The cut is set by one muon. It is not a measured working point.
- **The 99% cut from the W and Z samples is stable.** It is 0.226 (N = 909, bootstrap 16-84% range 0.19 to 0.32). This is the same value as in the first pass.
- **At 0.2, ttbar W muons keep 96.1 ± 1.6% (148/154) and b to mu X keeps 41.0 ± 3.3% (93/227).** At 0.701 the numbers are 99.4% and 63.0%.
- **The W-sample and ttbar W muons agree within errors at the W/Z cut.** At 0.226 they are 98.8 ± 0.6% and 96.8 ± 1.4%, so there is no material difference.
- **Muons with a tau mother in ttbar are often not isolated.** At 0.701, 45/53 pass, and 5 of the 53 are in the overflow bin.
- **The ttbar W efficiency below 10 GeV is not measured.** There are only 1 muon in 3-5 GeV and 6 in 5-10 GeV.
- **The b to mu X efficiency shows no clear dependence on pT or on the track count.** The values lie between 46% and 72%, with ±5 to 10% per bin.

## Open for A. Yagil (each can change a number)
1. **The 99% cut on 147 muons.** The options are:
   - Take the cut from ttbar W plus W+Z prompt together.
   - Use more ttbar events.
   - Choose a fixed loose cut.
   - The table gives every cut side by side, so he can compare them.
2. **"Within 1 cm" is read as the transverse radius**, hypot(tp_vx, tp_vy) < 1 cm. Every W/Z muon with mother ±13 has r < 1 cm (W 165, Z 336, 0 left out). So this choice changes nothing here.
3. **Charm mother read literally as 4xx or 4xxx.** This includes 6 J/psi (443) in the c to mu X class.
4. **b and c classes take the immediate mother only, with no limit on production radius.** The b class has 40 of 227 muons with r ≥ 1 cm, and the c class 67 of 230. The tau class has 8 of 53 with r ≥ 1 cm.
5. **The ttbar pileup muon class uses the same rule as MinBias.** It needs no tp and a pumu with bx 0 within ΔR < 0.05. trk_any_pdg is kept as a cross-check.
   - Pileup class: 176 of 187 have trk_any_pdg ±13.
   - Fake class: 10 of 383 have trk_any_pdg ±13.
   - Fake class: 153 of 383 are tracks from the hard ttbar interaction (trk_any_evt 0, bx 0). Most of these are pions and kaons from the jets.
   - pumu holds no muons of the hard interaction here (pumu_evt 0 is matched 0 times).
6. **Track-count bins are the quintiles of ttbar W muons in odd events**, rounded to 10. The efficiency plots use the 0.701 cut.
7. **Trackfit files were not made.** For WToMuNu and TTbar a missing file gives chi2 = nan. The FIXME and the warning are kept. Isolation does not use chi2.

## Class content, odd events
- **ttbar**, 1500 events and 1394 candidates:
  - W 154, b 227, c 230, tau 53.
  - Pileup muon 187, fake 383.
  - Left out: mother ±13 140, other 20 (mother 0 in 19, mother 333 in 1).
- **ttbar mother ids found:**
  - ±24: 154.
  - b hadrons: ±521 104, ±511 96, ±531 17, ±5122 6, ±5132 4.
  - Charm hadrons: ±411 91, ±421 94, ±431 33, ±4122 6, 443 6.
  - ±15: 53.
- **W sample prompt** 325 (mother 24: 160, mother 13: 165). **Z sample prompt** 640 (304 and 336).
- **BsToMuMu** b decay 3277. **MinBias** pileup muon 278, fake 285.

## Efficiency, odd events, |dz0| < 0.05 cm (passed/N, %, binomial error)

| Class | N | < 0.701 (99% ttbar W) | < 0.226 (99% W+Z) | < 0.1 | < 0.15 | < 0.2 | < 0.3 |
|---|---|---|---|---|---|---|---|
| W sample, prompt | 325 | 324, 99.7±0.3 | 321, 98.8±0.6 | 313, 96.3±1.0 | 317, 97.5±0.9 | 320, 98.5±0.7 | 322, 99.1±0.5 |
| Z sample, prompt | 640 | 640, 100 | 637, 99.5±0.3 | 627, 98.0±0.6 | 634, 99.1±0.4 | 636, 99.4±0.3 | 637, 99.5±0.3 |
| ttbar W muon | 154 | 153, 99.4±0.6 | 149, 96.8±1.4 | 143, 92.9±2.1 | 144, 93.5±2.0 | 148, 96.1±1.6 | 150, 97.4±1.3 |
| ttbar tau mother | 53 | 45, 84.9±4.9 | 37, 69.8±6.3 | 36, 67.9±6.4 | 36, 67.9±6.4 | 37, 69.8±6.3 | 40, 75.5±5.9 |
| BsToMuMu b decay (check) | 3277 | 3224, 98.4±0.2 | 2979, 90.9±0.5 | 2793, 85.2±0.6 | 2854, 87.1±0.6 | 2930, 89.4±0.5 | 3081, 94.0±0.4 |
| ttbar b to mu X | 227 | 143, 63.0±3.2 | 96, 42.3±3.3 | 77, 33.9±3.1 | 87, 38.3±3.2 | 93, 41.0±3.3 | 103, 45.4±3.3 |
| ttbar c to mu X | 230 | 108, 47.0±3.3 | 68, 29.6±3.0 | 60, 26.1±2.9 | 64, 27.8±3.0 | 67, 29.1±3.0 | 77, 33.5±3.1 |
| ttbar pileup muon | 187 | 159, 85.0±2.6 | 125, 66.8±3.4 | 116, 62.0±3.5 | 117, 62.6±3.5 | 122, 65.2±3.5 | 137, 73.3±3.2 |
| ttbar fake | 383 | 218, 56.9±2.5 | 156, 40.7±2.5 | 152, 39.7±2.5 | 152, 39.7±2.5 | 155, 40.5±2.5 | 169, 44.1±2.5 |
| MinBias pileup muon | 278 | 236, 84.9±2.1 | 191, 68.7±2.8 | 176, 63.3±2.9 | 176, 63.3±2.9 | 182, 65.5±2.9 | 198, 71.2±2.7 |
| MinBias fake | 285 | 216, 75.8±2.5 | 172, 60.4±2.9 | 169, 59.3±2.9 | 169, 59.3±2.9 | 170, 59.6±2.9 | 176, 61.8±2.9 |

## Efficiency in bins at the 0.701 cut (ttbar, odd events)

| Muon pT | W muon | b to mu X |
|---|---|---|
| 3-5 GeV | 1/1 | 13/22, 59±11% |
| 5-10 GeV | 6/6 | 33/53, 62±7% |
| 10-20 GeV | 12/12 | 39/72, 54±6% |
| > 20 GeV | 134/135, 99.3% | 58/80, 72.5±5.0% |

| Tracks pT > 0.8 GeV | W muon | b to mu X |
|---|---|---|
| < 1720 | 30/31 | 31/49, 63±7% |
| 1720-1860 | 30/30 | 30/48, 62±7% |
| 1860-2010 | 32/32 | 33/47, 70±7% |
| 2010-2160 | 30/30 | 33/48, 69±7% |
| > 2160 | 31/31 | 16/35, 46±8% |

The bin numbers are also in out/eff_bins.csv.

## Files
All files are under ~/csa28/exchange/muhlt/studies/iso/2026-12-18-track-iso-ttbar/. Nothing is committed or pushed.
- **Notes.** README.md, marked NOT CHECKED.
- **Code.**
  - code/cands.py is the first-pass code with the TTbar sample, the new classes and only |dz0| 0.05.
  - code/ana.py makes the tables and plots. It checks that every text is at least 24 px at 1920 px width.
  - code/cutspread.py gives the stability of the 99% cut.
  - code/run.sh runs the production.
- **Data for a recomputation.** out/cands_1.csv (odd, all samples, 7322 rows) and out/cands_0.csv (even, W, Z and TTbar, 2584 rows). The columns include tp_motherId, tp_r, pumu_evt, trk_any_pdg, ntrk_pt08 and reliso_dz005.
- **Tables.** out/ana.log, out/eff_cuts.csv, out/eff_bins.csv, out/cutspread.log.
- **Plots.**
  - out/reliso_dz0.05.png is the relative isolation per class in two panels, with log y, x from 0 to 2, an overflow bin, and N, underflow and overflow in the legend.
  - out/eff_vs_pt_dz0.05.png and out/eff_vs_ntrk_dz0.05.png show the efficiency in bins.
- **Pilot.** out/pilot.log and out/cands_1_pilot.csv are from the pilot (one file per sample).

## Commands and key raw output
    source ~/csa28/exchange/muhlt/studies/timing/2026-12-15-two-paths-consistent/code/env.sh; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
    PILOT=1 nice -19 python3 code/cands.py 5 1     -> 271 rows, END ok
    setsid nohup code/run.sh                         -> cands_1.csv 7322 END ok; cands_0.csv 2584 END ok; own track not unique 0 in every file (23:32-23:34 PT)
    nice -19 python3 code/ana.py                     -> "99% cuts, even events: ttbar W muons N = 147 -> 0.7013;  W+Z sample prompt N = 909 -> 0.2264"
    nice -19 python3 code/cutspread.py               -> "TTbar W N 147 largest 6: [0.135, 0.136, 0.152, 0.201, 0.701, 1.191] ... bootstrap 16-84% [0.152, 1.191]"
                                                        "WToMuNu+ZMM prompt N 909 ... 99%: 0.2264, bootstrap 16-84% [0.19, 0.316]"

The jobs used at most 5 processes at nice 19, with the load average about 1.4. Nothing is running now.

**Not done.** There is no independent recomputation, no commit and no push. The trackfit files for TTbar were not made, since isolation does not need them.