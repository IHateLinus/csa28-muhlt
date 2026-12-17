# Displaced muons, second pass and offline Kalman fit as benchmark. 16 Dec 2026. NOT CHECKED
Decided by A. Yagil, 16 Dec, "we should absolutely use the offline displaced as benchmark", "on the 2 pT values. sure lets keep them", "we need to compare turn-on curves w KF ones", "can we add a more generalized pair finding and use it for displaced as a 2nd pass? using only leftover segments??"
code/gen.py general fit and pair finding. code/derive.py its windows, even gun events. code/offline_cfg.py offline standAloneMuons and displacedStandAloneMuons, release settings. code/count.py muons found and above a cut, odd events. code/plot.py turn-on curves. code/rate2.py and code/kfrate.py MinBias, pileup 200, 5500 events. code/prompt_gun_job.sh prompt gun 2 to 40 GeV.
Displaced gun (start below 50 cm, no pileup), odd events, dxy 20 to 50 cm, 2518 muons. Found by pass 1 1943, with pass 2 2272, offline displaced 2415. Release level 2 finds 0.
Above a 20 GeV cut, true pT 30 to 100, dxy 20 to 50 cm. Barrel and overlap (413 muons) ours 387, offline displaced 390. Endcap (403) ours 279, offline displaced 332.
MinBias, segments left by our tracks, with an L1 standalone muon within 0.3. Events above 3 GeV, pass 1 1, pass 2 5. Above 5 GeV pass 1 1, pass 2 0. Without the L1 match above 20 GeV 23 and 20.
Release. No HLT_75e33 path and no 2024 L1 menu seed uses a standalone or displaced muon. L1 does build displaced standalone muons (l1tSAMuonsGmt, displaced).

All stations in one fit, A. Yagil, 16 Dec, "fit all". code/allfit.py, tables from even prompt events, fixed errors chosen on even events (out/scan.log), nothing set on odd events. earlier/allfit_two_tables.py was tried and not kept. Today's pT with the beam line keeps the best pair, all stations do not improve it.
Odd events, 20 GeV cut, true pT 30 to 100, dxy 20 to 50 cm, best pair / all stations / offline displaced. Barrel 285 / 282 / 281 of 299. Overlap 102 / 102 / 109 of 114. Endcap 279 / 297 / 332 of 403. Endcap dxy 5 to 20 cm 162 / 178 / 183 of 220.
Endcap right charge, dxy 20 to 50, pT 30 to 100, 0.69 / 0.84 / 0.90. Half width of q/pT 229% / 131% / 60%.
MinBias left by tracks with L1 standalone, above 5 GeV, 1 event of 5500 for both. Without the L1 match above 20 GeV 43 with the best pair, 53 with all stations (pass 1 or pass 2).
The free q/pT stays 20 to 30% low above 30 GeV. out/shift.log, the bending tables agree with the muons within errors, so they are not the cause. Cause not found.
