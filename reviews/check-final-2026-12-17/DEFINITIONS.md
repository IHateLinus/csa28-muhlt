# Definitions for the recompute. Angles in rad, lengths in cm, momenta in GeV
Inputs in /ceph/users/yagil/muhlt/check-final-2026-12-17. files.txt gives sample and ntuple (tree probe/t). Join everything by lumi and evt. Only odd events, evt % 2 == 1, except where a list says both halves. dR = hypot(deta, dphi) with dphi wrapped to (-pi, pi]. Regions by |eta|. Barrel < 0.83, overlap 0.83 to 1.24, endcap above.

## Lists
prompt_<sample>.npz, samples BsToMuMu, ZMM, MinBias, pileup 200.
 l1muons. Columns lumi evt eta phi pt chi2ndof kind. kind 0 = L1 tracker muon with an HLT track. kind 1 = L1 standalone muon with an HLT track (eta phi pt of the track). kind 2 = L1 standalone muon without a track (its own eta phi pt, chi2ndof nan).
 tracks. All HLT tracks with pt > 3. Columns lumi evt eta phi pt q dz chi2ndof stations. stations = number of muon stations with a matched segment. chi2ndof nan = not known. A kind 0 or 1 muon is the track of the same event with the same pt (compare as float32).
 release. Muons of the release HLT. Columns lumi evt eta phi pt q dz.
displaced_<sample>.npz, cand. Displaced candidates. Columns lumi evt eta phi kpt ok, and for MinBias also tpt thits tchi2. kpt = pT of the Kalman fit (0 = fit failed). ok = 1 if the candidate passes the station rule. tpt = pT of its tracker track, 0 = no track. cand_both_halves = the same for odd and even MinBias events.
gun.npz. Displaced muon gun, no pileup, odd events.
 displaced. Columns lumi evt eta phi kpt ok tpt thits tchi2, as above.
 prompt. Objects of the prompt design in the gun. Columns lumi evt eta phi pt kind. kind 0 and 1 as above, 2 = L1 standalone muon without a track, 3 = HLT track with stations >= 2 and no L1.
Truth and L1 come from the ntuples. tp_* (pt eta phi vx vy q), pumu_* (pt eta phi bx), l1tkfix_pt, l1sa_eta, l1sa_phi, l3_* (release muons in the gun, pt eta phi).

## Prompt design
1. L1 muons = l1muons with not (chi2ndof >= 2.04) or pt > 200. Then cleaning, in each event. A kind 2 muon within dR 0.2 of a kind 0 muon is dropped. A kind 1 muon with eta, phi and pt equal to an earlier kind 1 muon of the event is dropped.
2. Muons without L1 = tracks with stations >= 2, pt > 3, the same chi2ndof rule, and not a kind 0 or 1 L1 muon.
3. All muons = L1 muons plus muons without L1, where a kind 2 muon within dR 0.2 of a muon without L1 is also dropped.
Release L1 condition = the event has an l1tkfix_pt >= 3.5.

## Counting, prompt
True muon. tp_* with tp_pt > 3, |tp_eta| < 2.4, hypot(tp_vx, tp_vy) < 1, samples BsToMuMu and ZMM. Found if an object lies within dR 0.05, or 0.2 for a kind 2 muon.
MinBias. An object is real if within the same distance of tp_* with pt > 2 or pumu_* with pt > 2 and bx == 0. Any other is a fake.
P1. For release, L1 muons, all muons, L1 muons in events with the release L1 condition, all muons in such events. True muons and number found, BsToMuMu in tp_pt bins 3-4, 4-5, 5-10, above 10 and all, ZMM all. MinBias events, number of fakes, and their number in the same bins of object pT.

## Displaced gun
True muon. tp_* with tp_pt > 3, |tp_eta| < 2.4, hypot(tp_vx, tp_vy) < 50. dxy = |-vx sin(phi) + vy cos(phi)| of the tp. Bins 0-5, 5-20, 20-50 and all.
Displaced muon = a cand with ok == 1 and kpt > 3 and an l1sa_* within dR 0.6 of its eta phi. In the gun an object belongs to a true muon within dR 1.0.
G1. Per dxy bin. True muons, found by the release (an l3_* with pt > 3 within dR 1.0), found by a displaced muon.
G2. For true pT > 10 found by a displaced muon. Spread = half the 16 to 84 percentile width of pT / true pT, divided by its median. Once with kpt, once with tpt when tpt > 0 else kpt. Also the share with tpt > 0.
G3. MinBias, cand_both_halves. Events with a displaced muon above 3, 5, 10, 20 GeV (kpt), out of all events of the MinBias ntuples (both halves).

## Two rules to join prompt and displaced
Muons with a track = L1 muons of kind 0 and 1 and muons without L1 (the all muons list, gun prompt kinds 0, 1, 3). Standalones = kind 2 muons that survive cleaning (gun kind 2).
Rule A. Objects = muons with a track, standalones, and displaced muons not within dR 0.3 of either.
Rule B. Objects = muons with a track, and displaced muons not within dR 0.3 of a muon with a track. Standalones are not used.
Found and fake as above, with distance 0.3 for a displaced muon, and 1.0 for everything in the gun.
J1. For A and B, true muons found in the gun (per dxy bin), BsToMuMu, ZMM. Fakes in MinBias odd events.
J2. The true muons found by one rule and not the other, per sample, with their true pT.
