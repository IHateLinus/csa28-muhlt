# sa-match v8-choice, 13 Dec 2026

Path B outside-in only. Not checked independently. All numbers [M] from the files in this folder, made by the code named below.

## Question
A. Yagil, 13 Dec 14:36 PT: "for both of the above, show the key plot that defines the choice", "3. agree", "4. yes for the proposed test. summarize results", "5. agree. both".
Addition, 13 Dec 14:47 PT: "extend a bit the cut beyond the edge for dups?" (item 2b).

1. Which L1 SA list feeds the outside-in matching: release l1sa, bypass l1sb, or bypass + dedup l1sb.
2. Whether to remove duplicates (KMTF-OMTF pairs) in the bypass list.
2b. Whether protecting the barrel edge from the dedup helps (offline emulation).
3. OMTF window surface ME2, with MB1 when the track has no ME2 position.
4. Held-out test of the windows.

## Inputs
- Ntuples /ceph/users/yagil/muhlt/probe-v9 (l1sa release list, l1sb bypass list) and probe-v10 (l1sb bypass + inter-TF stub dedup 0.001 rad), all files, no validation folders.
  SingleMuPt10 500 events, SingleMuPt100 500, ZMM 435, TTbar 200 (files f2, f3), BsToMuMu 586. CMSSW_20_1_0_pre5, PU200, D128.
- probe-v9 and probe-v10 have the same events in the same order and the same truth and tracks (asserted in the code).
- Used-event lists for item 4 from /ceph/users/yagil/muhlt/probe-v7 (run, lumi, event).

## Definitions (unchanged from sa_match.py v6/v7 unless stated)
- Truth muons: signal TrackingParticles in the ntuple, pT > 2 GeV, prompt (production r < 1 cm), |eta| < 2.4, with a truth-matched HLT general track (any track pT). Regions by truth |eta|: barrel < 0.83, overlap 0.83-1.24, endcap 1.24-2.4.
- SA muons: prompt kind, pT > 0.
- Windows: |dphi(SA, track on surface)| < 0.08, |eta(SA) - eta(track at vertex)| < 0.5 bmtf, 0.1 omtf and emtf. Tracks pT > 2 with a position on the surface. Surface bmtf MB1, omtf ME2, emtf ME2.
- R1: the SA nearest in dR(SA, truth at the SA reference station) among those with dR < 0.1 (sa_match.py step 4). Found = true track inside its windows.
- R2: found = true track inside the windows of any SA of the list.
- Duplicate: a truth muon with SA from two track finders (bmtf, omtf, emtf). R1: among SA with dR < 0.1. R2: among SA whose windows hold the true track.
- Unmatched SA: R1, no truth muon (pT > 2, any production radius) within dR 0.1 at its station. R2, no truth-matched track of any truth muon inside its windows. SA regions by SA |eta| (endcap includes SA |eta| >= 2.4).
- Intervals: 68% Clopper-Pearson for fractions, 68% Garwood for counts per event, standard error for mean tracks per SA, 68% order-statistic interval for quantiles.

Validation: with surface ME2 only, the v8 tables reproduce sa_match.py per_muon.csv of v6 (rel), v6-bypass (byp) and v7-bypass-dedup (dedup) muon by muon, all five samples: SA found, number of SA passing the truth rule, true track inside, tracks inside, step 5b inside. 0 differences (logs/validate.log).

## Choices for A. Yagil (plain defaults, each can change a result)
1. Denominator: truth muons with a truth-matched track of any pT. A track at pT <= 2 GeV counts as not found. 
2. R1 uses the nearest SA only (as in sa_match.py). A muon with a second SA that would hold the track is not found under R1. R2 covers that case.
3. Unmatched SA under R1 counts non-prompt truth muons as matches (a real muon is not a fake).
4. Cost regions use the SA |eta|; SA at |eta| >= 2.4 go to the endcap.
5. Items 1 and 2 use the current surface (ME2 only for omtf). Item 3 shows the change alone.
6. Emulation "keep KMTF" (item 2) and the edge scan (item 2b): the OMTF partner of a removed KMTF SA is the prompt OMTF SA in the same event nearest in |dphi| of the two SA phi values (each at its own station). Stubs are not in the ntuple, so the shared-stub pair of the cleaner is approximated. Partner |dphi| median 0.002-0.028, max 0.13 (BsToMuMu); 34 of 324 removed KMTF SA have two or more OMTF SA within 0.1 (item2_emulation_pairs.csv).
7. Item 4: the windows were chosen on two sets. U1 = sa-match v2/v3 events (probe-v7 SingleMuPt10 f1, 100 events, TTbar f2 and f3, 200 events), on which |dphi| < 0.08 and |deta| < 0.1 were chosen (09:52 and 09:58 PT). U2 = sa-match v4/v5 events (all probe-v7 files of 11:37 PT: SingleMuPt10 500, SingleMuPt100 300, ZMM 435, TTbar 200, BsToMuMu 100), on which barrel |deta| < 0.5 was chosen (from the DT wheel length, looking at these events). Item 4a uses the release list l1sa, the list the windows were chosen on.
8. Item 4b: all five samples pooled, per track finder. The R1 truth rule bounds |deta| at about 0.1 and |dphi| at about 0.1, so containment is shown with a new loose association: nearest SA in dR with |deta(SA, truth at vertex)| < 1.0 and |dphi(SA, truth at its station)| < 0.3. R1 and phi-only (step 5b) are in the table too.

