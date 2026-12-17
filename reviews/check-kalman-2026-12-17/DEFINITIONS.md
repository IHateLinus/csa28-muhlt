# Definitions for the recompute of two pT estimates on the same candidates. Angles in rad, lengths in cm, momenta in GeV.
Files. files.txt, sample and ntuple (tree probe/t). GUN1 = muons starting up to 50 cm from the beam line. GUN2 = prompt muons. Two muons back to back, no pileup. MinBias has pileup 200, 5500 events.
Events. odd = evt % 2 == 1, even = evt % 2 == 0. Nothing was set on odd events, so odd is the test for the guns. Give even as an extra. MinBias, all events.
Regions by |eta|. Barrel < 0.83, overlap 0.83 to 1.24, endcap above.

## Methods
candidates_gun1.npz, candidates_gun2.npz, array C. Columns lumi evt cand eta phi kA kB. kA and kB are q/pT of the same candidate from method A and method B. A value that is not a number means the method gave none, and the candidate then does not exist for that method.
candidates_minbias.npz, array C. The same columns, then form and pass. form 0 = made from all segments, form 1 = made from the segments that are left after the tracks took theirs. The two forms are two separate lists for the same events. Never add them. pass 1 or 2 = the step that found the candidate.
Method D = stored_tracks_gun1.npz, stored_tracks_gun2.npz, array T, columns lumi evt kind pt eta phi q dxy nhits, only kind 2. It has its own muons and its own positions. Not available here for MinBias.
Join everything to the ntuple by lumi and evt.

## Guns
True muons. tp_pt > 2, |tp_eta| < 2.4, hypot(tp_vx, tp_vy) < 50 in GUN1 and < 1 in GUN2. dxy = |-tp_vx sin(tp_phi) + tp_vy cos(tp_phi)|.
An object belongs to a muon if it lies within dR < 0.5. The pT given to the muon is the highest pT among its objects. Its q/pT is that of the nearest object.
Bins. dxy 0-5, 5-20, 20-50 in GUN1, no dxy bins in GUN2. tp_pt 5-10, 10-20, 20-30, 30-100. By region and all together.
G1. Muons, and for A, B, D the number found (any pT), with pT above 10, above 20, above 30.
G2. For the same muons, pT above 20, the differences B - A, D - A and D - B with paired errors, and the numbers gained and lost.
G3. Value (q/pT of the object) * tp_q * tp_pt for found muons. Median, half of the 16 to 84 percentile width, share above 0, for A, B, D.

## MinBias
M1. Events with at least one candidate above 3, 5, 10, 20, 30 GeV. For form 0 and form 1, for pass 1, pass 2 and either, for A and B. The same when the candidate that passes also has an l1sa_* within dR < 0.3. The same when it is not real. Real = a true muon within dR < 0.5, true muons here tp_* with tp_pt > 2, and pumu_* with pumu_pt > 2 and pumu_bx == 0.
M2. The differences B - A with paired errors on events.

## Also
Is kB pulled towards kA? Look at the guns and say what the data show, with numbers.
