# sa-loss v4-dedup-etasign, 13 Dec 2026

OFFLINE EMULATION on the probe-v9 and probe-v10 ntuples, not a CMSSW run. Not checked independently. All numbers [M] from the files in this folder, made by the code named below.

## Question
A. Yagil decided (13 Dec 15:09 PT) to use the bypass SA list with plain duplicate removal (dedup). The dedup loses 9 truth muons under R1 (ME2-only surface), all at truth |eta| 0.69-0.87. He agreed to test one more idea, the sign of eta(KMTF SA) against eta(OMTF partner).
Is there a simple rule on eta(KMTF SA) against eta(OMTF partner) that decides which member of a dedup pair to keep, so the 9 lost muons are kept, duplicates are still removed, and no other muon is lost?

## Inputs and definitions
- Ntuples /ceph/users/yagil/muhlt/probe-v9 (B = l1sb bypass, no dedup) and probe-v10 (C = l1sb bypass + dedup 0.001 rad), all files, five samples. SingleMuPt10 500 events, SingleMuPt100 500, ZMM 435, TTbar 200, BsToMuMu 586. CMSSW_20_1_0_pre5, PU200, D128. Prompt SA only (kind 0, pT > 0).
- Truth, windows, R1, R2, regions, duplicates and unmatched SA exactly as in studies/sa-match/2026-12-13-v8-choice/README.md. Main surface is the adopted OMTF fallback (ME2, MB1 when the track has no ME2 position). ME2-only numbers are given for comparison.
- Pair. A KMTF SA that the dedup removes (in B, absent in C, compared by tf, hwPt, hwEta, hwPhi) and its OMTF partner, the prompt OMTF SA in the same event nearest in |dphi| of the two SA phi values (v8 choice 6). 324 pairs. Every removed KMTF SA has a partner. 10 OMTF SA are partner of two KMTF SA. 1 pair has partner |dphi| > 0.1.
- Validation. Lists B and C of this code reproduce the v8 tables muon by muon (r1_found, r2_found, r1_ntf, r2_ntf, r1_tf) and SA by SA summed per event (tracks inside, R1 and R2 matched), both surfaces, all five samples. 0 differences (logs/validate.log).

## Rules, written before any result (RULES-written-first.md, 15:10 PT)
Only L1 quantities (eta of the two SA). Same sign means (eta K > 0) == (eta O > 0).
- a (his rule). Same sign, keep KMTF and remove the OMTF partner. Otherwise plain dedup.
- b. Same sign, keep both. Otherwise plain dedup.
- c(T). Same sign and |eta K - eta O| > T, keep both. Otherwise plain dedup.
- d(T). Same sign and |eta K - eta O| > T, keep KMTF and remove the OMTF partner. Otherwise plain dedup.
- T scanned 0.05-0.60 in steps of 0.05, chosen on even event numbers, five samples pooled, fallback surface, R1, by the smallest (lost vs B + duplicates left), ties to the larger T. Tested on odd events.
His rule (b) text in the request was cut off ("keep the member whose eta is closer to the ..."). Rules b, c and d are mine.

## Pairs (pairs_table.csv, pairs_summary.csv, tables.txt)
Pair muon = the denominator truth muon nearest in dR (at the SA station) to either member. Categories below. trk in = the pair muon's true track inside that member's windows, fallback surface.

| category | pairs | same sign | abs(eta K - eta O) min, median, max | KMTF trk in | OMTF trk in |
|---|---|---|---|---|---|
| lost (KMTF is the B R1 SA of one of the 9 lost muons) | 9 | 9 | 0.023, 0.089, 0.138 | 9 | 1 |
| duplicate (both members within dR 0.1 of the muon) | 107 | 107 | 0.000, 0.043, 0.188 | 107 | 106 |
| other, only OMTF within dR 0.1 | 194 | 61 | 0.042, 1.662, 1.826 | 37 | 194 |
| other, neither within dR 0.1 | 14 | 8 | 0.009, 0.465, 1.838 | 0 | 0 |
| other, only KMTF within dR 0.1 | 0 | | | | |

