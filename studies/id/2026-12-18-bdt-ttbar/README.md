# Prompt-muon ID BDT, third pass with TTbar, 17-18 Dec 2026. NOT CHECKED

Request (A. Yagil, 17 Dec 2026, on the second pass 2026-12-17-bdt-quality): "good on ID. IP is a separate matter. low pT is always hard. take it as it is. ok for upsillons", and on the plan "yes to all".
Same inputs and method as the second pass. New: TTbar (W, b to mu X, c to mu X, pileup muons, fakes), Upsilon muons with mother 13 within 1 cm count as prompt, beam width added to the dxy error.
Nobody has recomputed these numbers independently.

## Bottom line (not checked)
- Muon quality does not separate prompt muons from b or c decay muons in TTbar. At 98% of prompt W/Z the BDT keeps 92.5% of TTbar b to mu X (210/227) and 90.6% of TTbar c to mu X (203/224).
- It separates real muons from fakes. At the same point it keeps 37% of fakes in MinBias (102/274) and in TTbar (142/384), and 76% (220/289) and 80% (149/186) of pileup muons.
- At the same pT the AUC of the two BDTs against TTbar b and c is 0.41 to 0.68 (errors 0.04 to 0.09), mostly within 1 to 2 sigma of 0.5. Against fakes it is 0.74 to 0.87 (out/ptcheck.csv).
- The BDT still costs low-pT prompt muons. Prompt Upsilon is kept at 90.9% (259/285) overall and 74% (36/49) at 3-5 GeV, as low as TTbar b at 3-5 GeV (16/22).
- |dxy|/error with the beam width added: a cut at 3 keeps 99.2% of prompt W/Z, 98.2% of Upsilon, 100% of TTbar W, 27.3% of TTbar b, 25.0% of TTbar c, 25.5% of BsToMuMu b.
- The beam spot (offlineBeamSpot, HLT) is the same in every event of all six samples, TTbar included. x0 0.09 um, y0 0.00 um, z0 0.020 cm, width x 10.93 um, y 5.37 um, sigma z 4.26 cm.

## Open choices for A. Yagil (each can change the result)
1. Class weights. Prompt total 1/2, equal per candidate, so W/Z 0.35, Upsilon 0.10, TTbar W 0.06 of the total. Heavy flavour (TTbar b + c) total 1/4, equal per candidate (b 0.13, c 0.12). Fakes and pileup (MinBias + TTbar) total 1/4, equal per candidate (MinBias 0.13, TTbar 0.12).
2. b and c mothers. b = b meson or b baryon (Bc counted as b). c = open-charm meson or charm baryon. TTbar muons whose mother is a tau (52 even, 53 odd), J/psi (0, 6), phi (0, 1) or has no generator mother (18, 19, e.g. decay in flight) are left out and counted.
3. TTbar fakes follow the MinBias rule (no signal-event muon, |trk_any_pdg| not 13). 156 of the 384 odd TTbar fakes are hadrons of the ttbar interaction itself (trk_any_evt 0). In MinBias that is 2 of 274.
4. The SA pT pull stays among the candidate inputs. It is missing for every TTbar, WToMuNu and Upsilon candidate (no muons.npz table), so whether it is present follows the sample. Not selected. It is in the all-inputs BDT.
5. Inputs selected on the odd half, the same half the results come from (as before).
6. TTbar W has 154 odd candidates. Its 98% and 99% thresholds sit 3 and 1 candidates from the end.
7. dxy is relative to (0,0), not the beam spot position (0.09 um away). The width is read per event. It is the same in all events.
8. Plot text is checked to be at least 24 px with the plot 960 px wide, stricter than 24 px at 1920.

## Definitions
- Samples PU200, CMSSW_20_1_0_pre5, probe-v15-prod-v1. WToMuNu 1000 events, ZMM 853, BsToMuMu 5089, MinBias 5500, Upsilon1S 309, TTbar 3000 (RelValTTbar_14TeV, D128, 30 files, not in sa.cc.paths(), passed to the build directly). Even events train, odd test.
- Candidates as the second pass (build.py, same matching calls as nol1.one). The 12394 candidates of the five earlier samples are identical to the second pass in every column. TTbar adds 2801.
- TTbar track-fit files made with the unchanged one() of io-match/2026-12-17-sa-with-track/code/trackfit.py into out/trackfit (30 files, 1826017 tracks, 62469 of them from the pilot file). The other five samples are linked from 2026-12-17-bdt-quality/out/trackfit.
- Classes (lib.CLS_DOC). prompt = W/Z candidate with mother |id| 23, 24, or 13 with production radius < 1 cm. ups = Upsilon1S with mother 553, or 13 within 1 cm. ttW = TTbar with mother 24. ttb, ttc = TTbar with b-hadron or open-charm mother. fakepu, ttfakepu = MinBias or TTbar candidate with no signal-event muon (trk_tp < 0), pileup muon if |trk_any_pdg| = 13, else fake. b = BsToMuMu with b-hadron mother (shown, not trained). tt13 = TTbar mother 13, left out (125 even, 140 odd, all within 1 cm). ttother left out (above).
- Training: prompt = prompt + ups + ttW. Non-prompt = ttb + ttc + fakepu + ttfakepu.
- Counts even/odd: prompt W/Z 909/965 (strict 441/464), Upsilon 250/285 (odd: 128 mother 553, 157 mother 13), TTbar W 147/154, TTbar b 255/227, TTbar c 234/224, BsToMuMu b 3218/3277, MinBias fakes and pileup 626/563 (odd 289 pileup muons, 274 fakes), TTbar fakes and pileup 576/570 (odd 186 pileup muons, 384 fakes).
- Inputs, model, forward rule and errors as in 2026-12-17-bdt-quality/README.md.
- |dxy|/error' = |dxy| / sqrt(err^2 + (wx sin phi)^2 + (wy cos phi)^2), wx, wy from offlineBeamSpot of the same event (out/beamspot.csv), phi the track phi.

## Files
- code/trackfit_tt.py, code/beamspot.py, code/build.py (out/cands_build.csv), code/lib.py, code/bdt.py (out/cands.csv with classes, beam spot and both BDT scores for all 15195 candidates, both halves; scores of even candidates are on the training half), code/dxy.py, code/ptcheck.py, code/dists.py.
- out/selection.json, working_points.csv, bins_98.csv (also the chi2 cut in the same bins), drop_one.csv, dxy_eff.csv, ptcheck.csv, dist_counts.csv, beamspot.csv. Logs out/*.log.
- Plots out/roc_{wz,ttw}_{ttb,ttc,bs,mbpu,ttpu,mbfake,ttfake}[_zoom].png (x = prompt W/Z or TTbar W efficiency), out/dist_<input>.png, out/dist_sdxy_bs.png.
- Commands: `source .../timing/2026-12-15-two-paths-consistent/code/env.sh`, then at nice 19, 1 thread per process: `code/trackfit_tt.py 4`, `code/beamspot.py 2`, `code/build.py 4`, `code/bdt.py`, `code/dxy.py`, `code/ptcheck.py`, `code/dists.py`.
