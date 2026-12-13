# gmt-dedup plots, 13 Dec 2026 (made 12:46-12:56 PT)

Plots for the position-based duplicate cleaning in the bypass GMT cleaner (option interStubDPhiMax in the inter-track-finder cleaning).
The tolerance is not decided. 0.001 rad is the recommendation of the study.
Request of A. Yagil, 13 Dec 2026 12:46 PT, "no plots tio justify cuts. or failures. or dup cut." These plots cover the dup cut.

Conditions on every plot. CMSSW_20_1_0_pre5, PU200, D128, gmtbypass variant r120bz (emtfRelsMin 120, barrel stub eta from z, omtfMinStubs 2).
Samples. SingleMuPt10 500 events, ZMM 260 events, TTbar 200 events. These are the events of the study (results-*.txt).
Status. Not checked by an independent recomputation.

## Plots

### 1. dphi_pairs.png / .pdf
Message. Stubs of the same muon on candidates from two track finders sit at |dphi| = 0 in 952 of 964 pairs, while distinct stubs in one chamber also occur below 0.03 rad and a few below 0.001 rad.
- Rows are samples. Left column: KMTF vs OMTF candidates (barrel DT stubs). Right column: OMTF vs EMTF candidates.
- Each panel has a separate bin for |dphi| < 1e-6 rad (zero at the 1e-6 precision of the CSV dump) and a log axis from 1e-6 to pi.
- Same truth muon pairs [M]. SingleMuPt10 47 KMTF-OMTF (46 at 0, max 0.0169) and 581 OMTF-EMTF (578 at 0, max 0.0209). ZMM 44 (43 at 0, max 0.0037) and 236 (230 at 0, max 0.0175). TTbar 9 (9 at 0) and 47 (46 at 0, max 0.0128). Total 964, of which 952 at 0, 12 between 0.0037 and 0.021 rad.
- Different truth muons [M]. 0 pairs in all samples.
- One candidate not matched to a prompt truth muon [M]. 110, 81, 24 KMTF-OMTF pairs, all at 0. OMTF-EMTF 17 and 20 at 0 (SingleMuPt10, TTbar). ZMM 3 pairs at 0.054, 0.054 and 0.093 rad, not at 0.
- Distinct stubs in one chamber, l1tStubsGmt:tps, bx 0 [M]. Barrel (type 1) within 0.001 rad: 5 of 81, 6 of 61, 6 of 44. Within 0.03 rad: 70 of 81, 55 of 61, 33 of 44. Endcap (type 0) within 0.001 rad: 0 of 597, 0 of 343, 0 of 214. Within 0.03 rad: 282 of 597, 159 of 343, 95 of 214.
- CSV. csv/dphi_pairs.csv (binned counts), csv/dphi_pairs_summary.csv (counts at 0, <= 0.001, <= 0.03, max).

### 2. dups_unmatched.png / .pdf
Message. Turning the option on (0.001 rad) removes BMTF copies of OMTF muons. Barrel and overlap duplicates and unmatched SA muons per event go down, the endcap is unchanged, and one ZMM barrel muon is lost.
- Option off is r120bz (equal to r120bzoff). Option on is r120bzd1. r120bzd30 and r120bzd30e are identical to r120bzd1 row by row.
- Duplicates, found with >= 2 SA / found, off -> on [M].
  SingleMuPt10 barrel 27/251 -> 19/251, overlap 29/131 -> 22/131, endcap 66/411 -> 66/411.
  ZMM barrel 13/114 -> 3/113, overlap 7/78 -> 6/78, endcap 34/170 -> 34/170.
  TTbar barrel 4/45 -> 2/45, overlap 4/21 -> 2/21, endcap 3/30 -> 3/30.
- Efficiency, found / prompt truth muons [M]. Unchanged except ZMM barrel 114/131 -> 113/131 (1 lost, 0 gained). Lost muon: event (1, 114, 11356), described in logs/dup_types.txt.
- Unmatched SA muons, off -> on [M]. SingleMuPt10 94 -> 59 in 500 events (0.188 -> 0.118 per event), all from BMTF (51 -> 16). ZMM 58 -> 27 in 260 (0.223 -> 0.104), BMTF 38 -> 7. TTbar 26 -> 19 in 200 (0.130 -> 0.095), BMTF 12 -> 5. OMTF and EMTF unchanged.
- SA muons by track finder, off -> on [M]. BMTF 342 -> 282, 167 -> 118, 74 -> 62. OMTF and EMTF unchanged.
- Error bars 68 % Clopper-Pearson (fractions) and Garwood (counts). TTbar counts are small (2 to 4 per bin), read them as counts.
- CSV. csv/dups_unmatched.csv.

