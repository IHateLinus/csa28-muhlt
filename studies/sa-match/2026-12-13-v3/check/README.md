# Independent recomputation of sa-match 2026-12-13-v3

Same fresh agent as for v2 (Opus 5.5), second request 09:53 PT, report 09:54 PT. Change given to it: barrel reference
station DT st1, else DT st2; prompt split (production radius < 1 cm). Its own code check2.py (diff to check.py of v2
only for these two changes) and raw output out2.txt are in this folder.

Comparison (muhlt session, 09:56 PT): every number agrees with summary.txt of singlemupt10/ and ttbar/ and with
sensitivity-dr0.2/ at the printed precision: truth muons with an SA per region and pT bin, all and prompt; the 0.2
sensitivity; |deta| and |dphi| quantiles (barrel MB1, overlap ME2, endcap ME2). The checker assumed tp_vx, tp_vy in cm
(correct: TrackingParticle vertex in cm).
