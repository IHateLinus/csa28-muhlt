# PF test of MuhltGlobalFit V6 (release R03 isolation filled), 23 Dec 2026, NOT CHECKED

## Setup
- Study B side M again, on the same 7 inputs and events as studyB-5744401: ZMM 163, TTbar 300, QCD 50-80 300, QCD 80-120 300.
- fillIsolation True, and our vertex added (HM_VTX=add, nothing reads it). Keep-all of the thread-made collections.
- The build: demo-dev, V6, built by the master 06:57 PT.
- Output: /ceph/users/yagil/muhlt/isotest-448f04e-vtxadd.
- The reference is study B side M (isolation off). One change, on the same events.

## Jobs
All 7 ended with /usr/bin/time exit status 0 and no fatal exception (out/isotest/exit_448f04e-vtxadd.txt).

## 1. The isolation sums
- All 1224 muons have isIsolationValid set.
- The module's R03 sumPt equals my offline release-definition sum (code/r03_iso.py) for every muon. The largest difference is 3e-5 GeV, and none is above 1e-3.

## 2. PF muons, isolation off and on (out/isotest/compare_448f04e-vtxadd.txt)

| Generator class | Muons | PF off | PF on | Gained | Lost | Offline estimate of gained |
|---|---|---|---|---|---|---|
| prompt | 315 | 288 | 310 | 22 | 0 | 22 |
| non-prompt | 642 | 553 | 558 | 5 | 0 | 5 |
| no match | 267 | 161 | 182 | 21 | 0 | 21 |

- The gains equal the offline estimate exactly, and no PF muon is lost.
- Prompt PF muons go from 288 of 315 (0.914) to 310 of 315 (0.984).

## 3. Jets, MET and taus, off against on (out/isotest/offon_448f04e-vtxadd.md)
- This is ana_studyB.py, with side R = off and side M = on.
- No jet, MET or tau bin moves beyond its 16-84 % band: 0 bins are called better and 0 worse.
- Per event, values do change. The blind check finds MET changes in 48 of 1063 events, 46 with a change in the PF muon set (corrected 23 Dec 08:0x, see NOTE_pfcriteria.md section 3).

## 4. The dz cut with our vertex, a test only (his "only the cut on dz is a test", 07:00 PT)
- PF muons with the isolation on, cut on |muon track vz - hltSeededPrimaryVertex z|.
- Our vertex exists in every event (1063 of 1063).
- Intervals are 68 % Clopper-Pearson.

| Cut X | Prompt kept | Non-prompt kept | No match kept |
|---|---|---|---|
| 0.05 cm | 300/310 = 0.968 [0.954, 0.978] | 353/558 = 0.63 | 19/182 = 0.10 |
| 0.10 cm | 302/310 = 0.974 [0.962, 0.983] | 400/558 = 0.72 | 22/182 = 0.12 [0.10, 0.15] |
| 0.20 cm | 303/310 = 0.977 [0.966, 0.986] | 445/558 = 0.80 | 24/182 = 0.13 |
| 0.50 cm | 304/310 = 0.981 [0.969, 0.988] | 465/558 = 0.83 | 35/182 = 0.19 |

- At 0.1 cm, our vertex removes 88 % of the unmatched PF muons and loses 8 of 310 prompt muons (2.6 %).
- The generator vertex, the best case of NOTE_unmatched.md, lost 2 of 310.
- The 6 extra losses are events where our vertex is not the generator vertex. Not looked at yet.

## 5. Output size per event, with and without the thread-made collections (out/isotest/size_448f04e-vtxadd.txt)

| Sample | Without (study B) | With (keep-all) |
|---|---|---|
| ZMM | 1.9 MB | 4.3 MB |
| TTbar | 2.0 MB | 4.4 MB |
| QCD | 1.9 MB | 4.3 MB |

- One collection is about 90 % of the growth: hgcal's tower collection hltHgcalRecHitTowers, 2.1 MB per event compressed (ZMM, out/isotest/eventsize_zmm_040171cf_448f04e-vtxadd.txt).
- Every other thread-made collection is below 0.08 MB per event.
