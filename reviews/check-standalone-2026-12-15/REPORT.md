# Check of the light standalone muon build (independent checker)
15 Dec 2026, 17:31 PT. Model claude-fable-5-2. Skill file how-ayagil-works SKILL.md, 19932 bytes, dated 15 Dec 08:08.

**No truth, track or L1 in the building: PASS. The numbers: PASS (every count reproduced exactly). The reading of the numbers has weak points, listed below.**

All numbers are [M], odd events, 200 pileup, ntuple probe-v14-prod-v1, 150 files, 13707 events. Candidates from cands-v1.npz. Truth read from the ntuples with my own code. My code and tables are in this folder (code/, out/).

## 1. What enters the building
- Candidates from all segments use the ms_ branches and the constants only. Test: I built them from a read of the ms_ branches and evt alone, all truth, track and io_ branches absent. Result identical to the stored candidates in 22 of 22 files (10 BsToMuMu, 10 MinBias, 2 ZMM).
- No L1 branch is read anywhere in light_sa.py. No event selection is applied.
- Candidates from leftover segments use the tracker tracks and the track-segment match by construction (to remove used segments). That form is not "segments alone".
- Rerun of the builder on those 22 files: candidates and truth rows identical to the stored ones, bit for bit (11989 candidates, 314182 truth rows).
- Constants. The fit selects even events in the code. A refit reproduces out/constants.npz bit for bit. A refit with the odd events removed from the input differs in 20 of 24158 true pairs. Cause: two segments with the same x in one chamber, and an unstable sort decides which one gets the truth link. No information of odd events enters. With those constants the BsToMuMu and ZMM counts are identical, MinBias goes from 1.2022 to 1.2025 candidates per event.
- The truth link exists only for segments near a tracker track (their README says so). The windows are therefore tuned on muons that have a track.

## 2. My numbers next to theirs (stage 1 was saved in out/stage1 before I opened their tables)
Found = candidate pT > 3 GeV within dR 0.2. Prompt true muons pT > 3 GeV, |eta| < 2.4, made within 1 cm.

| BsToMuMu | muons | found, all segments (mine / theirs) | found, leftover segments | matched track | track or leftover |
|---|---|---|---|---|---|
| barrel | 1377 | 929 / 929 (67.5 +- 1.3%) | 88 / 88 | 965 / 965 | 1044 / 1044 |
| overlap | 694 | 487 / 487 (70.2 +- 1.7%) | 57 / 57 | 499 / 499 | 547 / 547 |
| endcap | 1649 | 1482 / 1482 (89.9 +- 0.7%) | 104 / 104 | 1590 / 1590 | 1631 / 1631 |
| all | 3720 | 2898 / 2898 (77.9 +- 0.7%) | 249 / 249 | 3054 / 3054 | 3222 / 3222 |
| ZMM all | 649 | 618 / 618 (95.2 +- 0.8%) | 25 / 25 | 631 / 631 | 643 / 643 |

BsToMuMu by pT, all segments, found / muons:

| pT | barrel | overlap | endcap |
|---|---|---|---|
| 3-4 | 73 / 402 (18%) | 66 / 224 (29%) | 375 / 480 (78%) |
| 4-5 | 202 / 278 (73%) | 110 / 135 (81%) | 327 / 349 (94%) |
| 5-7 | 287 / 310 (93%) | 140 / 154 (91%) | 382 / 407 (94%) |
| 7-10 | 192 / 202 (95%) | 99 / 104 (95%) | 229 / 238 (96%) |
| above 10 | 175 / 185 (95%) | 72 / 77 (94%) | 169 / 175 (97%) |

Same as their a_found.csv in every bin I compared. ZMM has 15 muons below 10 GeV, so ZMM says nothing there. Full table out/stage1/eff.csv.

Muons with no tracker track (tp_trk < 0), counts: BsToMuMu 15 muons, 12 found (both forms). ZMM 6 muons, 5 found. Theirs the same.

MinBias, 2750 odd events, candidates per event, all regions:

| | candidates | in-time muon > 2 GeV | muon of another crossing > 2 GeV | no muon > 2 GeV |
|---|---|---|---|---|
| all segments, pT > 3 | 1.202 +- 0.021 | 0.122 +- 0.007 | 0.736 +- 0.016 | 0.344 +- 0.011 |
| pT > 5 | 0.346 +- 0.011 | 0.042 +- 0.004 | 0.244 +- 0.010 | 0.060 +- 0.005 |
| pT > 10 | 0.062 +- 0.005 | 0.006 +- 0.002 | 0.032 +- 0.003 | 0.024 +- 0.003 |
| leftover, pT > 3 | 1.056 +- 0.019 | 0.035 +- 0.004 | 0.710 +- 0.016 | 0.311 +- 0.010 |
| pT > 5 | 0.300 +- 0.011 | 0.008 +- 0.002 | 0.238 +- 0.009 | 0.054 +- 0.005 |
| pT > 10 | 0.054 +- 0.004 | 0.001 +- 0.001 | 0.031 +- 0.003 | 0.022 +- 0.003 |

Identical to theirs. My errors are the spread over events, theirs are sqrt(N). They agree within 3%.

pT of the nearest candidate against the true pT (BsToMuMu, median of pT candidate / pT true - 1, and half the 16-84% width): barrel +0.006, 0.076. Overlap +0.007, 0.099. Endcap +0.008, 0.166. Endcap above 10 GeV 0.26 (BsToMuMu), 0.33 (ZMM, pT mostly 30-50 GeV). Wrong charge 6 of 2967 in BsToMuMu, 6 of 618 in ZMM (all 6 in the endcap). Theirs (five samples together): barrel 0.06 to 0.10, overlap 0.09 to 0.15, endcap 0.13 to 0.30. Agreement. Table out/stage1/ptres.csv.

