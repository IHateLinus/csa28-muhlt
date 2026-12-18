17:13 PT, 17 Dec 2026. Model Opus 5.5 (claude-opus-5-5). how-ayagil-works SKILL.md is 19932 bytes, dated 1 Jan 1980 (the synced copy carries no real date). I loaded how-ayagil-works, performance-comparison-method and code-and-jobs.

# Track isolation of HLT muon candidates, PU200. NOT CHECKED

Nothing here has been recomputed independently. The per-candidate tables needed for that check are saved.

**Bottom line**
- Prompt muons from W and Z pass a loose cut almost completely. With relative isolation < 0.5, 463 of 464 pass at every |Δz0|.
- The tighter |Δz0| = 0.05 cm keeps the prompt efficiency and rejects the most non-prompt muons. So the cut can stay loose and still reject something.
- Weak spot 1. The b-decay sample is BsToMuMu, and its muons are intrinsically isolated. A Bs→μμ decay has no other products, and only 14 of 3277 b-decay muons have the partner Bs muon in the cone. So 95% of them pass < 0.5 at |Δz0| < 0.1. This sample cannot judge rejection of b→μX. It is not a semileptonic sample.
- Weak spot 2. W and Z give almost no prompt muons below 10 GeV. In 3-5 GeV there are W 0 and Z 1, in 5-10 GeV W 6 and Z 2. The prompt efficiency at low pT is not measured here.
- Against the track-count stand-in I see no dependence. Every bin is 100% except one W muon at < 0.5 (30/31 in the 1930-2090 bin). The bins hold only 19 to 73 muons, so a dependence of a few % cannot be seen.

## Open choices for A. Yagil (each can change a number)
1. **Prompt uses only tp_motherId ±23/±24, as asked.** More than half of the matched W and Z muons have tp_motherId ±13 (W 165, Z 336). All of them were produced at r < 0.1 cm, so they are the same prompt muons after a generator copy or FSR step. Their isolation is the same. At Δz0 0.1 and < 0.5, 163/165 and 334/336 pass, against 159/160 and 304/304 for the strict prompt. Including them would roughly triple the prompt statistics.
2. **MinBias classes.**
   - "Pileup muon" means no tp and a pumu with bx 0 within ΔR < 0.05. pumu also lists the muons of the hard interaction.
   - "Fake" means no tp and no such pumu.
   - 3 MinBias candidates matched to a tp_ are left out.
3. **BsToMuMu candidates without a b-hadron tp are left out.** There are 853, of which 839 have no tp at all.
4. **99% cut.**
   - It is the 99% quantile of W+Z strict prompt in even events (N = 441, all pT), applied to odd events.
   - The cuts are 0.226, 0.259 and 0.286 for Δz0 0.05, 0.1 and 0.2 cm.
5. **Track-count bins** are the prompt quintiles rounded to 10: <1690, 1690-1820, 1820-1930, 1930-2090, >2090.

## Definitions
- **Data.** probe/t ntuples, PU200, CMSSW_20_1_0_pre5, odd events only. Events: WToMuNu 500 (10 files), ZMM 442 (10), BsToMuMu 2542 (45), MinBias 2750 (55).
- **Muon candidates.** These come from `one()` of nol1.py with your stations rule and |eta| < 2.4. Each candidate's own track is found by event and equal float32 pT, and that match was ambiguous for 0 of 5928 candidates.
- **Relative isolation.** Sum of track pT over tracks with pT > 0.8, ΔR < 0.3 and |trk_dz − z0(muon)| < Δz0, muon track excluded, divided by the muon track pT.
- **Prompt.** tp_motherId ±23/±24.
- **b decay.** A b-hadron mother (5xx or 5xxx). The ids found are ±531 (3241), ±511 (18), ±521 (16), 5232 (1) and 5122 (1). Charm ids (4xx, −4122) are not counted as b.
- **Stand-in for the number of vertices.** Tracks with pT > 0.8 in the event. Every plot says so.
- **Errors.** Tables use binomial errors. Plots use 68% Clopper-Pearson.

tp_motherId of the matched tp (−999999 means no tp), odd events:
- WToMuNu: none 139, −13 92, 24 91, 13 73, −24 69, 421 1, −411 1. Classes: prompt 160, not classified 306.
- ZMM: 23 304, 13 171, −13 165, none 124, ±521 2. Classes: prompt 304, not classified 462.
- BsToMuMu: ±531 3241, none 839, ±511 18, ±521 16, ±411 7, 0 2, 5232/5122/443/421/15/−421/−4122 1 each. Classes: b decay 3277, not classified 853.
- MinBias: none 563, 411/0/−421 1 each. Classes: pileup 278, fake 285, not classified 3.

