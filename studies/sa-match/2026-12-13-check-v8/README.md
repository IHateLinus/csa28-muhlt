# Independent check of v8 items (edge-protected dedup, OMTF surface fallback, held-out windows), 13 Dec 2026

Made by a fresh checker agent (Opus 5.5) from the written definitions only.
Read: the ntuples, the producer MuhltProbeNtuple.cc (branch meanings), ../2026-12-13-check-lists/check_lists.py and its README,
and from ../2026-12-13-v8-choice/data/<sample>/events.csv only the columns run, lumi, evt, used_u1, used_u2.
Nothing else under code/analysis or studies, no STATE.md, decks or reports.

## Inputs
- A = probe-v9 l1sa, B = probe-v9 l1sb, C = probe-v10 l1sb, tree probe/t, all files of the five samples, no validation folders.
- SA: prompt only (kind == 0) and pt > 0.
- Definitions of truth muons, regions, R1, R2, windows, surfaces, denominator, unmatched SA, duplicates: as in check_lists.py --prompt (code copied).
- B uses v9 truth and track branches. C and every emulated list use v10 truth and track branches. They are identical in every event (counted in run.log).

## Definitions as read (choices of the checker)
- Removed set: SA of B with no SA in C of the same event with exactly equal float32 (eta, phi, pt), one-to-one. All 324 removed SA are bmtf.
- ekeep(X): C plus the removed bmtf SA with |eta(SA)| > X (strict).
- eswap(X): ekeep(X) minus, for each put-back SA, the omtf SA of C in the same event with the smallest |dphi| to it. No |dphi| cap. When two put-back SA share one partner it is removed once. Diagnostic in item1_partners.csv: all partners but one (bstomumu, below 0.3) lie within |dphi| < 0.1.
- Lost/gained vs B: per truth muon (same event, same truth index), found in B and not in the list, and the reverse. Per rule and region.
- Duplicates: selected truth muons with R1-matched SA (dR < 0.1) from two different finders (omtf_neg and omtf_pos count as one). All selected truth muons, with or without track (as in check_lists.py).
- Unmatched SA per event: SA of the list with dR >= 0.1 (or no station) to every tp entry, over all events of the sample.
- Item 2 fallback: only the window test changes. For an omtf SA the track phi on ME2 is used, and when trk_me2_phi < -900 (-999) trk_mb1_phi is used. bmtf and emtf are unchanged. Window in eta unchanged (track eta at the vertex, as check_lists.py). R1 SA choice is unchanged (it uses truth stations).
- Item 3: list A, no fallback. Muons with an R1 SA and a truth-matched track. "Inside" = some truth-matched track passes the window of the R1 SA (equals found under R1). The events.csv columns are named used_u1 and used_u2, read as u1 and u2.

## Commands
```
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src && eval `scramv1 runtime -sh` && cd -
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
setsid nohup nice -n 15 python3 check_v8.py > run.log 2>&1 < /dev/null &
```
About 45 s, one process. run-first.log is the first run, before the partner diagnostic was added. Its tables are identical to run.log.

## Cross-check against the earlier check
B and C (found R1, found R2, n with track, duplicates, unmatched SA) and the no-fallback A, B, C counts of item 2 agree on every row (75 rows) with the prompt-only table printed in ../2026-12-13-check-lists/README.md.

## Files
- check_v8.py: the code
- run.log: raw output with every table and list
- item1_dedup.csv: per sample, list (B, C, ekeepX, eswapX), region: counts, efficiencies with 68% CP, lost/gained vs B, duplicates, unmatched SA
- item1_lost_muons.csv: every lost muon (sample, list, rule, region, run:lumi:event, truth pT, eta)
- item1_removed_sa.csv: the removed set
- item1_partners.csv: every put-back SA and its OMTF partner
- item2_fallback.csv, item2_gained_muons.csv: item 2
- item3_windows.csv, item3_per_muon.csv: item 3

## Notes
- u1 and u2 are whole-sample-like flags. u1 = 1 holds for 100 singlemupt10 events and all 200 ttbar events, u1 = 0 for the rest. u2 = 0 holds for 200 singlemupt100 and 486 bstomumu events. Pooled u = 1 versus u = 0 comparisons therefore mix samples.