- Opposite sign occurs only in the "other" pairs, 133 of 194 with the OMTF right and 6 of 14 with neither. These are the wrong-sign KMTF SA of issue 5 (|eta K - eta O| 0.97 to 1.83).
- Every lost pair and every duplicate pair has the same sign. The sign cannot tell them apart.
- |eta K - eta O| does not separate them either. Lost pairs 0.023-0.138, duplicate pairs 0.000-0.188 (23 of 107 duplicates above 0.085, 6 above 0.138).
- 61 same-sign pairs have only the OMTF member near the muon (KMTF within dR 0.1 in none, KMTF windows hold the true track in 37). Rule a loses these.
- The 9 lost pairs, with pair muon (run:lumi:event, truth pT, eta), eta K, eta O. SingleMuPt100 1:89:8872 (100.0, -0.741) -0.726, -0.859. ZMM 1:116:11553 (46.2, -0.752) -0.764, -0.859. ZMM 1:117:11638 (32.6, -0.756) -0.770, -0.859. BsToMuMu 1:58:179623 (12.3, -0.873) -0.887, -0.859. 1:58:180430 (7.3, -0.756) -0.836, -0.859. 1:58:180940 (7.9, -0.868) -0.884, -0.973. 1:56:174801 (5.7, -0.727) -0.675, -0.813. 1:99:306729 (4.5, -0.688) -0.723, -0.813. 1:99:309039 (4.1, -0.763) -0.851, -0.936. In 7 of 9 the OMTF eta is -0.859 or -0.813 for a muon nearer -0.75 (OMTF eta coarse near the barrel edge [I]).

## Threshold choice (threshold_scan.csv), fallback, R1, five samples, all regions
- c. Even events: T 0.05 gives 1 lost vs B and 23 duplicates left. T 0.10 gives 3 and 7. T 0.20 and above give 4 and 2, the same as plain dedup (4 and 2 on even events). Smallest sum at every T from 0.20 to 0.60, tie rule takes 0.60. On odd events c(0.60) gives 4 lost and 3 duplicates, plain dedup 4 and 3. c recovers no lost muon at the chosen T.
- d. Even events: lost vs B falls from 29 (T 0.05) to 16 (T 0.60), duplicates 5 to 2. Chosen 0.60, the edge of the scan. Odd events: 11 lost vs B, 3 duplicates (plain dedup 4 and 3).

## Results, all events, five samples, all regions (rules_table.csv, rules_lost_gained_muons.csv)
Paired counts on the same truth muons. Fallback surface, ME2-only in brackets where different.

| list | R1 lost vs C | R1 gained vs C | R1 duplicates left | R2 lost vs C | R2 gained vs C | R2 duplicates left | R1 unmatched SA (all events) |
|---|---|---|---|---|---|---|---|
| B no dedup | 0 | 8 (9) | 109 | 0 | 9 (11) | 146 (144) | 711 |
| C dedup | 0 | 0 | 5 | 0 | 0 | 6 | 504 |
| a same sign, keep K | 55 (54) | 9 (10) | 16 | 22 | 9 (11) | 21 | 557 |
| b same sign, keep both | 0 | 8 (9) | 109 | 0 | 9 (11) | 146 (144) | 572 |
| c(0.60) | 0 | 0 | 5 | 0 | 0 | 6 | 526 |
| d(0.60) | 19 | 0 | 5 | 19 | 0 | 6 | 525 |

Per sample (fallback, R1), lost vs C / gained vs C / duplicates left / unmatched SA per event [68% Garwood]:

