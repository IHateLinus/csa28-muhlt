# Release standalone muon (L2) with the fixed L1 against our light standalone, same events. 16 Dec 2026. NOT CHECKED. PILOT ONLY
Question. Which true muons does the release standalone find and ours lose, and why.
Data. 9 of 45 BsToMuMu files (first by name), 507 odd events, 740 true muons (prompt, pT > 3, |eta| < 2.4, r < 1 cm). ZMM and MinBias have no L2 with the fixed L1 yet. That needs 110 jobs and a go.
Rules. Found = pT > 3 GeV within dR < 0.2, the same for both. L2 = hltL2MuonsFromL1TkMuon UpdatedAtVtx. Ours = ALL segments (not the leftover form). Linked = true muon with a fixed L1 tracker muon above 2 GeV within 0.025.

| 740 muons | both | L2 only | ours only | neither |
|---|---|---|---|---|
| all | 499 | 41 | 88 | 112 |
| linked to the fixed L1, 624 | 489 | 40 | 54 | 41 |

Cause of the 41 (first step of our build that stops the muon, followed on its own segments)
| | count | where |
|---|---|---|
| chi2 above 10 | 16 | barrel 8, overlap 8 |
| outside a window, by 7 to 18% | 5 | barrel |
| other segments joined to the candidate give the wrong pT or direction, the muon's own pair is right | 8 | endcap 7 |
| own pair has wrong direction or pT | 6 | all |
| own segment in one station only | 6 | barrel 5, overlap 1 |

The release L2 starts from the momentum of the L1 tracker muon. 5 of its 540 found muons have no valid muon hit, 3 of them are among the 41.
Validation. fixL1=0, 54 events: same L2 muons, hits and charge, pT, eta, phi equal within 1e-4, 50 events bit for bit. Fixed L1 equals l1tkfix_* in 507 of 507 events. Known counts 2898 of 3720, 618 of 649 and the MinBias counts reproduced (out/anchor.log).
Files. code/l2_cfg.py, run_l2.sh, pilot.sh, l2_npz.py, validate.py (L2 rerun). code/ours.py, lib.py, steps.py, compare.py, minbias.py, anchor.py. code/proposal_even.py (even events only, a proposal). Tables and logs in out/. Outputs in /ceph/users/yagil/muhlt/standalone-vs-release-v1.
Run. python scripts through ../2026-12-15-release-fixed-l1/code/py.sh: ours.py <outdir> 6, anchor.py, steps.py, minbias.py, compare.py <pilot>/fix1 pilot, proposal_even.py 6.
