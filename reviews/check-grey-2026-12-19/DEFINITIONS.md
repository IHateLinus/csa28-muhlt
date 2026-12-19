# Definitions for the blind recompute of 19 Dec 2026. Angles in rad, lengths in cm, momenta in GeV

Two input folders, read only. Write your code, logs and outputs only in /ceph/users/yagil/muhlt/blind-2026-12-19-grey.
- P = /ceph/users/yagil/muhlt/check-final-2026-12-17 (prompt, displaced and gun lists, files.txt with sample and ntuple, tree probe/t).
- I = /ceph/users/yagil/muhlt/check-id-iso-2026-12-18 (per-muon isolation tables iso_odd.csv, iso_even.csv).

Join by lumi and evt. Only odd events, evt % 2 == 1. dR = hypot(deta, dphi) with dphi wrapped to (-pi, pi]. Regions by |eta|.

## Part 1. Prompt muons, rule B, in pT bins and with the release L1 condition

### Lists in P
prompt_<sample>.npz, samples BsToMuMu, ZMM, MinBias, pileup 200.
- l1muons. Columns lumi evt eta phi pt chi2ndof kind. kind 0 = L1 tracker muon with an HLT track. kind 1 = L1 standalone muon with an HLT track (eta phi pt of the track). kind 2 = L1 standalone muon without a track (its own eta phi pt, chi2ndof nan).
- tracks. All HLT tracks with pt > 3. Columns lumi evt eta phi pt q dz chi2ndof stations. stations = number of muon stations with a matched segment. chi2ndof nan = not known. A kind 0 or 1 muon is the track of the same event with the same pt (compare as float32), and takes its q and dz from it.
- release. Muons of the release HLT. Columns lumi evt eta phi pt q dz.
displaced_<sample>.npz, cand. Displaced candidates. Columns lumi evt eta phi kpt ok (and more). kpt = pT of the Kalman fit (0 = fit failed). ok = 1 if the candidate passes the station rule.
Truth and L1 from the ntuples of files.txt: tp_* (pt eta phi vx vy q), pumu_* (pt eta phi bx), l1tkfix_pt, l1sa_eta, l1sa_phi.

### Objects
1. L1 muons = l1muons with not (chi2ndof >= 2.04) or pt > 200. Cleaning in each event: a kind 1 muon with eta, phi and pt equal to an earlier kind 1 muon of the event is dropped. Kind 2 muons are not used at all.
2. Muons without L1 = tracks with stations >= 2, the same chi2ndof rule, and not a kind 0 or 1 L1 muon.
3. Muons with a track = L1 muons (kind 0 and 1) plus muons without L1.
4. Displaced muons = cand with ok == 1 and kpt > 3 and an l1sa_* within dR 0.6 of the cand, and no muon with a track within dR 0.3 of the cand.
5. Five object sets: R = release. L = L1 muons plus displaced muons. All = muons with a track plus displaced muons. L35 and All35 = L and All, only in events with an l1tkfix_pt >= 3.5 (other events have no objects).

### Counting
True muon: tp_* with tp_pt > 3, |tp_eta| < 2.4, hypot(tp_vx, tp_vy) < 1, samples BsToMuMu and ZMM. Found if an object lies within dR 0.05, or 0.3 for a displaced muon.
MinBias: an object is real if within that same distance of a tp_* with pt > 2 or a pumu_* with pt > 2 and bx == 0. Any other object is a fake.
Q1. For R, L, All, L35, All35: BsToMuMu true muons and number found, in tp_pt bins 3-4, 4-5, 5-10, above 10, and all. ZMM all. MinBias: number of events, number of fakes, and fakes in the same bins of object pT (object pt, kpt for a displaced muon).

### Pairs
Signal pair: an event of BsToMuMu or ZMM with exactly two true muons (definition above), of opposite tp_q.
A pair is found when each true muon is found (dR 0.05) by its own object, both objects have a track (release muons, L1 muons kind 0 or 1, muons without L1; never displaced muons), the two objects have opposite q, |dz1 - dz2| < 0.71, and at least one of the two is an L1 muon (for R, both are release muons and this condition holds).
Q2. For R, L, All, L35, All35: signal pairs and pairs found, BsToMuMu and ZMM.

## Part 2. Isolation of prompt candidates (I, iso_odd.csv and iso_even.csv)
Relative isolation is the column reliso_dz005. Use it as given.
Classes from the columns sample, class, trk_any_pdg, tp_motherId:
- W/Z sample muons: sample WToMuNu or ZMM, class prompt. ttbar W: sample TTbar, class W. ttbar b: TTbar class b. ttbar c: TTbar class c, but rows with (|tp_motherId| mod 1000) // 10 == 44 are left out.
- Rows of class pileup or fake (samples TTbar and MinBias) are relabelled: pileup muon if |trk_any_pdg| == 13, else fake.
- Rows of class none, mu13, other, tau and bdecay are not used.
Q3. For each class (W/Z, ttbar W, ttbar b, ttbar c, ttbar fakes, MinBias fakes, ttbar pileup muons, MinBias pileup muons) in iso_odd.csv: N and number with reliso_dz005 < 0.25, with a binomial error. Also W/Z in iso_even.csv: N and number passing.

## Report
All counts as tables, with the commands you ran and their raw output in log files. Say anything in the inputs or definitions that looks wrong or ambiguous, and how you decided it.
