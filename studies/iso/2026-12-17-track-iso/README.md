# Track isolation of HLT muon candidates, PU200. NOT CHECKED

A. Yagil, 17 Dec 2026: "ISO: sum of track pT within ΔR < 0.3 of the muon, tracks with pT > 0.8 GeV, within |Δz0| of the muon's z0, muon track excluded. Report the sum divided by the muon track pT. Scan |Δz0| at 0.05, 0.1, 0.2 cm. Show prompt and non-prompt, and against the number of vertices. Keep the cut loose."

Nothing here is checked by an independent recomputation yet.

## Definitions
- Data. Ntuples probe/t, PU200, CMSSW_20_1_0_pre5, odd events (evt%2==1). Samples WToMuNu (10 files), ZMM (10), BsToMuMu (45), MinBias (55).
- Muon candidate. HLT track pT > 3 GeV, |eta| < 2.4, muon segments in >= 1 station for |eta| < 1.24 and >= 2 stations above (one() of io-match/2026-12-17-prompt-no-l1/code/nol1.py). Own track found in the ntuple by event and equal float32 pT. Not unique in 0 of 5928 cases.
- Relative isolation = sum of pT of ntuple tracks with pT > 0.8 GeV, ΔR < 0.3 to the muon track, |z0(track) - z0(muon)| < Δz0 (trk_dz), muon track excluded, divided by muon track pT. Δz0 = 0.05, 0.1, 0.2 cm.
- Classes (trk_tp of the own track, tp_motherId of that tp).
  - prompt = WToMuNu or ZMM, tp_motherId |id| 24 or 23.
  - b decay = BsToMuMu, tp_motherId a b hadron (|id| digit pattern 5xx or 5xxx). Ids found: ±531 3241, ±511 18, ±521 16, 5232 1, 5122 1.
  - MinBias pileup muon = MinBias, no tp, a pileup muon (pumu, bx 0) within ΔR < 0.05.
  - MinBias fake = MinBias, no tp, no pileup muon within ΔR < 0.05.
  - Everything else is left out and counted below.
- Stand-in for the number of vertices = number of tracks with pT > 0.8 GeV in the event (all ntuple tracks). Bins = prompt quintiles rounded to 10.
- 99% cut = 99% quantile of relative isolation of W+Z prompt muons in even events (N = 441). Applied to odd events.
- Errors. Tables: binomial sqrt(p(1-p)/N). Plots: 68% Clopper-Pearson.

## Open choices for A. Yagil
1. Prompt uses only tp_motherId ±23/±24, as asked. More than half of the matched W/Z muons have tp_motherId ±13 (W 165, Z 336), all with production vertex r < 0.1 cm, so they are the same prompt muons after a generator copy or FSR step. Their isolation is the same (Δz0 0.1, reliso < 0.5: 163/165 and 334/336, strict prompt 159/160 and 304/304). Adding them would triple the prompt statistics.
2. MinBias candidates matched to a tp_ (3) are left out. Pileup-muon match is ΔR < 0.05 to any pumu with bx 0 (pumu also lists muons of the hard interaction).
3. BsToMuMu candidates without a b-hadron tp (853, of which 839 with no tp) are left out. They are fakes or pileup in Bs events.
4. The 99% cut is taken on W+Z prompt together, all pT.

## Class content, odd events
== class content, odd events ==
WToMuNu candidates 466 {'none': 306, 'prompt': 160}
   tp_motherId of the matched tp (-999999 = no tp): [(139, '-999999'), (92, '-13'), (91, '24'), (73, '13'), (69, '-24'), (1, '421'), (1, '-411')]
ZMM candidates 766 {'none': 462, 'prompt': 304}
   tp_motherId of the matched tp (-999999 = no tp): [(304, '23'), (171, '13'), (165, '-13'), (124, '-999999'), (1, '521'), (1, '-521')]