Differences beyond the uncertainty: none.

## 3. Weak points, ranked
1. **The MinBias rate is mostly real muons of other crossings, and the claim that they can be removed is not measured.** 0.74 of the 1.20 candidates per event above 3 GeV sit on a true muon of crossings -3 to +3. The match is real: chance level with the true phi turned by 90 degrees is 0.020 per event (3%), the candidate pT agrees with the true pT (median ratio 1.06) and the charge agrees in 99%. Each crossing from -2 to +3 gives as many candidates per true muon as the in-time crossing (0.15 to 0.16 against 0.14), crossing -3 gives half. So in this simulation a muon 75 ns out of time makes segments as well as an in-time muon. Whether a segment time cut removes them is unknown, the ntuple has no segment time. The truth list stops at crossings -3 and +3, so part of the 0.34 "no muon" may also be muons of earlier crossings. Table out/oot.txt.
2. **The gain of "track or leftover" (3222 against 3054, +168 muons) is mostly muons that have a tracker track.** Of the 168, 153 have a tracker track above 3 GeV that failed the track-segment match (pull cut f = 0.99, 2 stations), 3 have a track below 3 GeV, 12 have no track. 107 of the 168 are below 5 GeV. The gain measures the loss of the track-segment match more than muons the tracker missed. Its price is 1.06 extra candidates per MinBias event above 3 GeV.
3. **Muons without a tracker track are 21 in the test half** (15 BsToMuMu, 6 ZMM). 17 found. This is a count, no efficiency can be quoted. The constants were made from muons with a track.
4. **The README table is integrated over the BsToMuMu pT spectrum.** Barrel 67% is 18% at 3-4 GeV and 95% above 7 GeV. The README gives no pT split and no resolution. The csv files have both.
5. **The cone.** Chance matching does not flatter the efficiency: with the true phi turned by 90 degrees 50 of 3720 BsToMuMu muons are "found" (1.3%), by 180 degrees 15. But the direction of a candidate is coarse. BsToMuMu found, all segments: 51% at dR 0.05, 69% at 0.1, 78% at 0.2, 80% at 0.3. The split of the MinBias candidates moves with the cone: "no muon" per event above 3 GeV is 0.87 at 0.05, 0.62 at 0.1, 0.34 at 0.2, 0.20 at 0.3. The 0.34 is therefore an upper estimate of the candidates without any muon, and the 0.2 cone is needed because phi and eta at the beam line are poorly known, mostly at low pT.
6. **Dependence on the two choices** (same events, so the differences are real though modest):

| | BsToMuMu found of 3720 | barrel 3-4 GeV of 402 | track or leftover | MinBias cand. per event > 3 | no muon > 3 | cand. > 10 |
|---|---|---|---|---|---|---|
| chi2 < 5 | 2794 | 53 | 3197 | 1.084 | 0.288 | 0.047 |
| chi2 < 10 (theirs) | 2898 | 73 | 3222 | 1.202 | 0.344 | 0.062 |
| chi2 < 20 | 2926 | 89 | 3241 | 1.284 | 0.409 | 0.076 |
| no chi2 cut | 2740 | 99 | 3242 | 1.544 | 0.698 | 0.230 |
| windows 98% | 2829 | 54 | 3201 | 1.104 | 0.286 | 0.062 |
| windows 99% | 2886 | 64 | 3215 | 1.187 | 0.328 | 0.064 |
| windows 99.5% (theirs) | 2898 | 73 | 3222 | 1.202 | 0.344 | 0.062 |
| windows 100% | 2865 | 86 | 3228 | 1.219 | 0.379 | 0.070 |

The muon-of-another-crossing part stays 0.68 to 0.75 in every row. The chi2 cut removes mainly candidates without a muon, above 10 GeV a factor 4. Found drops with no chi2 cut and with 100% windows because more pairs merge into one candidate and its pT is taken from a worse pair. chi2 < 10 keeps 88 to 95% of the true pairs of the pair types in use (fit log), a correct chi2 with 2 degrees of freedom would keep 99.3%, so the errors in the chi2 are too small.
7. **The 99.5% window of a cell is set by its one or two largest muons** (cells start at 40 true muons). In the tie test of section 1 single windows moved by up to a factor 5 from 20 changed pairs. The end counts did not move, and even and odd halves agree (BsToMuMu found 77.8% even, 77.9% odd, MinBias 1.202 both), so no sign of overtuning.
8. A found muon can have several candidates. Their log: 76 of 3585 found muons have more than one candidate in the cone. Not in the README.
9. "Real, in time" counts any true muon above 2 GeV of the crossing, decays in flight included. A candidate above 3 GeV on a true muon of 1 to 2 GeV is counted as "no muon".

## 4. Not checked
- Whether the odd half was looked at before the choices were fixed. Files of earlier variants (run-c, run-d) hold both halves. Even and odd results agree, so it would have gained nothing visible.
- The "matched global track" flag. I took it from their code (release propagation, cut table of another study). 3054 is said to equal a checked number, I did not check that.
- chambers.csv (geometry dump of another study), assumed to be plain geometry.
- Whether segments of muons 25 to 75 ns out of time are realistic in this simulation, and what a segment time cut would do.
- GEM and ME0 are absent from the build. Timing and cost (f_cost.csv). The plot. The folder out/leftover-pt5, which appeared at 17:26 after the README.
- ZMM below 10 GeV (15 muons). Samples other than BsToMuMu, ZMM and MinBias.

Note. My `ps` listing for the load check showed command lines of btag jobs. I opened no btag or hgcal file. I changed nothing outside this folder and /ceph/users/yagil/muhlt/check-standalone/.