| list | SingleMuPt10 | SingleMuPt100 | ZMM | TTbar | BsToMuMu |
|---|---|---|---|---|---|
| B | 0/0/20/0.276 [0.253,0.301] | 0/1/43/0.392 [0.364,0.422] | 0/2/24/0.349 [0.321,0.380] | 0/0/4/0.200 | 0/5/18/0.316 |
| C | 0/0/1/0.194 [0.174,0.216] | 0/0/2/0.234 [0.212,0.258] | 0/0/0/0.225 [0.203,0.250] | 0/0/0/0.165 | 0/0/2/0.271 |
| a | 8/0/5/0.214 | 22/1/5/0.284 | 16/2/2/0.260 | 1/0/0/0.165 | 8/6/4/0.277 |
| b | 0/0/20/0.214 [0.194,0.237] | 0/1/43/0.292 [0.268,0.318] | 0/2/24/0.264 [0.240,0.291] | 0/0/4/0.175 | 0/5/18/0.288 |
| c(0.60) | 0/0/1/0.198 | 0/0/2/0.256 | 0/0/0/0.244 | 0/0/0/0.170 | 0/0/2/0.271 |
| d(0.60) | 2/0/1/0.198 | 8/0/2/0.254 | 8/0/0/0.244 | 1/0/0/0.170 | 0/0/2/0.271 |

Found k/N with 68% Clopper-Pearson per sample and region, every list, both rules and surfaces, all, even and odd events: rules_table.csv. Example, R1 fallback, SingleMuPt100 overlap. B, C, b, c 143/144 (0.993 [0.977,0.999]), a 132/144 (0.917 [0.887,0.940]), d 137/144 (0.951 [0.926,0.969]).
No list changes the endcap.

## Named muons
- Gained by b vs C, fallback. R1 (8): SingleMuPt100 1:89:8872, ZMM 1:116:11553, 1:117:11638, BsToMuMu 1:58:179623 (pT 12.3), 1:58:180430, 1:58:180940, 1:99:306729, 1:99:309039. R2 also BsToMuMu 1:54:166529 (9). With ME2-only, R1 also BsToMuMu 1:56:174801 (9), which the fallback already recovers in C. b loses no muon vs B or vs C, both rules, both surfaces.
- Gained by a vs C, fallback R1 (9): the 8 above and BsToMuMu 1:54:166529 (pT 4.5, eta -0.821, not found by B under R1 either).
- Lost by a vs C, fallback R1 (55): SingleMuPt10 1:42:4103, 1:42:4141, 1:80:7973, 1:40:3942, 1:40:3962, 1:83:8232, 1:83:8278 (two muons). SingleMuPt100 1:29:2802, 1:29:2826, 1:29:2843, 1:29:2885, 1:29:2894, 1:89:8831, 1:89:8845, 1:89:8850, 1:89:8869, 1:89:8895, 1:68:6727 (two), 1:68:6787, 1:28:2729, 1:28:2745, 1:28:2750 (two), 1:27:2627, 1:27:2634, 1:27:2651, 1:27:2673, 1:27:2678. ZMM 1:114:11332, 1:114:11334, 1:114:11337, 1:114:11398, 1:116:11514, 1:117:11644, 1:5:411, 1:5:431, 1:5:442 (two), 1:5:445, 1:5:453, 1:5:486, 1:5:490, 1:49:4848, 1:49:4856. TTbar 1:76:7592. BsToMuMu 1:86:266614, 1:86:267105, 1:86:267835, 1:58:179623 (pT 4.7), 1:58:180508, 1:58:180671, 1:56:172204, 1:56:172311. Truth |eta| 0.72-1.06. R2 loses 22 of them.
- Lost by d(0.60) vs C, fallback, R1 and R2 (19): SingleMuPt10 1:42:4141, 1:40:3942. SingleMuPt100 1:29:2802, 1:29:2826, 1:29:2843, 1:29:2885, 1:89:8831, 1:89:8845, 1:89:8850, 1:28:2729. ZMM 1:114:11332, 1:114:11334, 1:117:11644, 1:5:411, 1:5:442 (two), 1:5:490, 1:49:4856. TTbar 1:76:7592.
- c(0.60) loses and gains the same muons as C.
- Truth pT, eta, region and SA details of every muon: rules_lost_gained_muons.csv.

