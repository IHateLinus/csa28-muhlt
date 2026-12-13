# Independent recomputation of sa-match 2026-12-13-v2

Fresh agent (Opus 5.5), started 13 Dec 2026 09:47 PT, report 09:48 PT. It got only the probe-v7 ntuples and written
definitions, none of the analysis code or numbers. Its own code and raw output are in this folder (check.py, diag.py,
out.txt, diag.txt).

Comparison (done by the muhlt session, 09:49 PT): every number of the check agrees with summary.txt of
singlemupt10/ and ttbar/ at the printed precision. KMTF rerun 69/69 and 74/74. Truth muons with an SA at dR < 0.1 per
|eta| region and per pT bin, the 0.2 sensitivity, and the 68/95/99/max quantiles of |deta| and |dphi| (barrel MB1,
overlap ME2, endcap ME2) all identical.

Points the checker raised and the answers:
- About 98% of general tracks have -999 at the muon surfaces: by design, only tracks with pT > 2 and |deta| < 0.5 to a
  prompt SA or truth muon are propagated (cost); no matched muon affected (checker confirms).
- Truth muons in |eta| 0.83-1.24 are sometimes matched to a barrel or endcap SA: allowed by the rule; noted.
- TTbar barrel: 30 of 86 truth muons have no finite distance to any SA (no reference-station hits, or no SA). Open.
- ttbar f3 has 11 truth muons without an associated general track, f2 has 2. Open, not looked into.
