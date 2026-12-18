# muhlt, where things stand, written 17 Dec 2026 18:21 PT

## The design is settled (DESIGN.md, slides decks/muhlt-design-2026-12-17-v2-draft, 4 slides)
- Prompt: L1 tracker muon with HLT track and segments, L1 standalone muon with beam spot fit then HLT track, HLT track with segments in 2 stations without L1. Track chi2/ndof < 2.04 except above 200 GeV, duplicates removed.
- Displaced: segments left by HLT tracks, standalone fits, L1 standalone within 0.6, Kalman fit without beam spot, tracker track added when found.
- Joining rule B, your choice 17:03 PT: a muon with an HLT track wins, displaced muons within 0.3 of one are dropped, L1 standalone muons without a track are not used.

| PU200, pT > 3 | N | Release HLT | New design |
|---|---|---|---|
| BsToMuMu muons found | 3720 | 78.7% | 86.2% |
| Z muons found | 649 | 95.5% | 99.5% |
| fakes per MinBias event | 2750 | 9.4% | 7.1% |
| displaced gun muons found, with L1 standalone | 4326 | 0.1% | 66.3% |
Checked by a blind recompute (reviews/check-final-2026-12-17), all totals. Not checked: pT bins under rule B, the column with the release L1 condition, pairs.

## ID, isolation, impact parameter, first passes. NOT CHECKED
- ID from muon quality only removes fakes: at 98% of W/Z muons it keeps 33% of fakes, against 90% for the chi2 cut. It does not remove b or pileup muons, which are real muons. You said "good on ID".
- Impact parameter is a separate output. The dxy error in our tracks has no beam width (10.9 x 5.4 um). With it, |dxy|/error < 3 keeps 99.2% of W/Z and 25.5% of b muons.
- Isolation: |dz0| < 0.05 cm is best. Relative isolation 0.5 is too loose. The cut that keeps 99% of W/Z is 0.23.
- Both need a b to mu X sample. BsToMuMu muons are isolated and carry no b-jet.

## Running overnight
- ttbar: 30 files of RelValTTbar_14TeV PU200 D128 copying since 18:06 PT (about 33 MB/s, about 4 hours), probe ntuple jobs start as files arrive (8 at a time). Logs /ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5/logs/copy-ttbar-v1-[abc].log and /ceph/users/yagil/muhlt/probe-v15-prod-v1/ttbar-v1-production.log.

## Open, your word
1. Isolation choices: muons with mother +-13 as prompt, and which relative isolation cut (0.23 or other).
2. When ttbar is done: rerun ID and isolation with b to mu X as the non-prompt class, then one blind check of both.
3. A fresh reader for the four v2 design slides.
4. Later, as decided: GEM test, timing, displaced ID and isolation.
