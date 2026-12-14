# CSC station 1 |dx| tail of inside-out matched segments (14 Dec 2026)

Status: candidate. Not checked by an independent recomputation.

## Question
In SingleMuPt10, segments matched to true-muon HLT general tracks in CSC station 1 show a tail of large |dx| (10 to 35 cm), even at high track momentum.
What is the tail?

## Data and selection
- Ntuples are in /ceph/users/yagil/muhlt/probe-v11b-pilot/<sample>_numEvent500.root, tree probe/t, written 14 Dec 2026 08:31 to 09:00 PT. All four jobs ended with "RUN END rc=0".
- Matching uses a copy of the release tracker-muon builder (MuonIdProducer) on hltGeneralTracks, with |dx| < 50 cm (ioMaxAbsDx 50) and no pull cut.
- Inherited from the release: y is not cut (maxAbsDy 9999), and a chamber is preselected when the track is within 5 cm outside its edge.
- Events in the trees: SingleMuPt10 500, SingleMuPt100 500, ZMM 435. The ZMM job read 435 events, so its 5 input files hold only 435 [I].
- Tracks: trk_tp >= 0, the tp is prompt (sqrt(vx^2+vy^2) < 1 cm), trk_pt > 2. No eta cut. Station 1 limits eta through the chambers.
- Chamber rows: io_ch_det == 2 and io_ch_st == 1.
- Best segment: the segment of the row with the smallest |dx|.
- Ownership classes: own means io_seg_tp == trk_tp. Other means io_seg_tp >= 0 but a different muon. None means io_seg_tp == -1. Noseg means the row has no segment within |dx| < 50.
- Rings: ring 1 is ME1/1b, ring 4 is ME1/1a, ring 2 is ME1/2, ring 3 is ME1/3.
- Momentum: track p = trk_pt * cosh(trk_eta).

## Method
- code/csc1_tail.py <sample>. It writes out/<sample>/chambers.csv (one line per selected chamber row, the table behind every number), segments.csv (all segments of those rows), summary.txt (counts, quantiles, tail breakdown, event dumps of the first 40 tail rows) and plots.
- code/tail_checks.py <sample>. It reads only the CSVs and writes out/<sample>/checks.txt and absdy_me11_core_tail.png. It checks the ring 1/ring 4 pairing, which ME1/1 half the track crosses, dy, the track position against the chamber edges, the ME1/3 own tail, and an exclusive classification of every tail row.
- Environment: CMSSW_20_1_0_pre5 python, 1 thread, nice 19.

## Choices (not fixed by data, each could change a number)
- Tail definition: |dx| > 10 cm, from the request.
- Best segment means smallest |dx|. The builder's arbitration mask is not used.
- Track p bins: 0, 20, 30, 40, 60, 100, 200, 400, inf GeV.
- Pairing of ring 1 and ring 4 rows of one track: track local (x,y) closer than 1 cm. The measured distances are all below 1 cm or at 10 cm and more. Nothing lies between 1 and 10 cm, so the result does not depend on this value [M, checks.txt item 1].
- ME1/1a/b half crossed by the track: track |eta| at the vertex against a boundary of 2.14. I read the boundary off the own segments. In ring 1 the largest |eta| is 2.127, 2.123 and 2.122. In ring 4 the smallest is 2.087, 2.092 and 2.067 (SingleMuPt10, SingleMuPt100, ZMM). Rows with |eta| between about 2.07 and 2.13 can be put in the wrong half. Class E below holds some of these.
- "Outside chamber" means io_ch_edgex > 0 or io_ch_edgey > 0.

## Counts (best segment per chamber row, |dx| in cm) [M]
SingleMuPt10, 500 events, 1247 rows, 556 tracks:

| ring | own N | own q50/q90/q99/max | own n>10 | none N | none q50/q90/max | none n>10 | noseg N |
|---|---|---|---|---|---|---|---|
| ME1/1b (r1) | 199 | 0.83/1.83/3.12/3.33 | 0 | 79 | 8.56/28.71/37.01 | 36 | 212 |
| ME1/1a (r4) | 123 | 0.32/0.98/1.75/2.10 | 0 | 145 | 10.55/22.69/36.12 | 77 | 224 |
| ME1/2 | 167 | 1.54/4.18/7.98/9.41 | 0 | 6 | 2.60/23.78/44.57 | 1 | 40 |
| ME1/3 | 42 | 5.34/14.12/20.84/21.33 | 8 | 1 | 0.15 | 0 | 9 |