## What it means
- No sign rule keeps the 9 muons and still removes the duplicates. All 9 lost pairs and all 107 duplicate pairs have the same sign, so the sign carries no information between them. |eta K - eta O| overlaps too (lost 0.02-0.14, duplicates 0.00-0.19).
- What the sign does separate is the wrong-sign KMTF SA (issue 5). Opposite sign appears only in pairs where the KMTF SA is near no muon (139 pairs).
- Rule a (his) recovers the 9 but loses 55 other muons under R1 (22 under R2), mostly SingleMuPt100 and ZMM at truth |eta| 0.72-1.06. In 61 same-sign pairs the OMTF member is the right one and the KMTF member is not within dR 0.1.
- Rule b recovers all 9 and loses nothing. It removes only the 139 opposite-sign KMTF SA, all unmatched. It leaves every duplicate (R1 109, as B, against 5 in C). Unmatched SA rise against C (R1 572 against 504 over all samples, for example SingleMuPt100 0.234 to 0.292 per event), and fall against B (711).
- Rules c and d with a threshold chosen on even events end at or near plain dedup. c(0.60) is plain dedup for the muons. d(0.60) loses 19 muons against C. The threshold scan shows no T at which c or d recovers muons without bringing back duplicates.
- So the choice is between C (5 duplicates, 9 muons lost of 1969 barrel and overlap muons, 8 with the fallback) and b (109 duplicates, no muon lost). Which matters more depends on what a duplicate costs downstream, and that is his call.

## Choices for A. Yagil (plain defaults, each can change a result)
1. Pairing by nearest |dphi| without a cut (v8 choice 6). The cleaner pairs by shared stubs, which are not in the ntuple.
2. Same sign tested as (eta > 0) for both members. No paired SA has eta exactly 0 (smallest |eta| KMTF 0.0084, OMTF 0.727).
3. Threshold figure of merit: lost vs B plus duplicates left, equal weight, R1, fallback surface, five samples pooled, ties to the larger T. The chosen T of c (0.60) is set by the tie rule. Any T from 0.20 to 0.60 gives the same muons and duplicates on even events. For d the minimum sits at the end of the scan (0.60).
4. Rules b, c and d are mine. His second rule was cut off in the request.
5. Pair categories use the nearest denominator truth muon and dR < 0.1 at the SA station (the R1 distance). Description only, no rule uses truth.
6. Unmatched SA per event counted over all SA of the list in all regions.

## Files
- RULES-written-first.md (15:10 PT), README.md, tables.txt (all tables printed), pairs_table.csv (324 pairs), pairs_summary.csv, threshold_scan.csv, chosen_T.txt, rules_table.csv (every list, sample, region, rule, surface, event set), rules_lost_gained_muons.csv, dedup_etasign_key.png (key plot), data/<sample>/muons.csv, sas.csv, events.csv, pairs.csv, logs/.

## Commands
Environment: source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src; eval `scramv1 runtime -sh`.
~/csa28/exchange/muhlt/code/analysis/run_dedup_etasign_v1.sh runs, with OMP/OPENBLAS/MKL threads 1 and nice 15:
- dedup_etasign_v1.py <sample> data (per sample, about 10 s each)
- dedup_etasign_v1_validate.py data <v8 data> (logs/validate.log)
- dedup_etasign_v1_report.py data . (about 45 s)
In the first run (15:12 PT) the report step did not run because the report script was written after the run started. It was run by hand after 15:13 and, after a plot fix, again (outputs written 15:16 PT) with the same command (logs/report.log).

## Not checked independently
Every number here. No fresh agent has recomputed them. The validation checks only that B and C reproduce the v8 code, which shares the definitions. The rules are an offline emulation with a phi-based pairing, not compared with a CMSSW run.