## Item 1. Which SA list (item1_sa_list_choice.png, item1_found.csv, item1_cost.csv)
Truth muons found, k/N (fraction [68% CP]) [M]:

| region | sample | rule | release l1sa | bypass l1sb | bypass + dedup |
|---|---|---|---|---|---|
| overlap | SingleMuPt10 | R1 | 99/134 (0.739 [0.696,0.778]) | 130/134 (0.970 [0.947,0.984]) | 130/134 |
| overlap | SingleMuPt100 | R1 | 95/144 (0.660) | 143/144 (0.993) | 143/144 |
| overlap | ZMM | R1 | 96/129 (0.744) | 128/129 (0.992) | 128/129 |
| overlap | BsToMuMu | R1 | 80/202 (0.396 [0.360,0.433]) | 96/202 (0.475 [0.438,0.513]) | 94/202 |
| endcap | SingleMuPt10 | R1 | 267/443 (0.603 [0.578,0.627]) | 391/443 (0.883 [0.865,0.898]) | 391/443 |
| endcap | ZMM | R1 | 241/277 (0.870) | 253/277 (0.913) | 253/277 |
| endcap | BsToMuMu | R1 | 94/477 (0.197) | 150/477 (0.315) | 150/477 |
| barrel | SingleMuPt100 | R1 | 289/346 (0.835 [0.813,0.856]) | 302/346 (0.873 [0.852,0.891]) | 301/346 |
| barrel | ZMM | R1 | 198/238 (0.832) | 207/238 (0.870) | 205/238 |
| barrel | BsToMuMu | R1 | 114/403 (0.283) | 120/403 (0.298) | 116/403 |
| barrel | SingleMuPt10 | R2 | 259/282 | 261/282 | 261/282 |
| overlap | SingleMuPt10 | R2 | 101/134 | 130/134 | 130/134 |
| endcap | SingleMuPt10 | R2 | 274/443 | 410/443 | 410/443 |

All 90 cells (5 samples x 3 regions x 2 rules x 3 lists) are in item1_found.csv and tables.txt.
Cost [M]: unmatched SA per event and tracks inside per SA, item1_cost.csv. Example SingleMuPt100 barrel (SA eta), R1 unmatched per event: release 0.246, bypass 0.250, bypass + dedup 0.100. Overlap: release 0.022, bypass 0.064, dedup 0.056. Tracks inside per SA are about 0.9 to 1.45 for every list and region, except BsToMuMu overlap with bypass (0.69, low-pT tracks without an ME2 position).

What it means.
- The bypass finds far more overlap and endcap muons than the release in every sample, under both rules. The gain is the two GMT cuts (issues 1 and 2).
- In the barrel the three lists are within about 0.04 of each other. The barrel R2 numbers differ by at most 6 muons per sample (BsToMuMu 137 to 143).
- The price of the bypass is more unmatched SA in the overlap and endcap (for example SingleMuPt100 overlap 0.022 to 0.064 per event). The dedup brings the barrel unmatched SA down by a factor 1.5 to 2.5 under R1 (SingleMuPt100 0.250 to 0.100, ZMM 0.195 to 0.083) and 2 to 5 under R2.
- BsToMuMu stays the weak spot in every list (barrel R1 below 0.30, endcap below 0.32).
- Intervals in the table are per list. Release and bypass are the same muons, so the paired difference is tighter than the intervals suggest.

## Item 2. Duplicate removal (item2_dedup_choice.png, item2_dedup_paired.csv, item2_lost_gained_muons.csv)
A = bypass (probe-v9), B = bypass + dedup (probe-v10), same truth muons [M]:

