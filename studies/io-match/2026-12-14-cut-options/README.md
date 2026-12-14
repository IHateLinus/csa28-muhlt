# Inside-out segment match, three |dx| cut options (14 Dec 2026)

Status: candidate. Not checked by an independent recomputation yet. Made by a sub-agent of the muhlt session.

## Question
Which of three per-station |dx| cuts gives the fewest non-muon tracks matched to muon segments at equal muon efficiency, in the inside-out HLT muon path (general tracks matched to DT, CSC and GEM segments by the copy of the release tracker-muon builder, |dx| only, window opened to 50 cm)?
A. Yagil 14 Dec 2026, "1+2", "can we combine 1 and 2 ?".

- Option 1. One cut C per station, cut = C.
- Option 2. cut = sqrt(a^2 + (k/p)^2) per station, p = track momentum.
- Combined. cut = min(sqrt(a^2 + (k/p)^2), C).
- Release point. |dx| < 3 cm in every station.
- A scale factor f multiplies every cut of an option.

## Data
- Ntuples probe-v11b pilot, CMSSW_20_1_0_pre5, PU200, D128 geometry, /ceph/users/yagil/muhlt/probe-v11b-pilot/{singlemupt10,singlemupt100,zmm,bstomumu}_numEvent500.root.
- All four jobs ended with "RUN END rc=0" and no "Begin Fatal" (logs checked 09:03 PT).
- Events. SingleMuPt10 500, SingleMuPt100 500, ZMM 435 (its 5 input files hold 435 events), BsToMuMu 500.
- Even events (set the cuts) and odd events (test) per sample are in tables/events.csv.
- Only inside-out branches are read (evt, trk_, tp_, io_). No L1 and no outside-in branch.

## Definitions
- Prompt signal muon. tp_ entry with sqrt(vx^2+vy^2) < 1 cm, pT > 2, |eta| < 2.4.
- Muon track (for setting the cuts). General track whose trk_tp is a prompt signal muon.
- Muon (efficiency denominator). Prompt signal muon whose best general track (tp_trk) exists and has pT > 2. Its stations are the stations of that track.
- Other track (rate denominator). General track with pT > 2 and trk_tp < 0. Tracks of non-prompt signal muons are in neither class.
- Track momentum p = trk_pt cosh(trk_eta).
- Matched station. One of the station's chambers has a segment (any segment, no truth) with |dx| below the cut. In practice the smallest |dx| over all segments of the station is compared with the cut.
- Stations counted. DT1-4 and CSC1-4. GEM cuts are derived and listed but GEM stations are never counted.
- Muon efficiency. Muons with >= 2 (also >= 1) matched stations over muons.
- Other-track rate. Other tracks with >= 2 (also >= 1) matched stations, per event and as a fraction of all other tracks.