BsToMuMu candidates 4130 {'bdecay': 3277, 'none': 853}
   tp_motherId of the matched tp (-999999 = no tp): [(1628, '531'), (1613, '-531'), (839, '-999999'), (11, '-511'), (10, '-521'), (7, '511'), (6, '521'), (4, '-411'), (3, '411'), (2, '0'), (1, '5232'), (1, '5122'), (1, '443'), (1, '421'), (1, '15'), (1, '-421'), (1, '-4122')]
MinBias candidates 566 {'fake': 285, 'none': 3, 'pileup': 278}
   tp_motherId of the matched tp (-999999 = no tp): [(563, '-999999'), (1, '411'), (1, '0'), (1, '-421')]
candidates with a second track within dR<0.01 and pT within 10% in the cone: 3 of 5928

## Efficiency of relative isolation < cut, odd events (pass, efficiency, binomial error)

== 99% prompt cut, even events, W+Z prompt N = 441 {'0.05': 0.2264, '0.1': 0.2587, '0.2': 0.2861}
== |dz0| < 0.05 cm: efficiency of reliso < cut, pass/N, eff +- binomial error ==
class | N | < 0.1 | < 0.2 | < 0.3 | < 0.5 | < 1.0 | < 0.226 (99% even prompt)
W prompt | 160 | 157 98.1+-1.1% | 159 99.4+-0.6% | 159 99.4+-0.6% | 159 99.4+-0.6% | 160 100.0+-0.0% | 159 99.4+-0.6%
Z prompt | 304 | 298 98.0+-0.8% | 303 99.7+-0.3% | 304 100.0+-0.0% | 304 100.0+-0.0% | 304 100.0+-0.0% | 304 100.0+-0.0%
b decay | 3277 | 2793 85.2+-0.6% | 2930 89.4+-0.5% | 3081 94.0+-0.4% | 3185 97.2+-0.3% | 3256 99.4+-0.1% | 2979 90.9+-0.5%
MinBias pileup muon | 278 | 176 63.3+-2.9% | 182 65.5+-2.9% | 198 71.2+-2.7% | 225 80.9+-2.4% | 258 92.8+-1.5% | 191 68.7+-2.8%
MinBias fake | 285 | 169 59.3+-2.9% | 170 59.6+-2.9% | 176 61.8+-2.9% | 197 69.1+-2.7% | 236 82.8+-2.2% | 172 60.4+-2.9%
W+Z prompt | 464 | 455 98.1+-0.6% | 462 99.6+-0.3% | 463 99.8+-0.2% | 463 99.8+-0.2% | 464 100.0+-0.0% | 463 99.8+-0.2%
== |dz0| < 0.1 cm: efficiency of reliso < cut, pass/N, eff +- binomial error ==
class | N | < 0.1 | < 0.2 | < 0.3 | < 0.5 | < 1.0 | < 0.259 (99% even prompt)
W prompt | 160 | 153 95.6+-1.6% | 157 98.1+-1.1% | 158 98.8+-0.9% | 159 99.4+-0.6% | 160 100.0+-0.0% | 157 98.1+-1.1%
Z prompt | 304 | 297 97.7+-0.9% | 302 99.3+-0.5% | 304 100.0+-0.0% | 304 100.0+-0.0% | 304 100.0+-0.0% | 304 100.0+-0.0%
b decay | 3277 | 2579 78.7+-0.7% | 2761 84.3+-0.6% | 2957 90.2+-0.5% | 3120 95.2+-0.4% | 3241 98.9+-0.2% | 2884 88.0+-0.6%
MinBias pileup muon | 278 | 149 53.6+-3.0% | 156 56.1+-3.0% | 180 64.7+-2.9% | 210 75.5+-2.6% | 247 88.8+-1.9% | 169 60.8+-2.9%
MinBias fake | 285 | 161 56.5+-2.9% | 162 56.8+-2.9% | 169 59.3+-2.9% | 194 68.1+-2.8% | 232 81.4+-2.3% | 166 58.2+-2.9%
W+Z prompt | 464 | 450 97.0+-0.8% | 459 98.9+-0.5% | 462 99.6+-0.3% | 463 99.8+-0.2% | 464 100.0+-0.0% | 461 99.4+-0.4%
== |dz0| < 0.2 cm: efficiency of reliso < cut, pass/N, eff +- binomial error ==
class | N | < 0.1 | < 0.2 | < 0.3 | < 0.5 | < 1.0 | < 0.286 (99% even prompt)
W prompt | 160 | 149 93.1+-2.0% | 156 97.5+-1.2% | 158 98.8+-0.9% | 159 99.4+-0.6% | 160 100.0+-0.0% | 158 98.8+-0.9%
Z prompt | 304 | 295 97.0+-1.0% | 302 99.3+-0.5% | 304 100.0+-0.0% | 304 100.0+-0.0% | 304 100.0+-0.0% | 304 100.0+-0.0%
b decay | 3277 | 2235 68.2+-0.8% | 2482 75.7+-0.7% | 2764 84.3+-0.6% | 3022 92.2+-0.5% | 3200 97.7+-0.3% | 2735 83.5+-0.6%
MinBias pileup muon | 278 | 122 43.9+-3.0% | 128 46.0+-3.0% | 158 56.8+-3.0% | 197 70.9+-2.7% | 241 86.7+-2.0% | 148 53.2+-3.0%
MinBias fake | 285 | 136 47.7+-3.0% | 136 47.7+-3.0% | 151 53.0+-3.0% | 176 61.8+-2.9% | 217 76.1+-2.5% | 147 51.6+-3.0%
W+Z prompt | 464 | 444 95.7+-0.9% | 458 98.7+-0.5% | 462 99.6+-0.3% | 463 99.8+-0.2% | 464 100.0+-0.0% | 462 99.6+-0.3%

