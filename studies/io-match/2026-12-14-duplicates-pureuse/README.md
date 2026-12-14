# Duplicates next to real muons, and pileup reuse in MinBias (14 Dec 2026). NOT CHECKED, candidate

Request: A. Yagil 14 Dec 2026 about 15:08 PT, "do all as suggested" (two small independent questions).
All numbers below are [M] from the files in out/, made by the code in code/. None is independently recomputed.

## Question A. A second accepted track next to a real prompt muon
How often does a path accept a general track other than the muon's own track near a real prompt muon?

Definitions, imported unchanged from studies/io-match/2026-12-14-seeded-io/code/seeded_io.py.
- outside-in: track pT > 2 inside the windows of an L1 standalone muon (l1sb prompt) at its station (seeded_io "B").
- inside-out: track pT > 2 within dR < 0.02 of an L1 tracker muon at the origin, with >= 2 DT/CSC stations passing the
  provisional cuts (seeded_io "IOa").
- either: outside-in or inside-out.
- code/dup_near_muons.py copies the per-event block of seeded_io.one and keeps per-track flags. Asserted for every file:
  per-event counts of other tracks (B, IOa) equal seeded_io.one, the per-track table gives the same counts, and the
  per-muon flags (own track, own accepted by B and IOa) equal seeded_io.one muon by muon. All passed (out/run_dup_near_muons.log).
- Real prompt muon: tp pT > 2, |eta| < 2.4, production radius < 1 cm, and its own track (tp_trk) with pT > 2.
- Other track: pT > 2, not the own track, trk_tp < 0 or a different tp. dR at the origin to the own track.

Samples: probe-v11b pilot, PU200 D128 pre5. SingleMuPt10 500 ev, SingleMuPt100 500 ev, ZMM 435 ev, BsToMuMu 500 ev.
Muons left out because they have no own track with pT > 2: SingleMuPt10 3/862, SingleMuPt100 1/830, ZMM 1/645, BsToMuMu 3/927.

Muons with at least one accepted other track (all regions and pT), Wilson 68% intervals in out/summary.txt.

| sample | muons | outside-in dR<0.1 | inside-out dR<0.1 | either dR<0.1 | outside-in dR<0.3 | inside-out dR<0.3 | either dR<0.3 |
|---|---|---|---|---|---|---|---|
| SingleMuPt10 | 859 | 1 | 0 | 1 | 14 | 14 | 25 |
| SingleMuPt100 | 829 | 0 | 1 | 1 | 8 | 7 | 12 |
| ZMM | 644 | 2 | 1 | 2 | 9 | 6 | 13 |
| BsToMuMu | 924 | 3 | 3 | 5 | 23 | 13 | 30 |

- Within dR < 0.1 it is 0 to 5 muons per sample, at most 0.5%.
- Within dR < 0.3 it is 1.4% to 3.2% of muons (either path).
- In BsToMuMu, 12 of the 33 accepted other tracks within 0.3 are the other signal muon (a different tp), the rest trk_tp < 0.
  In the other samples all are trk_tp < 0.
- Region: nearly all are in the endcap (SingleMuPt10 23 of 25 within 0.3). Overlap has none in the three non-B samples.
- pT: bins with fewer than 30 muons are counts only (BsToMuMu 15-30 has 5 of 27, 30-80 1 of 5).
- Table per region and pT bin: out/a_muons_with_other_tracks.csv. Plot out/a_frac_muons_with_other_vs_pt.png.

Of the other tracks (trk_tp < 0, the seeded_io definition) accepted per signal event, the part near a real prompt muon.

| sample | path | accepted other tracks | within 0.1 of a muon track | within 0.3 |
|---|---|---|---|---|
| SingleMuPt10 | either | 505 | 1 | 27 |
| SingleMuPt100 | either | 523 | 1 | 14 |
| ZMM | either | 410 | 2 | 13 |
| BsToMuMu | either | 421 | 5 | 20 |
| SingleMuPt10 | outside-in | 146 | 1 | 15 |
| SingleMuPt100 | outside-in | 165 | 0 | 8 |
| ZMM | outside-in | 118 | 2 | 9 |
| BsToMuMu | outside-in | 91 | 3 | 15 |