## Choices that can change the result (not fixed by data)
1. Containment 95% per station (given in the task).
2. All four samples pooled to set the cuts. The pooled momentum spectrum sets which momenta dominate each option-1 quantile.
3. Even evt sets the cuts, odd evt tests them.
4. One entry per (muon track, station) = the smallest |dx| of the muon's own segments (io_seg_tp == trk_tp) in that station. A station with no own segment gives no entry.
5. Option 1 needs at least 100 entries per station. Option 2 uses equal-population momentum bins, nbins = min(10, N // 50), needs at least 4 bins. The 95% quantile per bin is placed at the median p of the bin.
6. Option 2 fit. Weighted least squares, bin uncertainty from 200 bootstrap resamples (seed 12345), a and k bounded to be >= 0.
7. Equal-efficiency point. For options 2 and combined, the smallest f that gives at least as many passing muons as the reference, found on the odd events of each sample. The reference is option 1 at f = 1 (also given: the release 3 cm point). This reads the efficiency-rate curve at one point. It is not a single trigger setting, because f differs per sample.
8. A single-f variant (one f per option for all samples, chosen on even events of all samples pooled to match option 1 f = 1 there, then tested on odd events) is also given, in results/single_f_odd.csv.
9. Uncertainties. Clopper-Pearson 68.27% for efficiencies and fractions, Garwood 68.27% for counts. The difference in other-track counts between two options on the same events is paired: diff = c - b, sigma = sqrt(b + c), with b, c the tracks passing only the reference or only the other option. Tracks in one event are treated as independent (not checked).
10. Momentum bins for efficiency vs p: 2, 3, 5, 7, 10, 15, 20, 30, 50, 100, 200, 500, 1000 GeV, overflow above 1000 counted in the legend (0 in every sample).

## Results [M], from results/summary.txt

### Cuts at f = 1 (cm), set on even events, all samples pooled
| station | entries (= muons) | option 1 C (bootstrap err) | option 2 a | option 2 k [cm GeV] | chi2/ndf | option 2 at p = 10 / 50 / 100 GeV | combined at p = 10 / 50 / 100 |
|---|---|---|---|---|---|---|---|
| DT1 | 642 | 15.2 (1.9) | 0.00 (at bound) | 109 +- 4 | 43.0/8 | 10.9 / 2.18 / 1.09 | 10.9 / 2.18 / 1.09 |
| DT2 | 581 | 18.3 (2.2) | 0.00 (at bound) | 162 +- 7 | 40.3/8 | 16.2 / 3.24 / 1.62 | 16.2 / 3.24 / 1.62 |
| DT3 | 458 | 18.0 (1.2) | 0.00 (at bound) | 178 +- 11 | 14.2/7 | 17.8 / 3.56 / 1.78 | 17.8 / 3.56 / 1.78 |
| DT4 | 416 | 20.7 (1.9) | 0.00 (at bound) | 253 +- 23 | 3.0/6 | 25.3 / 5.05 / 2.53 | 20.7 / 5.05 / 2.53 |
| CSC1 | 854 | 8.27 (1.59) | 0.13 +- 0.14 | 104 +- 6 | 22.5/8 | 10.4 / 2.08 / 1.05 | 8.27 / 2.08 / 1.05 |
| CSC2 | 834 | 12.5 (1.2) | 0.06 +- 0.47 | 172 +- 8 | 18.9/8 | 17.2 / 3.44 / 1.72 | 12.5 / 3.44 / 1.72 |
| CSC3 | 743 | 12.3 (1.2) | 0.19 +- 0.28 | 195 +- 7 | 14.4/8 | 19.5 / 3.91 / 1.96 | 12.3 / 3.91 / 1.96 |
| CSC4 | 692 | 13.9 (1.0) | 0.04 +- 1.83 | 232 +- 9 | 14.7/8 | 23.1 / 4.63 / 2.32 | 13.9 / 4.63 / 2.32 |
| GEM station 0 (GE0) | 222 | 1.63 (0.31) | 0.43 +- 0.04 | 43 +- 4 | 10.9/2 | 4.35 / 0.97 / 0.61 | 1.63 / 0.97 / 0.61 |

- In the DT stations a runs to its bound 0. The constant term is not determined there (its fit error is meaningless) and the cut is k/p.
- The fit describes DT1 and DT2 poorly (chi2/ndf 43/8 and 40/8). The other stations are 14-23 for 8 dof in the CSC.
- The lowest momentum bin of DT1 has a 95% quantile of 47 cm, close to the 50 cm window. Quantiles near the window are biased low by it.
- GEM. Only GEM station 0 (GE0) appears in the builder output (37213 track-station rows). GE1/1 and GE2/1 never appear. Why is not checked. GEM is not counted in the station requirement.
- On a synthetic sample with known answer (a = 0.98, k = 39.2) the fit code gave a = 1.035 +- 0.040, k = 36.5 +- 1.2. The k pull of -2.3 comes from placing each bin's quantile at the bin's median p [I].
- Containment on odd events (results/containment_odd.csv). Option 1 0.940 to 0.965, option 2 0.922 to 0.972, combined 0.890 to 0.942. The combined cut is tighter than both by construction, so its containment is below 95% at f = 1.

### Equal muon efficiency, odd events, >= 2 matched DT/CSC stations (reference option 1 at f = 1)
diff = other tracks passing minus option 1, paired sigma.

| sample (odd events) | option | f | muons passing | other tracks passing (68% interval) | per event | diff vs option 1 |
|---|---|---|---|---|---|---|
| SingleMuPt10 (250) | option 1 | 1 | 425/437 = 0.973 | 788 [760, 817] of 63287 | 3.15 | 0 |
| | option 2 | 1.420 | 425/437 | 1645 [1604, 1687] | 6.58 | +857 +- 30 |
| | combined | 1.420 | 425/437 | 1136 [1102, 1171] | 4.54 | +348 +- 19 |
| | release 3 cm | 1 | 260/437 = 0.595 | 147 [135, 160] | 0.59 | (other efficiency) |
| SingleMuPt100 (250) | option 1 | 1 | 414/416 = 0.995 | 792 [764, 821] of 64214 | 3.17 | 0 |
| | option 2 | 3.892 | 414/416 | 2505 [2455, 2556] | 10.0 | +1713 +- 41 |
| | combined | 3.892 | 414/416 | 2467 [2417, 2518] | 9.87 | +1675 +- 41 |
| | release 3 cm | 1 | 413/416 = 0.993 | 165 [152, 179] | 0.66 | (other efficiency) |
| ZMM (217) | option 1 | 1 | 311/317 = 0.981 | 682 [656, 709] of 55932 | 3.14 | 0 |
| | option 2 | 1.462 | 311/317 | 1461 [1423, 1500] | 6.73 | +779 +- 28 |
| | combined | 1.462 | 311/317 | 1018 [986, 1051] | 4.69 | +336 +- 19 |
| | release 3 cm | 1 | 285/317 = 0.899 | 147 [135, 160] | 0.68 | (other efficiency) |
| BsToMuMu (246) | option 1 | 1 | 303/455 = 0.666 | 837 [808, 867] of 65473 | 3.40 | 0 |
| | option 2 | 0.790 | 303/455 | 941 [910, 973] | 3.83 | +104 +- 17 |
| | combined | 1.032 | 303/455 | 827 [798, 857] | 3.36 | -10 +- 8 (no material difference) |
| | release 3 cm | 1 | 144/455 = 0.316 | 161 [148, 175] | 0.65 | (other efficiency) |

- At the release efficiency of each sample, option 1 needs f = 0.15 to 0.22 and passes fewer other tracks than the release cut in all four samples: SingleMuPt10 121 vs 147 (-26 +- 6), SingleMuPt100 86 vs 165 (-79 +- 9), ZMM 94 vs 147 (-53 +- 7), BsToMuMu 131 vs 161 (-30 +- 6). Option 2 and combined pass more than the release there, except BsToMuMu combined (+7 +- 6, no material difference).
- >= 1 station, option 1 f = 1 reference: same ordering. Option 2 is worse by +212 +- 32 (BsToMuMu) to +3040 +- 55 (SingleMuPt100). Combined is worse by +770 to +2681 in the three high-momentum samples and better in BsToMuMu, -149 +- 15 (4487 vs 4636 other tracks at 335/455 muons).
- Single f per option chosen on pooled even events (results/single_f_odd.csv). Option 2 (f = 1.041) and combined (f = 1.260) pass more other tracks than option 1 in every sample (z from 12 to 20 at >= 2 stations, 17 to 27 at >= 1), and lose muons in SingleMuPt10, SingleMuPt100 and ZMM while gaining them in BsToMuMu. Their efficiencies differ per sample, so this table is not an equal-efficiency comparison per sample.
- The equal-efficiency points of SingleMuPt100 (f = 3.89) and of the high-efficiency points in general are set by the last one to three muons in the tail. The whole curves in results/eff_vs_other_ge2.png give the same ordering at every efficiency for SingleMuPt10, SingleMuPt100 and ZMM. For BsToMuMu the three curves lie close together over the whole range.

### Where the difference comes from
- Other tracks passing at f = 1, >= 2 stations, all samples, odd events [M], by track p. Option 1 3099 (p < 5 29, 5-10 1392, 10-20 1520, >= 20 158). Option 2 4641 (107, 2707, 1750, 77). Combined 2956 (29, 1392, 1458, 77). Release 620 (4, 263, 327, 26). This was an ad hoc check with the study's code, not saved as a table.
- Reading [I]. Most other tracks that reach two stations have p 5 to 20 GeV. Option 2 is looser than option 1 there (k/p reaches 10-35 cm at p = 5-10), so it admits about twice as many of them. At high p option 2 is very tight (1-2.5 cm at 100 GeV), which costs the high-momentum muons in their tails, so f must rise to recover them, which loosens the cut at low p further. A momentum-dependent cut follows the muon's multiple scattering, and the background lives where that scattering is large.
- Efficiency vs track p (results/eff_vs_p_ge2.png, at the equal-efficiency points). The release 3 cm cut loses muons below about 30 GeV (SingleMuPt10 0.28 to 0.40 in 7-20 GeV, BsToMuMu below 0.5 under 20 GeV). The three options differ little in efficiency vs p at equal total efficiency. In BsToMuMu option 2 (f = 0.79) is higher at 5-7 GeV and lower at 15-30 GeV than option 1.

## Reading
- Option 1 (one cut per station) gives the fewest other tracks at equal muon efficiency in SingleMuPt10, SingleMuPt100 and ZMM, for >= 2 and >= 1 stations, by many standard deviations. Option 2 is the worst. The combined option lies between.
- In BsToMuMu the three options are close. Combined equals option 1 at >= 2 stations (-10 +- 8) and is better at >= 1 station (-149 +- 15).
- Option 1 scaled down (f about 0.2, cuts about 2-4 cm) passes fewer other tracks than the release 3 cm cut at the release efficiency, in all four samples.
- This argues against the momentum-dependent forms for this purpose. It does not say which f to choose. That is a separate choice of operating point.

## Not checked
- No independent recomputation yet. Every number above is a candidate.
- The station requirement counts DT and CSC only. GEM (only GE0 present) and RPC are not used. Why GE1/1 and GE2/1 never appear is not checked.
- Tracks in the same event are treated as independent in the uncertainties.
- One pileup condition (PU200), one geometry (D128), one release, 435-500 events per sample. Cuts are set on about 1000 events pooled from four samples with different momentum spectra.
- Other functional forms for option 2 (for example a fit to a width instead of a quantile, or fitting 1/p^2 terms in a different way) are not tried.
- The release reference is the |dx| < 3 cm cut alone as applied here on the stored |dx|. It is not a run of the release configuration (which also has pull cuts).
- The effect of the 50 cm window on quantiles near 50 cm (DT lowest p bins).

## Files
- code/make_tables.py. ROOT ntuples to tables/ (station_table.csv.gz, muon_table.csv.gz, events.csv). The station table is complete for every option because each cut depends only on station and p.
- code/cut_options.py. Tables to results/. code/run.sh runs both (run.sh stage2 runs only the second).
- results/option1_cuts.csv, option2_fits.csv, option2_fit_points.csv, cuts_f1.csv. Cut values and fits.
- results/containment_odd.csv. Containment of own segments on odd events.
- results/scan_odd.csv. Efficiency and other-track counts per sample, option and f (0.05 to 3, step 0.01).
- results/equal_eff_odd.csv, single_f_odd.csv. Comparison tables with counts and intervals.
- results/eff_vs_p_odd.csv. Counts behind the efficiency vs p plots.
- results/muon_ratios.csv.gz. Per muon, the ratios of smallest |dx| to cut for each option (second smallest station = r2).
- results/cuts_vs_p.png, eff_vs_other_ge2.png, eff_vs_other_ge1.png, eff_vs_p_ge2.png, eff_vs_p_ge1.png.
- run.log, run-stage2.log. Logs of the runs.