## Prompt efficiency against the track count and muon pT
Full list in out/ana.log and out/eff_bins.csv. Every bin is 100% except W at reliso < 0.5: 30/31 in the 1930-2090 track bin and 125/126 above 20 GeV, and at the 99% cuts 0 (Δz0 0.05), 2 (0.1) and 1 (0.2) more W muons fail. With 19 to 73 muons per bin, no dependence on the track count can be seen at the level of a few %.
W/Z give almost no prompt muons below 10 GeV (3-5 GeV: W 0, Z 1. 5-10 GeV: W 6, Z 2). The low-pT prompt efficiency is not measured here.

## Diagnostics
- Stand-in check. Track count against the number of simulated interactions with a matched track (trk_any_evt, bx 0): correlation 0.605 over all candidates, 13.1 tracks per interaction. Reported beside, not used.
- Duplicate of the muon track in the cone (ΔR < 0.01, pT within 10%): 3 of 5928.
- Bs partner muon. Only 14 of 3277 b-decay muons have the other Bs muon candidate in the cone. Bs→μμ muons have no other decay products, so this sample gives isolated b-decay muons. It is not a semileptonic b→μX sample.

## Files
- code/cands.py (per-candidate table), code/ana.py (tables and plots).
- out/cands_1.csv (odd, all samples, one row per candidate), out/cands_0.csv (even, W and Z, for the 99% cut). These are the data for a recomputation.
- out/eff_cuts.csv, out/eff_bins.csv, out/ana.log.
- out/reliso_dz{0.05,0.1,0.2}.png, out/eff_vs_ntrk_dz*.png, out/eff_vs_pt_dz*.png.

## Commands
    source ~/csa28/exchange/muhlt/studies/timing/2026-12-15-two-paths-consistent/code/env.sh
    export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
    nice -19 python3 code/cands.py 3 1                       # about 1 min
    SAMPLES='WToMuNu ZMM' nice -19 python3 code/cands.py 3 0
    nice -19 python3 code/ana.py
