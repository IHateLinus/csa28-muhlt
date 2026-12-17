# Muon HLT design and its numbers, as of 17 Dec 2026
CMSSW_20_1_0_pre5, D128, barrel L1 bug fixed, CPU. Odd events, the cuts come from even events. CHECKED means recomputed blind from saved data. Slides decks/muhlt-design-2026-12-17-v1-draft.

## Design
1. L1 tracker muon above 2 GeV. HLT track above 3 GeV within 0.025. Segments in 1 station in barrel and overlap, 2 in the endcap. Track pT.
2. L1 standalone muon. Standalone fit with the beam spot on the segments left by 1. Then the HLT track, search windows twice the 98% ones. Track pT, or the standalone pT when there is no track.
3. No L1. HLT track above 3 GeV with segments in 2 stations everywhere. For the second muon of pairs and the other users. A trigger needs L1 on one muon.
4. Displaced. Segments left by HLT tracks. Standalone pointing to the beam line with 2 stations, then any direction with 3 stations. L1 standalone within 0.6. One Kalman pass without the beam spot. Tracker track searched inwards, added when found.
All. Segments within 12.5 ns. Track chi2/ndof < 2.04 except above 200 GeV. Duplicates removed, 0.2 for a standalone without a track.
Later, in this order. Isolation, GEM, timing, ID and isolation of displaced muons.

## Prompt, PU200, pT > 3 (studies/io-match/2026-12-17-prompt-no-l1, nol1.csv and bypt.csv)
| | N | Release HLT | New, L1 muons only | New, all | New all, release L1 condition |
|---|---|---|---|---|---|
| BsToMuMu 3-4 GeV | 1106 | 48.0% | 55.5% | 62.5% | 54.1% |
| BsToMuMu 4-5 | 762 | 85.8% | 88.6% | 92.0% | 90.3% |
| BsToMuMu 5-10 | 1415 | 93.9% | 95.6% | 97.1% | 96.7% |
| BsToMuMu > 10 | 437 | 94.5% | 98.6% | 99.3% | 98.4% |
| BsToMuMu all | 3720 | 78.7% | 82.6% | 86.0% | 82.9% |
| Z all | 649 | 95.5% | 98.9% | 99.5% | 99.1% |
| BsToMuMu pairs | 1365 | 66.1% | 68.9% | 74.4% | 74.0% |
| Z pairs | 254 | 93.3% | 96.5% | 98.0% | 98.0% |
| fakes per MinBias event | 2750 | 9.4% | 5.9% | 7.1% | 4.7% |
| MinBias events with a pair | 2750 | 0.25% | 0.18% | 0.25% | 0.22% |
CHECKED, the release column and ours with L1 muons before chi2 and duplicate removal (83.6%, 99.1%, 6.6%). NOT CHECKED, all the New columns above.

## Displaced, gun without pileup, pT > 3, start within 50 cm
| dxy | N | Release HLT | New, L1 standalone | New, no L1 | Offline, no L1 |
|---|---|---|---|---|---|
| 0-5 cm | 464 | 0.9% | 76.1% | 96.3% | 99.1% |
| 5-20 | 1344 | 0.0% | 70.5% | 93.5% | 97.7% |
| 20-50 | 2518 | 0.0% | 62.4% | 90.2% | 97.7% |
| all | 4326 | 0.1% | 66.4% | 91.9% | 97.8% |
CHECKED, no L1 and offline. NOT CHECKED, release and L1 standalone. Most that L1 standalone allows, 68%.
Tracker track for 41%. pT spread above 10 GeV, same 2182 muons, standalone 36%, track when found 21%, offline 21%. NOT CHECKED.
MinBias PU200, 5500 events, with L1. 28, 16, 1, 1 events above 3, 5, 10, 20 GeV. NOT CHECKED.

## Prompt and displaced together (studies/io-match/2026-12-17-combined, and overlap.log of prompt-no-l1). NOT CHECKED
- Row 2 keeps an L1 standalone muon without an HLT track. In the displaced gun it takes 2719 of 4326 displaced muons (63%). For true pT above 10 GeV its pT is 0.50 of the true one in the median, spread 60%. The displaced path gives the same muons 1.00 and 22%. Above 30 GeV, 593 of 1048 fall below 20 GeV with the row 2 pT, 28 with the displaced pT.
- The displaced numbers were made on the segments left by HLT tracks only. They hold only if row 2 does not take the segments of muons without a track.
- MinBias. 24 of the 28 displaced candidates are already prompt muons within 0.3, also the only one above 20 GeV. 4 remain, 3 of them with the same pT and direction, so probably one pileup muon used three times.
- OPEN, his word. Proposal, an L1 standalone muon without an HLT track goes to the displaced path. Row 2 without a track adds about 15 of 4369 prompt muons (count before the later steps), they would get the pT without the beam spot.