The other class has 0 rows in every ring and every sample.

SingleMuPt100 (500 events, 1015 rows) and ZMM (435 events, 780 rows), all rings:

| sample | own N | own q99/max | own n>10 | none N | none q50/q90/max | none n>10 |
|---|---|---|---|---|---|---|
| SingleMuPt10 | 531 | 12.89/21.33 | 8 | 231 | 9.66/25.58/44.57 | 114 |
| SingleMuPt100 | 435 | 1.06/1.71 | 0 | 173 | 9.19/20.77/33.45 | 83 |
| ZMM | 366 | 4.48/6.62 | 0 | 125 | 8.20/23.13/48.19 | 56 |

The tables per ring, per ring and p bin, and per sample are in out/<sample>/summary.txt.

## Exclusive classes of all tail rows (|dx| > 10) [M]
| class | SingleMuPt10 | SingleMuPt100 | ZMM |
|---|---|---|---|
| A: the muon's own segment, far from the track | 8 | 0 | 0 |
| B: ME1/1 half the track does not cross (by \|eta\|), track inside the chamber bounds | 48 (48) | 40 (40) | 30 (29) |
| C: as B, track outside the chamber bounds | 34 (29) | 18 (14) | 10 (9) |
| D: other half test passed, track outside the chamber bounds (5 cm preselection) | 26 (23) | 21 (17) | 15 (13) |
| E: right half, track inside | 6 (6) | 4 (4) | 1 (1) |
| total | 122 | 83 | 56 |

In brackets: rows where the same track has its own segment with |dx| < 10 in another station-1 CSC row.

## Findings
1. The tail is almost all segments that belong to no signal muon, in chamber rows the muon did not cross [M]. Outside class A, every tail best segment has nown = 0: 114/114, 83/83 and 56/56. Not one of its hits lies within 0.5 cm of a signal-muon sim hit in the same layer. Pileup or other particles are the natural source [I]. The ntuple cannot tell which, see "Instrument" below.
2. ME1/1a and ME1/1b give two rows per crossing [M]. Every ME1/1 row comes with a row of the other ring for the same track, with the track local (x,y) within 1 cm (980/982, 784/784, 576/576). The chamber edges agree too (|d edgex| and |d edgey| at most 0.21 cm). So the builder tests both halves against the same chamber bounds, and the track counts as inside both [I from the equal edges].
   - The half the muon did not cross has no muon segment. It still picks up any segment in that half within |dx| < 50, because y is not cut.
   - These segments have large |dy|. For tail ME1/1 none rows the median |dy| is 54, 59 and 56 cm, against 1.6, 0.4 and 0.65 cm for the core (out/<sample>/checks.txt item 3, absdy_me11_core_tail.png).
   - Classes B and C hold 82 of 122 (SingleMuPt10), 58 of 83 and 40 of 56 tail rows.
3. Class D: the track lies up to 5 cm beyond the edge of a neighbouring chamber, through the builder's 5 cm preselection. The muon's own segment then sits in the chamber it did cross (23 of 26 in SingleMuPt10) [M].
4. The muon's own segment is in most cases not missing. It is matched at small |dx| in the other ME1/1 half or in the neighbouring chamber. That holds for 106 of the 114 none tail rows in SingleMuPt10, 75/83 in SingleMuPt100 and 52/56 in ZMM [M].
   - Some rest cases have |eta| of 2.41 to 2.49 with edgey > 0, near the inner edge of ME1/1a (SingleMuPt10 events 7914, 8209, 8231, 8286). There the muon may cross no ME1 chamber at all [I, not checked].