| sample | region | R1 dup in A, removed, lost, gained | R2 dup in A, removed, lost, gained |
|---|---|---|---|
| SingleMuPt10 | barrel | 9, 9, 0, 0 | 13, 13, 0, 0 |
| SingleMuPt10 | overlap | 11, 10, 0, 0 | 14, 13, 0, 0 |
| SingleMuPt100 | barrel | 36, 35, 1, 0 | 45, 44, 1, 0 |
| SingleMuPt100 | overlap | 6, 6, 0, 0 | 10, 10, 0, 0 |
| ZMM | barrel | 17, 17, 2, 0 | 24, 24, 2, 0 |
| ZMM | overlap | 7, 7, 0, 0 | 9, 9, 0, 0 |
| TTbar | barrel | 2, 2, 0, 0 | 3, 3, 0, 0 |
| TTbar | overlap | 2, 2, 0, 0 | 2, 2, 0, 0 |
| BsToMuMu | barrel | 13, 13, 4, 0 | 16, 16, 6, 0 |
| BsToMuMu | overlap | 3, 3, 2, 0 | 5, 4, 2, 0 |
| all | endcap | no change in any sample | no change |

The dedup removes only KMTF SA (asserted in the code, 324 prompt SA over all samples).
Lost muons (all at truth |eta| 0.69-0.87): SingleMuPt100 run 1 lumi 89 event 8872 (pT 100, eta -0.741); ZMM 1:116:11553 (pT 46, eta -0.753) and 1:117:11638 (pT 33, eta -0.756); BsToMuMu R1 1:58:180430, 1:56:174801, 1:99:306729, 1:99:309039 (barrel), 1:58:179623 (pT 12.3) and 1:58:180940 (overlap), and under R2 also a second muon of 1:58:179623 (pT 4.7, barrel) and 1:54:166529 (barrel). Details in item2_lost_gained_muons.csv.

What it means. The dedup removes 104 of the 106 barrel and overlap duplicates under R1 (the 3 endcap duplicates are not KMTF-OMTF pairs and stay). It loses 9 muons under R1 (11 under R2) out of 1969 barrel and overlap truth muons. 6 of the 9 R1 losses are BsToMuMu. No muon is gained.

Offline emulation "keep the KMTF member" (item2_dedup_emulation_keep_kmtf.png; list kmtfkeep; labelled as an emulation on the plot): put back every KMTF SA the dedup removed and drop its OMTF partner instead. It loses many overlap muons: R1 SingleMuPt10 29/134, SingleMuPt100 54/144, ZMM 40/129, TTbar 5/25, BsToMuMu 11/202. All 139 overlap muons it loses under R1 have no SA within dR 0.1 left after the swap: the KMTF SA put back is too far in eta from the muon (wrong-sign eta near the edge, issue 5, inferred from the known cause, not checked muon by muon). Keeping the OMTF member, as the CMSSW dedup does, is the better choice.

## Item 2b. Edge protection of the dedup, OFFLINE EMULATION (item2b_edge_scan_keep.png, item2b_edge_scan_swap.png, item2b_edge_scan.csv, item2b_edge_lost_gained_muons.csv, item2b_edge_tables.txt)
Not a CMSSW run. Built on the ntuples from the probe-v9 and probe-v10 l1sb lists.
- ekeep_X: start from the bypass list B, remove the KMTF SA that the dedup removes, except those with |eta(SA)| > X, which are kept. OMTF partner kept.
- eswap_X: as ekeep_X, but for every kept KMTF SA its OMTF partner is removed (pairing rule in choice 6), so the duplicate is still removed.
- X = 0.5, 0.6, 0.65, 0.7, 0.75, 0.8. B = no dedup, C = plain dedup (probe-v10).
- Check: at every X and sample, the number of SA in ekeep_X equals the SA in C plus the removed KMTF SA with |eta| > X.

|eta(SA)| of the removed KMTF SA [M]: median 0.72-0.76 in every sample, max 0.904. Above 0.5: SingleMuPt10 52/60, SingleMuPt100 97/122, ZMM 69/82, TTbar 11/12, BsToMuMu 46/48. Above 0.8: 16, 24, 23, 3, 16.

Totals over the three regions, R1 [M] (SingleMuPt10, SingleMuPt100, ZMM, TTbar, BsToMuMu):