### 3. tolerance_scan.png / .pdf
Message. In these samples the output is the same for every tolerance from 0 to pi, so the data give no upper limit on the tolerance. The cut that matters is the same-chamber requirement, and the samples contain no case where a looser phi window changes a candidate.
- Top. Output of a python emulation of BypassSAMuonCleaner::cleanTFMuons versus interStubDPhiMax, 67 values (0, 1e-6 to pi log-spaced, plus 0.001 and 0.03), as on minus off.
- Validation of the emulation [M]. Candidate by candidate (track finder, number of stubs, stub layers, pt, eta, phi), the emulation equals the stored cmsRun outputs r120bz, r120bzd1, r120bzd30 and r120bzd30e in every event of all three samples (0 events differing, logs/emul-*.log). The stored r120bz in tables/byp-*.csv is also reproduced.
- Result [M, emulation]. Every tolerance from 0 to pi gives one output per sample. SingleMuPt10 BMTF 342 -> 282, duplicates 122 -> 107, unmatched 94 -> 59, found 793 -> 793. ZMM BMTF 167 -> 118, duplicates 54 -> 43, unmatched 58 -> 27, found 362 -> 361. TTbar BMTF 74 -> 62, duplicates 11 -> 7, unmatched 26 -> 19, found 96 -> 96.
- Bottom. Fraction of the stub-pair populations of plot 1 with |dphi| <= tolerance. Same-muon pairs reach 100 % at 0.021 rad. Distinct barrel stubs in one chamber are 6 to 14 % within 0.001 rad and 75 to 90 % within 0.03 rad. Distinct endcap stubs are 0 % within 0.001 rad and 44 to 47 % within 0.03 rad.
- What is not bounded [I]. With about 960 events, no different-muon pair shares a chamber across track finders, so the risk that a wide window merges two muons is not measured. The bottom panel shows that such stubs exist close together in one chamber. Two muons in one chamber (close dimuons, showers) would test it. 0.001 rad keeps every endcap distinct-stub pair apart and every 0 rad pair together.
- CSV. csv/tolerance_scan.csv (top), csv/tolerance_pairs_cumulative.csv (bottom), csv/emul-<sample>_scan.csv (full emulation output per tolerance, all regions and track finders).

## Inputs
All from the study tables, no cmsRun.
- tables/sp-<sample>_pairs.csv (code/stub_pairs.py), tables/collpairs-<sample>.csv (code/stub_coll_pairs.py).
- tables/dedup-<tag>_truth.csv, _unmatched.csv and dedup-<tag>.csv (code/eff_dedup.py, code/dump_dedup.py).
- tables/kmtf-<sample>.csv and tables/byp-<sample>.csv (code/dump_stubs.py) for the emulation, and the probe-v7 ntuples for truth:
  SingleMuPt10 /ceph/users/yagil/muhlt/probe-v7/singlemupt10-pre5-pu200-d128-f1 and -f2to5, ZMM zmm-pre5-pu200-d128-f1to3, TTbar ttbar-pre5-pu200-d128-f2 and -f3.

## Code and commands
Python is the cmsenv python of /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5-gmtbypass/src, with OMP, OPENBLAS and MKL_NUM_THREADS=1 and nice -n 19.
- code/common.py. Labels, conditions, colours.
- code/emulate_clean.py, run by code/run_emulate.sh, for example
  `code/run_emulate.sh zmm zmm-260 /ceph/users/yagil/muhlt/probe-v7/zmm-pre5-pu200-d128-f1to3/probe_numEvent300.root > logs/emul-zmm.log`
- code/plot_dphi.py, code/plot_dups.py, code/plot_scan.py, each run as `cd code && python3 <script>.py`. plot_scan.py reads csv/emul-*_scan.csv.

## Cross-checks of the counts
- Plot 2 numbers equal results-singlemu.txt, results-zmm.txt and results-ttbar.txt line by line (duplicates, efficiency, unmatched, SA per track finder, lost and gained).
- Plot 1 counts equal logs/stub_pairs.txt (n, exact zeros, max per track-finder pair and truth label) and logs/collpairs_1mrad.txt (678, 404 and 258 distinct pairs; 5, 6 and 6 within 0.001 rad, all barrel).
- Plot 3 duplicate totals equal the sums of the regional duplicates in results-*.txt (122 -> 107, 54 -> 43, 11 -> 7).

## Caveats
- |dphi| is known to 1e-6 rad only (offline_coord1 dumped with 6 decimals). The C++ compares in float. "0" means below 1e-6.
- Plot 1 pairs are between pre-clean candidates. Some of them are removed by the intra-track-finder cleaning before the inter-track-finder step, so plot 1 is a superset of what the option acts on. Plot 3 top accounts for this through the emulation.
- 17 distinct endcap stub pairs in one chamber have |dphi| > 0.5 rad (up to 2.3 rad), all with tfLayer 1-1 at depth 3 or 3-3 at depth 4. Not understood. It may mean offline_coord1 or phiRegion is not what the plot assumes for those stubs.
- The remaining endcap duplicates (EMTF-EMTF and OMTF-OMTF pairs, logs/dup_types.txt) are not touched by this option.