## Efficiency of relative isolation < cut (passed, %, binomial error), odd events

**|Δz0| < 0.05 cm** (99% prompt cut = 0.226)

| Class | N | < 0.1 | < 0.2 | < 0.3 | < 0.5 | < 1.0 | < 0.226 |
|---|---|---|---|---|---|---|---|
| W prompt | 160 | 157, 98.1±1.1 | 159, 99.4±0.6 | 159, 99.4±0.6 | 159, 99.4±0.6 | 160, 100 | 159, 99.4±0.6 |
| Z prompt | 304 | 298, 98.0±0.8 | 303, 99.7±0.3 | 304, 100 | 304, 100 | 304, 100 | 304, 100 |
| b decay (Bs→μμ) | 3277 | 2793, 85.2±0.6 | 2930, 89.4±0.5 | 3081, 94.0±0.4 | 3185, 97.2±0.3 | 3256, 99.4±0.1 | 2979, 90.9±0.5 |
| MinBias pileup muon | 278 | 176, 63.3±2.9 | 182, 65.5±2.9 | 198, 71.2±2.7 | 225, 80.9±2.4 | 258, 92.8±1.5 | 191, 68.7±2.8 |
| MinBias fake | 285 | 169, 59.3±2.9 | 170, 59.6±2.9 | 176, 61.8±2.9 | 197, 69.1±2.7 | 236, 82.8±2.2 | 172, 60.4±2.9 |

**|Δz0| < 0.1 cm** (99% prompt cut = 0.259)

| Class | N | < 0.1 | < 0.2 | < 0.3 | < 0.5 | < 1.0 | < 0.259 |
|---|---|---|---|---|---|---|---|
| W prompt | 160 | 153, 95.6±1.6 | 157, 98.1±1.1 | 158, 98.8±0.9 | 159, 99.4±0.6 | 160, 100 | 157, 98.1±1.1 |
| Z prompt | 304 | 297, 97.7±0.9 | 302, 99.3±0.5 | 304, 100 | 304, 100 | 304, 100 | 304, 100 |
| b decay (Bs→μμ) | 3277 | 2579, 78.7±0.7 | 2761, 84.3±0.6 | 2957, 90.2±0.5 | 3120, 95.2±0.4 | 3241, 98.9±0.2 | 2884, 88.0±0.6 |
| MinBias pileup muon | 278 | 149, 53.6±3.0 | 156, 56.1±3.0 | 180, 64.7±2.9 | 210, 75.5±2.6 | 247, 88.8±1.9 | 169, 60.8±2.9 |
| MinBias fake | 285 | 161, 56.5±2.9 | 162, 56.8±2.9 | 169, 59.3±2.9 | 194, 68.1±2.8 | 232, 81.4±2.3 | 166, 58.2±2.9 |

**|Δz0| < 0.2 cm** (99% prompt cut = 0.286)

| Class | N | < 0.1 | < 0.2 | < 0.3 | < 0.5 | < 1.0 | < 0.286 |
|---|---|---|---|---|---|---|---|
| W prompt | 160 | 149, 93.1±2.0 | 156, 97.5±1.2 | 158, 98.8±0.9 | 159, 99.4±0.6 | 160, 100 | 158, 98.8±0.9 |
| Z prompt | 304 | 295, 97.0±1.0 | 302, 99.3±0.5 | 304, 100 | 304, 100 | 304, 100 | 304, 100 |
| b decay (Bs→μμ) | 3277 | 2235, 68.2±0.8 | 2482, 75.7±0.7 | 2764, 84.3±0.6 | 3022, 92.2±0.5 | 3200, 97.7±0.3 | 2735, 83.5±0.6 |
| MinBias pileup muon | 278 | 122, 43.9±3.0 | 128, 46.0±3.0 | 158, 56.8±3.0 | 197, 70.9±2.7 | 241, 86.7±2.0 | 148, 53.2±3.0 |
| MinBias fake | 285 | 136, 47.7±3.0 | 136, 47.7±3.0 | 151, 53.0±3.0 | 176, 61.8±2.9 | 217, 76.1±2.5 | 147, 51.6±3.0 |