| list | lost vs B | duplicates left | unmatched SA per event |
|---|---|---|---|
| B no dedup | 0, 0, 0, 0, 0 | 20, 43, 24, 4, 18 | 0.276, 0.392, 0.349, 0.200, 0.316 |
| ekeep 0.65 | 0, 0, 0, 0, 0 | 20, 43, 24, 4, 18 | 0.240, 0.322, 0.308, 0.185, 0.307 |
| ekeep 0.70 | 0, 0, 0, 0, 1 | 18, 39, 24, 4, 17 | 0.230, 0.304, 0.290, 0.185, 0.300 |
| ekeep 0.75 | 0, 1, 0, 0, 2 | 17, 32, 19, 3, 13 | 0.220, 0.274, 0.267, 0.180, 0.294 |
| ekeep 0.80 | 0, 1, 2, 0, 2 | 14, 14, 12, 3, 8 | 0.200, 0.258, 0.251, 0.165, 0.282 |
| C dedup | 0, 1, 2, 0, 6 | 1, 2, 0, 0, 2 | 0.194, 0.234, 0.225, 0.165, 0.271 |
| eswap 0.50 | 28, 46, 36, 5, 15 | 5, 5, 2, 0, 4 | 0.258, 0.334, 0.313, 0.185, 0.295 |
| eswap 0.80 | 2, 11, 11, 0, 5 | 4, 4, 1, 0, 4 | 0.198, 0.256, 0.248, 0.165, 0.273 |

R2 and every X are in item2b_edge_scan.csv. No muon is gained by any variant under R2. eswap gains 1 BsToMuMu muon under R1 at X <= 0.7.

Muons still lost [M], R1 (under R2 the same, plus BsToMuMu 1:54:166529 at X = 0.75 and 0.8 and in C):
- ekeep 0.70: BsToMuMu 1:56:174801 (pT 5.7, eta -0.727, its KMTF SA |eta| 0.675).
- ekeep 0.75: also SingleMuPt100 1:89:8872 (KMTF SA |eta| 0.726) and BsToMuMu 1:99:306729 (0.723).
- ekeep 0.80: also ZMM 1:116:11553 (0.764) and 1:117:11638 (0.770).
- C: also BsToMuMu 1:58:180430, 1:99:309039 (barrel), 1:58:179623, 1:58:180940 (overlap), KMTF SA |eta| 0.836-0.887.

What it means.
- The KMTF SA that the dedup removes as duplicates and the KMTF SA of the muons it loses sit at the same |eta(SA)|, about 0.67 to 0.89. A band in |eta(SA)| cannot separate them.
- Keeping the edge KMTF SA (ekeep) with X <= 0.65 loses no muon but brings back every duplicate. At X = 0.8 it still loses 5 of the 9 muons that C loses and leaves 51 R1 duplicates (C leaves 5).
- Swapping in the KMTF SA and removing the OMTF partner (eswap) loses many more muons than C at every X (R1 at X = 0.8: 29 lost, C 9). The kept KMTF SA have wrong eta near the edge (issue 5).
- A variable that separates the real edge muons from the wrong-eta duplicates (for example the sign of the KMTF eta against the OMTF eta) was not tested [P].

## Item 3. OMTF surface fallback (item3_omtf_fallback.png, item3_omtf_fallback.csv, item3_omtf_cost.csv, item3_recovered_muons.csv)
Change: an omtf SA uses the track at MB1 when the track has no ME2 position. No muon is lost in any sample, list or rule [M].
Gains appear only in BsToMuMu [M]:
- Release list: 0 gained (the release has no omtf SA in the barrel).
- Bypass: barrel R1 120 to 126 (+6), R2 143 to 148 (+5); overlap R1 and R2 96 to 99 (+3).
- Bypass + dedup: barrel R1 116 to 123 (+7), R2 137 to 144 (+7); overlap 94 to 97 (+3).
- Truth muons whose R1 SA is omtf, BsToMuMu barrel: bypass 10/18 to 16/18, dedup 18/27 to 25/27.
- Cost: omtf SA in BsToMuMu bypass, tracks inside per SA 0.715 to 0.769, R2 unmatched omtf SA 119 to 107. Other samples change by 0 to 7 tracks in total.

