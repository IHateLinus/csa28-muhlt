# Definitions for the recompute. Angles in rad, lengths in cm, momenta in GeV.
files.txt gives sample and ntuple (tree probe/t). GUN1 = muons starting up to 50 cm from the beam line. GUN2 = prompt muons. Two muons back to back, no pileup. MinBias has pileup 200, 5500 events. Join by lumi and evt. Odd = evt % 2 == 1. The guns are counted on odd events, even as an extra. MinBias, all events.
Regions by |eta|. Barrel < 0.83, overlap 0.83 to 1.24, endcap above.

## Objects of the guns, objects_gun1.npz and objects_gun2.npz
Method A. A1 = muons with a tracker track, columns lumi evt eta phi pt. A2 = standalone candidates, columns lumi evt eta phi k pass stations. k = q/pT, pT = 1/|k|, not a number means the candidate does not exist. pass 1 or 2 = the step that found it. stations = muon stations in it.
Three versions of A2. P = all. Q = candidates of pass 2 need 3 stations, those of pass 1 are kept. R = all need 3 stations.
Method D. D1a and D1b = two lists of muons with a tracker track. D2 = standalone. Columns lumi evt eta phi pt.

## Guns
True muons. tp_pt > 3, |tp_eta| < 2.4, hypot(tp_vx, tp_vy) < 50 in GUN1 and < 1 in GUN2. dxy = |-tp_vx sin(tp_phi) + tp_vy cos(tp_phi)|.
An object belongs to a muon within dR < 1.0 in GUN1 and < 0.5 in GUN2. The pT given is the highest in the cone.
Combined pT. "A all" = A1 if one is in the cone, else A2 version Q. "D all" = D1a or D1b if one is in the cone (highest pT of both), else D2.
H1. Muons, and the number found (any pT) and with pT above 20, for A1, A2 in P, Q, R, A all, D1a, D1b, D2, D all. Bins dxy 0-50, 0-1, 1-5, 5-20, 20-50 (GUN1 only). tp_pt above 3 for found, and 10-20, 20-30, 30-100 for pT above 20. By region and all together. For GUN2 also found in tp_pt 3-4, 4-5, 5-10, 10-100.
H2. Differences with paired errors, Q - P, R - P, A all - D all, A2 in Q - D2.
H3. pT given / tp_pt for tp_pt > 10, median and half of the 16 to 84 percentile width, for A all and D all. In GUN1 also separately for muons with and without an object of D1a or D1b.

## MinBias, candidates_minbias.npz, array C
Columns lumi evt eta phi k pass stations form. form 0 and 1 are two separate lists for the same events, never add them.
M1. Events with at least one candidate above 3, 5, 10, 20, 30 GeV, for form 0 and 1, versions P, Q, R. The same when the candidate also has an l1sa_* within dR < 0.3. The same when it is not real. Real = a true muon within dR < 0.5, true muons here tp_* with tp_pt > 2, and pumu_* with pumu_pt > 2 and pumu_bx == 0.
M2. Differences Q - P and R - P with paired errors on events.
