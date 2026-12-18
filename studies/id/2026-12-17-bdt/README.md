# Prompt-muon ID BDT, 17 Dec 2026. NOT CHECKED

Request (A. Yagil, 17 Dec 2026): "ID: a small BDT for prompt muons, isolation not among its inputs so ID and isolation stay two outputs and the path decides. Prompt (W, Z, DY) against non-prompt (b, c decays, fakes), trained on even, tested on odd. Small statistics are enough."
No isolation and no variable built from other tracks among the inputs.

## Bottom line (not checked)
- The two samples barely overlap in pT. Prompt W/Z muons have median 35 GeV, with 1 (odd half) below 5 GeV. b muons have median 5.3 GeV and fakes and pileup muons median 3.7 GeV.
- The free BDT picks |dxy|, |dxy|/error, muon stations. |dxy| divided by |dxy|/error is the dxy error, which goes as 1/pT, so this BDT partly learns pT. At 98% prompt it keeps 8.1% of b and 7.8% of fakes and pileup overall, but its b efficiency goes from 1.6% (3-5 GeV) to 32% (above 20 GeV), and it keeps only 4 of 8 prompt muons at 5-10 GeV.
- Without |dxy| (inputs |dxy|/error, stations, hits, chi2/ndof, pixel hits) the BDT is flat in pT. At 98% prompt it keeps 36.5% of b and 63% of fakes and pileup, and the same 33 to 40% of b in each pT bin.
- With prompt and b both above 10 GeV, at 98% prompt, b efficiency is 21% (with |dxy|), 33% (without), 95% (chi2/ndof alone).
- The current chi2/ndof < 2.04 cut keeps 100% of prompt (464/464), 98.8% of b and 94.1% of fakes and pileup.
- Fakes and pileup above 10 GeV are 8 candidates in the odd half, too few to tell.

## Open choices for A. Yagil (each can change the result)
1. Prompt = tp_motherId |id| 23 or 24 only (literal reading). In W/Z samples half of the matched muons have motherId +-13 (the muon after radiation). They are left out of training and shown as a second prompt test ("prompt, muon mother").
2. b class = BsToMuMu candidates with a b-hadron mother only. BsToMuMu pileup muons (579) and fakes (1055), and charm, J/psi, tau mothers (22) are left out. Fakes and pileup muons from BsToMuMu, WToMuNu, ZMM samples could triple that class.
3. MinBias fake/pileup = no signal-event muon. Pileup muon = |trk_any_pdg| 13 (hit-association), fake = anything else. 569 of 601 pileup muons agree with a pumu within 0.05. 4 MinBias candidates with a hard-event muon are left out.
4. Class weights in training: prompt 1/2, b 1/4, fakes and pileup 1/4.
5. Whether |dxy| is allowed as an input given the pT mismatch (main vs noadxy). No pT reweighting (prompt has too few muons below 10 GeV for it).
6. Working-point thresholds are set on the odd prompt muons themselves.
7. dxy is unsigned, from the HLT track, relative to (0,0). The beam spot of this MC is at (0,0) (fit of prompt dxy against phi gives 0).
8. Selection metric: weighted AUC on the odd half, add a variable if its gain > 2 sigma of a paired bootstrap.

## Definitions
- Samples PU200, CMSSW_20_1_0_pre5, probe-v15-prod-v1 ntuples: WToMuNu (1000 events), ZMM (853), BsToMuMu (5089), MinBias (5500). Even events train, odd test.
- Candidates: HLT tracks pT > 3, |eta| < 2.4, matched to muon segments, stations >= 1 for |eta| < 1.24 and >= 2 above (nol1.one of io-match/2026-12-17-prompt-no-l1). No chi2 cut. Joined to the ntuple track by event and float32 pT (no failure), and to the HLT track fit file (chi2, hits, pixel, lost, dxy error).
- WToMuNu track fit file was missing, made with the unchanged trackfit.py one() (code/trackfit_w.py).
- BDT sklearn HistGradientBoosting, 100 trees, depth 3, learning rate 0.1, no early stopping.
- Errors 68% Clopper-Pearson.

## Counts (candidates, even / odd)
prompt 441/464, prompt muon mother 468/501, b 3218/3277, fakes and pileup 626/563 (pileup muons 289, fakes 274 in odd).

## Files
- code/build.py makes out/cands.csv (one row per candidate, all truth columns). code/bdt.py [main|noadxy] trains and writes out/working_points*.csv, bins_98*.csv, drop_one*.csv, selection*.json, test_scores*.csv, roc_*.png. code/pt10.py writes out/pt10.log. Logs out/bdt_main.log, out/bdt_noadxy.log, out/classes.log, out/look.log.