BsToMuMu barrel muons recovered (run:lumi:event, truth pT, eta) [M], all with a track that has an MB1 and no ME2 position:
1:58:179623 (4.74, -0.790), 1:58:179689 (4.94, 0.823), 1:58:180733 (4.11, 0.758), 1:54:166536 (3.38, -0.773), 1:56:174928 (4.03, 0.810), 1:99:308100 (4.80, 0.715). With dedup also 1:56:174801 (5.66, -0.727). Under R2 with bypass 1:58:179623 is not among the gains (already found by another SA).
Overlap: 1:56:173898 (3.57, -0.940), 1:56:174108 (3.67, -0.888), 1:99:307148 (3.37, -1.013).
Two of the muons the dedup loses under R2 (1:58:179623) or R1 (1:56:174801) come back with the fallback.

## Item 4. Held-out test (item4a_heldout.png, item4a_heldout.csv, item4b_parity.png, item4b_parity_containment.csv, item4b_omtf_tail.txt)
(a) True track inside the windows of the R1 SA, release list [M]:
- U1, pooled over samples: used barrel 90/90, overlap 28/28, endcap 94/94. Not used barrel 795/797 (0.997 [0.994,0.999]), overlap 354/358 (0.989 [0.980,0.994]), endcap 837/838.
- U1, same sample (SingleMuPt10 only has both): used 47/47, 16/16, 69/69; not used 194/194, 83/83, 198/198.
- U2, pooled: used 678/679, 277/277, 720/721; not used 207/208, 105/109 (0.963 [0.935,0.981]), 211/211. The 4 overlap misses not used are BsToMuMu (66/70).
- Phi-only association (step 5b), U1 pooled, not used: barrel 895/898, overlap 361/384 (0.940), endcap 837/850. The misses are mostly BsToMuMu (overlap 81/104, endcap 94/107).
(b) Event-number parity, loose association, release list, 95% / 99% containment (even, odd) [M]:
- bmtf |dphi| 0.024 / 0.062 and 0.025 / 0.089; window 0.08 holds 0.993 and 0.987.
- emtf |dphi| 0.015 / 0.035 and 0.019 / 0.030; |deta| 0.047 / 0.075 and 0.044 / 0.070; windows hold 0.99 or more.
- bmtf |deta| 0.27 / 0.76 and 0.23 / 0.72 (release, issue 5 wrong-sign eta); bypass 0.19 / 0.34 and 0.14 / 0.45. Window 0.5 holds 0.970 and 0.972 (release), 0.996 and 0.990 (bypass).
- omtf |deta| 0.18 / 0.52 (even) and 0.51 / 0.85 (odd); |dphi| 0.072 / 0.22 and 0.115 / 0.22. Window 0.1 in eta holds 0.877 and 0.867.
- The omtf 95% points differ between halves beyond their intervals because about 13% of loose-associated omtf SA sit in a flat tail beyond the window. The fraction inside is the same in both halves. 63 of the 64 omtf SA beyond |deta| 0.1 are BsToMuMu (truth pT median 4.2), and only 1 of the 64 has an SA within dR 0.1 of the truth (item4b_omtf_tail.txt).
- With R1, every track finder has |dphi| 99% containment at or below 0.08 in both halves (bmtf 0.055, 0.053; omtf 0.071, 0.078; emtf 0.023, 0.026).

Summary. The fixed windows keep the true track as well on events that were not used for the choice as on the events that were, within the intervals, in every region. The only lower values are BsToMuMu overlap (66/70 under U2), a sample barely in the choice. Split by event parity, the dphi windows contain 99% of the truth-matched pairs in both halves for bmtf and emtf, and the containment points agree between halves. For omtf the 95% and 99% points are not stable, because a tail of low-pT BsToMuMu SA with eta off by 0.1 to 0.8 sets them. The fraction inside the windows is the same in both halves. No new windows were chosen.

## Commands
Environment: source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src; cmsenv.
~/csa28/exchange/muhlt/code/analysis/run_sa_choice_v8.sh runs, with OMP/OPENBLAS/MKL threads 1 and nice 15:
- sa_choice_v8.py <sample> data (per sample, writes data/<sample>/muons.csv, sas.csv, events.csv, pairs.csv)
- sa_choice_v8_validate.py data (logs/validate.log)
- sa_choice_v8_report.py data . (items 1-4, tables.txt)
- sa_choice_v8_edge_report.py data . (item 2b)
Diagnostic: sa_choice_v8_omtf_tail.py > item4b_omtf_tail.txt. Logs in logs/. The full run takes about 1 to 2 minutes.

## Not checked independently
Every number here. No fresh agent has recomputed them. The validation against v6/v6-bypass/v7 checks only that the v8 code reproduces the earlier code, which shares its definitions. The emulations (kmtfkeep, ekeep, eswap) approximate the cleaner pairing by phi and were not compared with a CMSSW run.