What the Δz0 scan means:
- A wider |Δz0| collects more pileup tracks. Prompt efficiency at < 0.1 drops from 98.1% to 95.7% (W+Z) between Δz0 0.05 and 0.2.
- Non-prompt muons pass less often at wider Δz0, because they pick up more tracks.
- At < 0.5 the prompt efficiency is the same for all three Δz0 values (463/464).

## Prompt efficiency against the track count and muon pT
The full list is in out/ana.log and out/eff_bins.csv. Every bin is 100% except these:
- At < 0.5, W 30/31 in the 1930-2090 bin, at every Δz0.
- At the 99% cut, W 18/19 (<1690) and 32/33 (1820-1930) at Δz0 0.1, and W 18/19 (<1690) at Δz0 0.2.
- Against pT, W is 125/126 above 20 GeV at < 0.5, and 124/126 at the 99% cut for Δz0 0.1 and 0.2. The 10-20 GeV W bin is 27/28 at Δz0 0.1 with the 99% cut.
- Muons per bin: W 19 to 42, Z 52 to 73. Against pT, W is 0/6/28/126 and Z 1/2/20/281 in the bins 3-5, 5-10, 10-20, >20 GeV.

## Diagnostics
- **Better stand-in.** I counted the distinct simulated interactions that have a matched track (trk_any_evt, bx 0). Its correlation with the track count is 0.605, at 13.1 tracks per interaction. I report it beside and did not use it.
- **Duplicate of the muon track inside the cone** (ΔR < 0.01, pT within 10%): 3 of 5928.

## Plots
All in /home/users/yagil/csa28/exchange/muhlt/studies/iso/2026-12-17-track-iso/out/ and checked by eye.
- reliso_dz0.05.png, reliso_dz0.1.png, reliso_dz0.2.png show the distributions per class. They have log y, x from 0 to 2, an overflow bin, and under/overflow counts in the legend. Underflow is 0 for every class.
- eff_vs_ntrk_dz{0.05,0.1,0.2}.png and eff_vs_pt_dz{0.05,0.1,0.2}.png each have two panels, < 0.5 and the 99% cut. W and Z are drawn separately with k/N on every point, and empty bins are marked N=0.
- Fonts are 24 px or more at 1920 width.

## Files
- /home/users/yagil/csa28/exchange/muhlt/studies/iso/2026-12-17-track-iso/README.md has the definitions, open choices, tables and commands, marked NOT CHECKED.
- code/cands.py writes the per-candidate table.
- code/ana.py makes the tables and plots.
- out/cands_1.csv (odd events, 5928 candidates) and out/cands_0.csv (even events, W and Z, 1177 candidates) are the data for a recomputation.
- out/eff_cuts.csv, out/eff_bins.csv, and logs out/cands_{0,1}.log and out/ana.log.

## Commands and key raw output
```
source ~/csa28/exchange/muhlt/studies/timing/2026-12-15-two-paths-consistent/code/env.sh; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
nice -19 python3 code/cands.py 3 1     -> "wrote .../cands_1.csv 5928 END ok"  (120 files, about 1 min, 150 MB per process)
SAMPLES='WToMuNu ZMM' nice -19 python3 code/cands.py 3 0  -> "wrote .../cands_0.csv 1177 END ok"
nice -19 python3 code/ana.py -> "== 99% prompt cut, even events, W+Z prompt N = 441 {'0.05': 0.2264, '0.1': 0.2587, '0.2': 0.2861}"
  "b decay: partner b-decay candidate in cone (dR<0.3, dz<0.1): 14 of 3277"
```
Both jobs ran detached at nice 19, 3 processes each, with the machine load average below 1.

## Not done and silent assumptions
- **Missing chi2 files.** WToMuNu has no trackfit files, and `one()` loads one for the chi2/ndof column. I wrapped `one()` so that a missing file gives chi2 = nan. That column is not used here, and the wrap is marked FIXME with a warning in the log.
- **Even events.** I read even events of W and Z only, to derive the 99% cut on the other half of the events.
- **Not committed.** Nothing is committed or pushed. Nothing was deleted, and the pilot file out/cands_1_pilot.csv is still there. I did not touch the ID.
- **Asked for a check: no.** A fresh agent recomputing the tables from out/cands_*.csv was not launched. That needs A. Yagil's word.