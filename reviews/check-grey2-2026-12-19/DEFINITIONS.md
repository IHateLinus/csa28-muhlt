# Definitions for the recompute. Angles in rad, lengths in cm, momenta in GeV

Inputs, read only:
- P = /ceph/users/yagil/muhlt/check-final-2026-12-17. files.txt gives sample and ntuple (tree probe/t). Lists displaced_MinBias.npz and gun.npz.
- I = /ceph/users/yagil/muhlt/check-id-iso-2026-12-18. Per-candidate tables iso_odd.csv and id_cands.csv.

dR = hypot(deta, dphi) with dphi wrapped to (-pi, pi]. Regions by |eta| of the true muon. Barrel below 0.83, overlap 0.83 to 1.24, endcap 1.24 and above.

## Part A. Displaced candidates in MinBias, pileup 200, both halves

displaced_MinBias.npz, array cand_both_halves. Columns lumi evt eta phi kpt ok tpt thits tchi2. kpt = pT of the Kalman fit (0 = fit failed). ok = 1 if the candidate passes the station rule. These candidates are built from muon segments not matched to any HLT track.
L1 standalone muons from the ntuples, l1sa_eta and l1sa_phi.
Events = all events of the MinBias ntuples in files.txt, odd and even.

QA1. Number of events with at least one candidate with ok == 1 and kpt > 20.
QA2. The same, where that candidate also has an l1sa_* within dR 0.6 of its eta, phi.
Also give both for kpt > 10.

## Part B. pT spread of displaced muons in the displaced muon gun, no pileup, odd events (evt % 2 == 1)

True muon. tp_* of the gun ntuples with tp_pt > 10, |tp_eta| < 2.4, hypot(tp_vx, tp_vy) < 50.

Ours. gun.npz, array displaced. Columns lumi evt eta phi kpt ok tpt thits tchi2, as in Part A. tpt = pT of the candidate's tracker track, 0 = no track. thits = valid hits of that track, tchi2 = its fit quality, lower is better.
A candidate belongs to a true muon if it is in the same event (lumi, evt), within dR 1.0 of the true muon, has ok == 1 and kpt > 3, and has an l1sa_* of that event within dR 0.6 of the candidate.
For a true muon with at least one such candidate:
- standalone pT = the highest kpt among its candidates.
- has a track = at least one of its candidates has tpt > 0. Its track pT = tpt of the candidate with the most thits, ties broken by the lowest tchi2.
- track if found = the track pT when it has a track, else the standalone pT.

Offline. gun.npz, array offline. Columns lumi evt kind pt eta phi q dxy tracker global stations. kind 0 = offline muons of the first step, kind 1 = offline displaced muons (tracker and global are 1 when the muon is a tracker muon or a global muon), kind 2 = offline displaced standalone muon, kinds 3 and 4 are tracks (not used).
For a true muon, offline standalone = rows of kind 2 of the same event within dR 1.0. Offline with a track = rows of kind 0 or 1 of the same event within dR 1.0 with (tracker == 1 or global == 1) and pt > 3.
Offline pT = the highest pt among the offline rows with a track, if there is one, else the highest pt among the offline standalone rows.
Found by offline = it has an offline standalone row or an offline row with a track.

Muons used = true muons found by ours and by offline.
Spread of a set of ratios r = pT / true pT: half of (84th percentile minus 16th percentile) of r, in percent (numpy.percentile, default method). Not divided by the median.

QB1. For barrel, overlap, endcap and all: N of muons used, the share of them that has a track, and the spread of standalone pT, of track if found, and of offline pT.
QB2. Also, for all regions together: the number of true muons, the number found by ours, and the number found by offline.

## Part C. Isolation and impact parameter together, prompt candidates (I)

iso_odd.csv. One row per HLT muon candidate (track pT > 3, |eta| < 2.4, with segments), odd events. Relative isolation is the column reliso_dz005, use it as given.
Classes from the columns sample, class, trk_any_pdg, tp_motherId:
- W/Z sample muons: sample WToMuNu or ZMM, class prompt. ttbar W: sample TTbar, class W. ttbar b: TTbar, class b. ttbar c: TTbar, class c, but rows with (|tp_motherId| mod 1000) // 10 == 44 are left out.
- Rows of class pileup or fake (samples TTbar and MinBias) are relabelled: pileup muon if |trk_any_pdg| == 13, else fake.
- BsToMuMu, class bdecay, is used as its own class. Rows of class none, mu13, other and tau are not used.

id_cands.csv. One row per candidate, both halves (column parity, 1 = odd). The impact parameter significance is the column sdxy_bs = |dxy| / error', where error' is the track dxy error with the beam width added in quadrature. Use it as given.
Join iso_odd.csv to the odd rows of id_cands.csv by sample, file, evt and pt rounded to 4 decimals. Report how many rows of each class join.

QC1. For each class (W/Z, ttbar W, ttbar b, ttbar c, ttbar fakes, MinBias fakes, ttbar pileup muons, MinBias pileup muons, BsToMuMu b decay): N, the number with reliso_dz005 < 0.25, the number with sdxy_bs < 3, and the number passing both, each with a binomial error.

## Report
Write code, logs and outputs in /ceph/users/yagil/muhlt/blind-2026-12-19-grey2. Give every number with its count. List every reading you had to choose where these definitions are unclear, and anything in the inputs that looks wrong.
