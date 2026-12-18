# Prompt and displaced together. 17 Dec 2026. NOT CHECKED
code/gunprompt.py, what the prompt path does with the displaced gun. The L1 standalone muons without an HLT track take 2719 of 4326 displaced muons, with half their pT above 10 GeV.
code/options.py, two rules to join the paths (A. Yagil, 17 Dec, "proposed fix is one option. another may be we drop any of the SA ones that in-out found a track for. ... check?").
A, every L1 standalone muon without an HLT track goes to the displaced path. B, muons with a track win, the displaced path runs as measured, prompt standalones without a track are dropped.
They differ only by standalones without a track that the displaced path misses.
Displaced gun, 4326. A 2970, B 2906. The 64 that only A keeps are at true pT 3-10 GeV (63) and 10-30 (1).
Prompt, odd. Found only by a standalone without a track, BsToMuMu 9 of 3720 (4 to 14 GeV), Z 5 of 649 (11 to 122 GeV). A keeps them. B keeps them if the displaced path finds them, not measured (displaced path not run on these samples).
MinBias, odd. 3 fakes among the standalones without a track, all with a displaced candidate near. No difference in fakes.

## Check of rule B on the prompt muons, 16:10 PT. NOT CHECKED
A. Yagil, 17 Dec, "yes and check". The displaced path run on BsToMuMu and ZMM (code/sig_cands.py, runsig.sh, check14.py, out/check14.log). Of the 14 prompt muons that only a standalone without a track finds, it finds 13 within 0.3 with an L1 standalone muon within 0.6. All 5 Z muons (11 to 122 GeV), 8 of 9 BsToMuMu. The one lost is at 4.2 GeV, its displaced candidate has no L1 standalone muon within 0.6.
So rule B loses 1 prompt muon of 4369 and 64 low pT displaced muons of 4326 against rule A, with the same fakes. These 13 muons get the pT without the beam spot, Z 24.8 for 35.7, 62.3 for 45.3, 144.9 for 122.4.