5. Class E (6, 4, 1 rows): either the track |eta| lies within 0.01 of the 2.14 boundary, or the track lies within 0.7 cm of the x edge. All of them have their own segment in another row [M]. These are very likely B or D cases that my boundary choices misplace [I].
6. The only true own-segment tail is ME1/3 in SingleMuPt10 (8 of 42 own rows, p 14.0 to 15.8 GeV, |eta| 0.90 to 1.03) [M].
   - The segment is the muon's. 5/5 or 6/6 hits are owned, so every hit lies within 0.5 cm of the muon's sim hit in its layer.
   - So the muon itself is 10.7 to 21.3 cm from the propagated track [I, to 0.5 cm per layer].
   - The track's own propagated error at ME1/3 is io_ch_xerr = 8.1 to 10.9 cm. |dx| / xerr is 1.1 to 2.6.
   - The sign of q*dx is mixed: 6 positive, 2 negative. No sign bias can be seen in 8 rows.
   - Reading: this is the propagation spread at p of about 15 GeV through the material in front of ME1/3. The builder's own error covers it at the 1 to 2.6 sigma level [I]. The segment and the ME1/1a/b ganging are not involved, because ME1/3 has no ganging.
   - At SingleMuPt100 the own-segment |dx| max in ME1/3 is 1.71 cm (58 rows). In ZMM it is 6.62 cm (48 rows, none above 10).
7. Momentum dependence [M].
   - The none tail does not depend on momentum. n>10 is 114/1247 rows (SingleMuPt10), 83/1015 (SingleMuPt100) and 56/780 (ZMM). In SingleMuPt100 it appears at p of 200 to 1000 GeV.
   - The own-segment tail depends on momentum. It exists only at p below 20 GeV in ME1/3.
   - In the SingleMuPt10 table by p bin, p follows eta (p = 10 cosh eta), so a p bin is in fact an |eta| bin. For example, ME1/1a rows at p 20 to 40 GeV are all none (104/104). These are tracks at |eta| < 2.1, which cross ME1/1b, seen in the ME1/1a row.
8. Side finding, beyond the question: the duplicate half also gives fake matches inside the release cut [M]. Wrong-half rows with a none segment at |dx| < 3 cm: 32 (SingleMuPt10), 29 (SingleMuPt100), 14 (ZMM). For comparison, right-half rows with a none segment at |dx| < 3 cm: 23, 14 and 9.
   - Arbitration (io_seg_mask) is not applied here. It may remove some of these.

## Answers to the request's questions
- What is the tail? (a) Segments of particles other than the signal muons, in ME1/1 rows of the half the muon did not cross, or in neighbouring chambers. They are picked up because only x is cut and the window is 50 cm. (b) In SingleMuPt10 only, 8 own ME1/3 segments at p of about 15 GeV, from the propagation spread.
- Is it the propagation, the segment, or the ME1/1a/b ganging? For own segments, propagation (ME1/3 only). For the bulk of the tail, the ME1/1a/b split, meaning two rows per crossing and no y cut. In this release ME1/1a strips are not ganged. useGangedStripsInME1a = False for run2_common in Geometry/CSCGeometryBuilder/python/cscGeometry_cfi.py [I from the release config, not read from this job's dumped config].
- Is the muon's own segment absent from io_seg rows? Mostly no. It is matched in another row of the same track, as in finding 4.

## Plots (out/<sample>/)
- absdx_by_ring_owner.png: |dx| of the best segment by ring, own/other/none, with under and overflow bins and counts.
- absdx_vs_p.png: |dx| against track p by ring.
- absdy_me11_core_tail.png: |dy| of the best segment in ME1/1 rows, core against tail.

## Instrument (quantities the ntuple does not have; ntuple code not changed)
- The muon's sim hits per chamber row: number of muon sim hits in that chamber id and their mean local x. With these, "the muon did not cross this half" becomes a measurement. Today it is inferred from |eta| and the edges.
- The CSC chamber number (or raw detId) per io_ch row, so that the ring 1/ring 4 pairing is exact.
- The truth owner of segments not owned by a signal muon (pileup TrackingParticle, or none at all), to say whether the none segments are pileup muons, other pileup particles or noise.
- Segment local x and y (now only dx and dy relative to the track).

## Not checked
- No independent recomputation yet.
- BsToMuMu not analysed (not asked).
- The arbitration mask is not used.
- The |eta| at the vertex is used as a stand-in for the position at ME1/1.
- The 5 cm preselection and the release |dx| < 3 cm were not rerun.