- For either path it is 2.7% to 5.3% within 0.3 and at most 1.2% within 0.1. For outside-in alone, 4.8% to 16.5% within 0.3.
- Meaning [I]. The signal-sample estimate of other tracks per event is dominated by tracks far from the muons, so it is
  close to a pileup measurement. The part that MinBias cannot have is a few percent for either path, larger for outside-in
  alone. Whether a track near a muon is a split copy of the muon track or a pileup track that happens to sit there is not
  known from this ntuple (trk_tp < 0 only says it is not a signal muon).
- Plot out/a_dr_other_to_muon.png: dR of each accepted other track to the nearest muon own track, overflow bin >= 0.5,
  and the count of events with no muon track.

## Question B. Is the same pileup interaction mixed into several events?
Yes. Identical tracks appear in different events, in blocks.

Method (code/pileup_reuse.py). All 632,929 general tracks with pT > 2 of 2435 events (MinBias 5 files 500 ev, the 4
signal pilot files 1935 ev) are compared pairwise. Identical means |ln(pT1/pT2)| < 0.001, |deta| < 0.001, |dphi| < 0.001,
same charge, |dz1 - dz2| < 0.01 cm. Accidental matches: the same search with phi shifted by 0.5 rad finds 51 same-charge
cross-event pairs and 0 with |ddz| < 0.01, against 120,282 in the real search. No (run, lumi, event) appears twice.

Event pairs sharing at least N identical tracks.

| events compared | event pairs | >= 1 | >= 5 | >= 20 | largest |
|---|---|---|---|---|---|
| MinBias, same file | 24,750 | 7 | 7 | 6 | 100 |
| MinBias, different files | 100,000 | 55 | 53 | 48 | 201 |
| signal, same file | 468,645 | 251 | 242 | 221 | 272 |
| signal, different files | 1,402,500 | 622 | 603 | 543 | 262 |
| MinBias with signal | 967,500 | 451 | 441 | 401 | 225 |

- Few pairs share anything (about 0.05% of pairs), and those that do share a lot. MinBias pairs that share, median 71 of
  about 256 tracks per event. That is many interactions at once, the crude count by dz clusters is 20 to 50.
- Consecutive events of one file pair with consecutive events of another (for example 001505d3 events 17163, 17164 with
  00d6030b events 69112, 69113). Read as [I]: the pileup library is read in sequence, and two events whose starting points
  overlap share a long run of interactions.
- The two 27.64 GeV tracks of the minbias-fakes README are found: 001505d3 event 17163 and 00d6030b event 69112,
  pT 27.6408 and 27.6431, dz 1.666 and 1.667 cm. Those two events share 129 identical tracks.

Tracks (pT > 2) with an identical track in another event.

| sample | tracks | twin in another MinBias event | twin in another signal event | anywhere | fraction anywhere |
|---|---|---|---|---|---|
| MinBias | 128,312 | 8,411 (6.6%) | 33,105 | 38,356 | 0.30 |
| SingleMuPt10 | 128,102 | 6,379 | 33,769 | 38,873 | 0.30 |
| SingleMuPt100 | 128,266 | 10,826 | 35,715 | 42,608 | 0.33 |
| ZMM | 114,570 | 13,288 | 27,744 | 36,888 | 0.32 |
| BsToMuMu | 133,679 | 6,203 | 27,271 | 32,465 | 0.24 |

- 93 of the 500 MinBias events share tracks with another MinBias event. 322 of 500 share with some event of the 2435.
- Within the MinBias set the events form 445 groups (407 single events, 27 pairs, 5 triples, 6 groups of four).
- The MinBias passing objects of studies/io-match/2026-12-14-minbias-fakes: outside-in 4 of 29 have a twin in another
  MinBias event (13 of 29 in any event), inside-out 27 of 341 (115 of 341 in any event).

