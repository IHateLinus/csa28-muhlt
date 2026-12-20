# Task for the vertex thread (vxhlt): a primary vertex seeded by the trigger objects
Written by the muhlt session, 20 Dec 2026, on A. Yagil's word (14:22 PT, "write task for the vtx thread").

## Goal
Each HLT path takes its primary vertex from the objects that triggered it. No reconstruction of all ~200 pileup vertices and no
expensive vertex fitting. His words, 20 Dec 2026:
- 14:00 PT, "we do not need 200 vertices and we do not need expensive fitting. based on the L1 trigger (seed) we can fund the pV"
- 14:22 PT, "Jets etc. use the z0 of the jet(s). same for HT (using the z0 of the objects contributing to it) MET, sum pT^2."

## The vertex per kind of path
- Muon paths: the z of the HLT muon track (muhlt test below).
- Electron paths: the z of the electron track, as for muons (to be measured).
- Jet paths: the z0 of the jet or jets that fire the path, from their charged constituents.
- HT paths: the z0 of the objects that contribute to HT.
- MET paths: sum pT^2. [Reading to confirm with A. Yagil: the vertex with the largest sum pT^2, as the menu does now, or the sum pT^2
  of the objects in the MET.]
- x and y from the beam spot. z measured from the beam line (in data the beam is not at the origin).

## What muhlt measured (20 Dec 2026, NOT CHECKED)
Stored CMSSW_20_1_0_pre5 HLT_75e33 PU200 samples, no rerun. Events with an HLT muon (hltPhase2L3Muons) above 20 GeV, |eta| < 2.4,
matched to a generated muon. z of each estimate minus the generated signal z (genParticles xyz0).

| z estimate | ZMM (869 events), half width 16-84% | ZMM within 0.1 mm | ZMM off by > 5 mm | WToMuNu (360) within 0.1 mm | WToMuNu off by > 5 mm |
|---|---|---|---|---|---|
| HLT muon track z | 26 um | 97.4% | 0.0% | 97.5% | 0.0% |
| muon and tracks within 1 mm, weighted mean | 67 um | 78.6% | 0.0% | 73.6% | 0.0% |
| menu vertex with largest sum pT^2 (hltOfflinePrimaryVertices[0]) | 14 um | 95.6% | 3.0% | 88.6% | 8.3% |
| L1 vertex (l1tVertexFinderEmulator) | 2.0 mm | 5.3% | 13.8% | 3.6% | 29.2% |
| L1 tracker muon z0, scale corrected | 2.3 mm | - | 5.2% | - | 4.5% |

- TTbar (433 events, muons from W and from b decays together): muon track z within 0.1 mm 82.9%, within 1 mm 97.9%, never off by
  more than 5 mm. Menu vertex within 0.1 mm 98.2%, off by more than 5 mm 0.5%. In busy hard events the sum pT^2 vertex is already
  right. The seeded vertex matters most in events with little else, such as W and Z.
- The muon track alone is within 0.5 mm of the signal collision in every event. The menu vertex picks another collision in 3% (Z)
  and 8% (W) of events.
- Averaging in nearby tracks makes it worse: at PU200 a 1 mm window around the muon holds about 48 tracks, mostly pileup.
- The L1 seed is good to about 2 mm, enough to open a window, not to be the vertex.
- The released L1 tracker muon z0 (TrackerMuon::phZ0) is about 25% too large (slope 1.24 against the generated z, correlation 0.998).
Code and tables: IHateLinus/csa28-muhlt, studies/vertex/2026-12-20-seeded-pv (zpv.py, ana_zpv.py, out/).

## Questions for the vertex thread
1. Jets and HT: how to form the z0 of a jet from its charged constituents (pT-weighted, pT^2-weighted, or the leading track), and
   how to combine several jets or HT objects. How often does it pick the right collision, against the menu vertex, on QCD, TTbar,
   VBF H and HH samples at PU200.
2. MET: confirm the reading above, then the same comparison.
3. Electrons and taus: the same as for muons, with their tracks.
4. What it costs: CPU time of the seeded vertex against hltOfflinePrimaryVertices (deterministic annealing over all tracks, adaptive
   fit, 4D version), on CPU. Timing only on A. Yagil's word.
5. Which paths use the vertex today and for what (isolation, impact parameter, PUPPI, dz filters), so that each gets the seeded one.
6. Time (MTD) as a second coordinate, later.

## How to judge it
A. Yagil 20 Dec 14:35 PT, "and we will compare to truth and current menu": every seeded vertex is compared with the generated signal
vertex (truth) and with the current menu vertex (hltOfflinePrimaryVertices[0]), on the same events.
The fraction of events where the seeded vertex is the signal collision (for example within 1 mm, and off by more than 5 mm as
"another collision"), against the menu vertex on the same events. The z resolution when it is right. The effect on each path's
decisions, release against seeded, in one job.
