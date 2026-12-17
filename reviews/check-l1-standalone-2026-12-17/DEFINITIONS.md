# Definitions for the recompute. Angles in rad, lengths in cm, momenta in GeV
Inputs in /ceph/users/yagil/muhlt/check-l1-standalone-2026-12-17. files.txt gives sample and ntuple (tree probe/t). Only odd events, evt % 2 == 1. Join by lumi and evt. Pileup 200. Regions by |eta|. Barrel < 0.83, overlap 0.83 to 1.24, endcap above.
Lists per sample, lists_<sample>.npz, all pT > 3.
 M1 = muons of method A. Columns lumi evt eta phi pt.
 M3 = muons of method B with a tracker track. Columns lumi evt eta phi pt. They are tracks of trk_*, find them by event and pt.
 S = standalone candidates of method B, on muon segments that no M3 muon uses. Columns lumi evt eta phi0 phiseg k ek g1 g2 g3. phi0 = direction at the beam line. phiseg = phi of its first segment. k = q/pT, pT = 1/|k|, ek = error of k.
 M2 = the M3 muons in events that have an l1tkfix_* muon with pt >= 3.5.

## L1 match of S
A candidate of S is used only if the event has an L1 standalone muon (l1sa_*) near its first segment. Take the l1sa_* with |l1sa_eta - eta| < 0.6 that has the smallest |dphi|, dphi = l1sa_phi - phiseg. It must have |dphi| < 0.1 and |deta| < 0.3.

## Track search for S
Tracks trk_* of the event with trk_pt > 3 that are not M3 muons. For each candidate and track
 bend(kt) = sign(kt) (g1 u + g2 u^2 + g3 u^3), u = |kt|, kt = trk_q / trk_pt.
 dphi = trk_phi - (phiseg - bend(kt)), deta = trk_eta - eta, dk = (kt - k) / ek.
All three must be inside the windows below in absolute value (strict), also |deta| < 0.3 and |dphi| < 0.3. Region and pT are those of the candidate. With more than one track take the smallest sum of (value / window)^2.
| region | pT | dphi | deta | dk |
|---|---|---|---|---|
| barrel | 3-5 | 0.269376 | 0.279959 | 8.51028 |
| barrel | 5-10 | 0.114823 | 0.164218 | 6.00932 |
| barrel | above 10 | 0.037880 | 0.157532 | 4.30994 |
| overlap | 3-5 | 0.256948 | 0.340330 | 7.43827 |
| overlap | 5-10 | 0.107382 | 0.141449 | 5.16460 |
| overlap | above 10 | 0.032657 | 0.041212 | 4.73395 |
| endcap | 3-5 | 0.167022 | 0.276298 | 8.87233 |
| endcap | 5-10 | 0.077822 | 0.135253 | 10.09739 |
| endcap | above 10 | 0.034726 | 0.156388 | 11.45103 |

Method B, full list M4 = M3, plus for each used candidate of S its track (eta, phi, pt of the track) if one is found, else the candidate itself (eta, phi0, 1/|k|).

## Counting
True muon. tp_* with tp_pt > 3, |tp_eta| < 2.4, hypot(tp_vx, tp_vy) < 1. Samples BsToMuMu and ZMM. Found if an object lies within dR < 0.05, or < 0.2 for a candidate of S without a track.
MinBias. An object is real if a true muon lies within the same distance, true muons here tp_* with tp_pt > 2, and pumu_* with pumu_pt > 2 and pumu_bx == 0. Any other is fake.
C1. True muons and number found for M1, M2, M3, M4, by region and all, in tp_pt bins above 3, 3-4, 4-5, 5-10, above 10.
C2. MinBias events, fakes and real for M1 to M4, by region and all, in the same bins of the pT of the object.
C3. Differences M4 - M3, M2 - M1, M4 - M1 with paired errors.
C4. Of the true muons found by M4 and not by M3 (call them new). How many, how many have a trk_* with pt > 2 within 0.05, how many have an l1tkfix_* with pt > 2 within 0.025, for how many the search above gives a track within 0.05 of the muon.
C5. pT over true pT of the new BsToMuMu muons, median and half of the 16 to 84 percentile width, once with 1/|k| of the candidate and once with the pT of its track.