Meaning for the background-per-event intervals [I, with the measured check below].
- The 500 MinBias events are not independent. About 7% of their tracks occur twice within the set.
- For the current numbers it does not change the intervals. A bootstrap over the 445 linked groups gives the same 68%
  interval as the bootstrap over events: outside-in 0.058 per event, [0.046, 0.070] by events, [0.045, 0.071] by groups;
  inside-out 0.682, [0.640, 0.722] and [0.641, 0.723] (out/b_minbias_bootstrap_event_vs_cluster.csv). No material difference.
- It matters more when MinBias is compared with the signal samples or when more MinBias files are added. 30% of the
  MinBias tracks reappear in the signal events (13 of the 29 outside-in objects). The signal-sample pileup estimate and the
  MinBias measurement are partly the same interactions, so they are not two independent measurements. With more files
  from the same library the reuse fraction will grow.
- Proposal [P], for his choice: resample groups of linked events (as done here) by default, and when MinBias and signal
  are compared, count a reused interaction once or say the two are correlated.

Plot out/b_pileup_reuse.png: left, identical tracks per event pair (pairs with >= 1), overflow bin >= 300; right, per
event the fraction of its tracks that have a twin in another event.

## Choices (mine, for him to strike)
1. Question A counts only muons that have their own track with pT > 2 (8 of 3264 muons left out). dR is taken at the origin
   from the own track. Alternative: truth direction.
2. "Other track" includes another signal muon (his definition). Shown split (unmatched + other tp) in the tables.
3. The fraction "near a real muon" uses the seeded_io other tracks (trk_tp < 0) and the nearest muon own track in the event.
4. Regions by truth |eta| (barrel < 0.83, overlap < 1.24, endcap < 2.4), pT bins 2, 5, 10, 15, 30, 80 and above (seeded_io).
5. Intervals: Wilson 68% for fractions, bootstrap 16-84% (2000 resamples, seed 1) for means.
6. Question B dz tolerance 0.01 cm. 97.7% of same-charge cross-event pairs within the pT, eta, phi tolerance pass it,
   99.9% pass 0.05 cm. The control with phi shifted gives none under 0.01 cm.
7. Question B also compares across samples (MinBias with signal, signal with signal). This came for free from the same
   search, and it is what shows the 30%.
8. The count of shared interactions per event pair clusters the dz of shared tracks with a 0.1 cm gap. It is crude and
   merges nearby vertices.

## Files
- code/dup_near_muons.py, code/run_dup_near_muons.sh (question A), code/pileup_reuse.py, code/run_pileup_reuse.sh
  (question B), code/analyze.py, code/run_analyze.sh (tables, plots).
- out/dup_near_muons/per_muon.csv (one row per prompt muon), accepted_other_tracks.csv (one row per accepted other track,
  trk_tp < 0, with dR to the nearest muon track).
- out/pileup_reuse/pairs.csv (one row per track pair in tolerance), event_pairs.csv (one row per event pair sharing >= 1),
  track_dup.csv (one row per track pT > 2 with its number of twin events), events.csv, event_pairs_ge_N.csv,
  track_dup_fraction.csv, pileup_reuse_summary.txt. This folder is 75 MB (track_dup.csv and pairs.csv); whether to push it
  is his call.
- out/a_*.csv, out/b_*.csv, out/summary.txt (all tables), plots out/a_frac_muons_with_other_vs_pt.png,
  out/a_dr_other_to_muon.png, out/b_pileup_reuse.png, logs out/run_*.log.

## Not done
- No independent recomputation.
- No separation of split copies of the muon track from pileup tracks near the muon (no truth for trk_tp < 0).
- No look at the HLT or L1 objects themselves for reuse, only general tracks.
- The mixing mechanism is inferred from event numbers, not read from the configuration.
