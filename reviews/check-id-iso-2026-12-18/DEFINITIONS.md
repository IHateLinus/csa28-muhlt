# Blind check of muon ID and isolation, 18 Dec 2026. Definitions given to the checker

Inputs (copies, read only): /ceph/users/yagil/muhlt/check-id-iso-2026-12-18/
- id_cands.csv: one row per HLT muon candidate, both halves (column parity: 0 even, 1 odd events).
- iso_odd.csv: one row per candidate, odd events. iso_even.csv: even events, WToMuNu, ZMM and TTbar only.

## Isolation tables (iso_*.csv)
- Relative isolation is the column reliso_dz005 (track pT sum in the cone over the muon pT, |dz0| < 0.05 cm). Recompute nothing upstream of it.
- Classes are the columns sample and class. Prompt W/Z sample muons: sample WToMuNu or ZMM with class prompt. ttbar W muons: sample TTbar, class W. Others: TTbar class b, c, tau, pileup, fake; MinBias class pileup, fake; BsToMuMu class bdecay. Rows of class none, mu13, other are not used.
- Cut A: the 99% quantile of reliso_dz005 of ttbar W muons in iso_even.csv, defined as the smallest value v of the sample such that at least 99% of the muons have reliso_dz005 <= v. Cut B: the same for prompt W/Z sample muons in iso_even.csv.
- For each class in iso_odd.csv: N, and the number passing reliso_dz005 < cut, for cut A, cut B, and 0.1, 0.15, 0.2, 0.3. Binomial errors.
- In iso_odd.csv, for ttbar W and ttbar b: efficiency at cut A in muon pT bins 3-5, 5-10, 10-20, >20 GeV.
- Stability of cut A and cut B: their spread under resampling of the even muons with replacement (16-84% range), your own method.

## ID table (id_cands.csv)
- Classes, column cls: prompt (prompt W/Z sample muons), ups (prompt Upsilon), ttW (ttbar W), ttb (ttbar b to mu X), ttc (ttbar c to mu X), b (BsToMuMu b decays, shown only), fakepu (MinBias fakes and pileup muons), ttfakepu (ttbar fakes and pileup muons). Within fakepu and ttfakepu, column pumu true is a pileup muon, false a fake. Other cls values are not used.
- The ID score is the column score_selected (higher is more prompt-like). Use it as given.
- Working point P(x): the score threshold t on the odd-half prompt candidates (cls prompt, parity 1) such that a fraction of at least x passes score >= t, taken as the largest such t. Same with the odd ttW candidates as reference.
- For x = 95, 98, 99% (reference prompt), and 98% (reference ttW): for each class in the odd half, N and the number passing score >= t.
- The reference cut chi2ndof < 2.04: N and number passing per class, odd half.
- Impact parameter: error' = sqrt(fit_dxyerr^2 + (wx_cm sin phi)^2 + (wy_cm cos phi)^2), significance = |fit_dxy| / error'. Compute it yourself from those columns (do not use dxyerr_bs or sdxy_bs, which you may compare with at the end). Per class, odd half: number with significance < 2, < 3, < 5, and the median. Also the median of |fit_dxy| / fit_dxyerr.
- At P(98%) with reference prompt: per class pass counts in pT bins 3-5, 5-10, 10-20, >20 GeV.
- Check that wx_cm, wy_cm, x0_cm, y0_cm take one value in every row, and say what it is.
