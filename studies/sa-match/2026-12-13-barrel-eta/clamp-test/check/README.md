# Independent recomputation, clamp-test, A vs B (13 Dec 2026)

Written by a fresh sub-agent (Opus 5.5) from the raw dumps and the definitions only.
No .py, .sh, .txt or .log file of the parent folder and no matched_sa.csv was read. ktheta.diff was not read either.
A = released_*.csv. B = clamped_*.csv. Truth = probe-v7 SingleMuPt10 PU200 ntuples (probe/t), 100 + 400 events.

Files
- recompute.py, recompute.out: all tables (association per |eta| bin, pairing, stub diff, SA totals).
- extra_checks.py, extra_checks.out: A rerun vs HLT-input collections, SA that differ between A and B for muons associated in both, 0.8-0.9 detail.
- assoc_A.csv, assoc_B.csv: per truth muon, the associated SA (or none). paired.csv: A and B side by side.

Run (CMSSW_20_1_0_pre5 env from /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5 for uproot):
  OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 nice -n 19 python3 recompute.py > recompute.out
  OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 nice -n 19 python3 extra_checks.py > extra_checks.out

Assumptions
- Barrel prompt SA = coll == sa_prompt_KTHETA and tf == 0. tf == 0 is taken as KMTF (barrel), tf 1-4 as the non-KMTF finders.
  sa_prompt_KTHETA tf0 is identical object by object to kmtf_prompt_KTHETA in both A and B.
- *_KTHETA collections are the rerun output. *_HLT collections are the original input collections, identical in A and B.
- SA eta and phi = columns eta, phi (equal to phEta, phPhi in the rows looked at).
- Truth = tp_* entries. Prompt = sqrt(tp_vx^2 + tp_vy^2) < 1 (cm assumed). All 1000 tp pass prompt and pT > 2.
- Station phi = tp_dt1_phi, tp_dt2_phi. -999 = no sim hit, skipped. dphi wrapped to [-pi, pi].
- Association per truth muon: smallest |dphi| over SA in the same event and over the stations available, kept if < 0.05.
  No SA was associated to two truth muons.
- Bins of truth |eta| are [lo, hi). Muons with |eta| >= 1.3 are listed as an extra row.
- Opposite sign = sign(SA eta) * sign(truth eta) < 0.
