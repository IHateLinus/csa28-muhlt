io-seed v1, 14 Dec 2026. Inside-out Path B, L1 seeds against the muon's own HLT general track. NOT CHECKED.

## Question
For the inside-out HLT muon path seeded by L1, per prompt truth muon:
whether an L1 seed of each kind is truth-matched to it,
and where the muon's own general track lies relative to that seed.
The distributions are for A. Yagil to choose the seed region. No window is chosen here.

## Inputs
Ntuples /ceph/users/yagil/muhlt/probe-v11b-pilot/{singlemupt10,singlemupt100,zmm,bstomumu}_numEvent500.root, tree probe/t.
CMSSW_20_1_0_pre5, PU200, D128. The number of events actually in each file is in out/<sample>/summary.txt (ZMM holds 435).
Only l1tk_, l1sb_, tp_ and trk_ branches are read. No l2_, l3_, rsa_ or gt_ branch is used (inside-out kept apart from outside-in).

## Definitions
Denominator. Truth muons tp_pt > 2 GeV, |tp_eta| < 2.4, sqrt(tp_vx^2 + tp_vy^2) < 1 cm (A. Yagil 14 Dec 07:36 PT and 13 Dec 16:57 PT).
Regions by truth |eta|. Barrel < 0.83, overlap 0.83 to 1.24, endcap 1.24 to 2.4.
Own track. tp_trk, the general track with the best hit-association quality to the truth muon (ntuple).
Track pT bins. Own track trk_pt 2-5, 5-10, 10-20, 20-50, > 50 GeV. A bin < 2 GeV is kept as its own series so that no muon is dropped.

Seed (a), L1 tracker muons l1tk_*. Truth-matched when l1tk_tp equals the truth muon's index (L1 track truth link of the ntuple).
Seed (b), L1 standalone muons of the GMT bypass list l1sb_*, prompt list only (l1sb_kind == 0).
Truth rule for (b), reused from code/analysis/sa_match.py (step 4, A. Yagil 13 Dec 09:38 PT), quoted from its docstring.
"Truth rule: an SA muon is truth-matched to a truth muon if dR(SA, truth muon at the SA reference station) < SA_TRUTH_DR, with deta = eta(SA) - eta(truth at the vertex). Reference station: bmtf DT st1, or DT st2 when the truth muon has no DT st1 hits ..., emtf CSC st2, omtf the smallest dR over DT st1, DT st2, CSC st1, CSC st2 ... Nearest such SA per truth muon." SA_TRUTH_DR = 0.1. SA with pt <= 0 are skipped, as in that code.
The function sa_truth_dr() in code/io_seed.py is a copy of that code.

Distances.
(a) at the origin. deta = l1tk_eta - trk_eta, dphi = l1tk_phi - trk_phi, dR = hypot. Both are directions at the vertex.
(b) at the outer tracker surface (OTS, cylinder r = 110 cm closed by |z| = 270 cm, probe_cfg.py).
The ntuple holds the track at the OTS (trk_ots_eta, trk_ots_phi, filled for trk_pt > 2 GeV). So no truth stand-in (tp_ots_*) is needed.
The ntuple holds no SA position at the OTS. The SA eta is vertex-like and the SA phi is defined at the muon station (ntuple header, barrel MB1; OMTF, EMTF not checked).
So (b) compares the SA as stored with the track at the OTS: deta = l1sb_eta - trk_ots_eta, dphi = l1sb_phi - trk_ots_phi.
The difference in phi then contains the bending between the OTS and the muon station.
(b, diagnostic) the same SA against the track at the SA's own muon surface, as in sa_match.py step 5. Surface bmtf MB1, omtf and emtf ME2. deta = l1sb_eta - trk_eta (vertex), dphi = l1sb_phi - trk_<surface>_phi. The ntuple propagates a track there only when its pT > 2 and it lies within |deta| < 0.5 of a prompt SA or a truth muon.

Window scan. Circular window dR < w, in the same coordinates as the distance, w from 0.002 to 1.0.
Fraction. Muons with a matched seed and a value of the distance whose own track is inside, k/N, 68% Clopper-Pearson interval.
Mean number. General tracks with trk_pt > 2 GeV inside the window, own track included, per matched seed. Also for all seeds of that kind (region then by seed |eta|).
Fakes. Seeds matched to no truth muon stored in the ntuple (signal-interaction muons with pT >= 0.5 GeV), per event. Seeds matched to a stored truth muon outside the denominator are counted apart. For (a) the fakes are split by the pdgId of the L1 track's truth particle (muon, other, none).

## Choices made here (not his, to be confirmed)
1. More than one l1tk with the same truth muon: the one nearest in dR to the truth muon at the vertex is used. The count is stored (counts.csv column multi).
2. l1sb prompt list only (kind 0). Kind 1 (displaced list) is left out.
3. (b) at the OTS uses the SA as stored (eta vertex-like, phi at the muon station). The diagnostic at the muon surface is added because of that.
4. OTS deta uses the track position eta at the OTS. The muon-surface diagnostic uses the track eta at the vertex, as sa_match.py does.
5. Plot ranges. (a) |deta|, |dphi| < 0.2, dR < 0.3. (b) OTS 1.0 and 1.5. (b) muon surface 0.5 and 0.7. Entries outside are in the under- and overflow bins, with counts in the legend.
6. Window shape circular dR only. A rectangular |deta| x |dphi| scan was not made, because its aspect ratio is a choice for him.
7. Track pT is the own track's pT (his request), so muons are binned by reconstructed pT.

## Files
code/io_seed.py, code/run.sh (command: code/run.sh, detached, nice 19).
out/<sample>/summary.txt (all numbers), counts.csv, quantiles.csv, scan.csv, fakes.csv, per_muon.csv (one row per denominator muon), per_seed.csv (one row per seed and coordinate, with the track counts at each w).
Plots out/<sample>/dist_a_origin.png, dist_a_origin_zoom.png (same, range 0.02 and 0.03), dist_b_ots.png, dist_b_muonsurf.png, scan_a_origin.png, scan_b_ots.png, scan_b_muonsurf.png.

## Not checked, not done
No independent recomputation yet.
SA reference surface for OMTF and EMTF not checked (inherited from sa_match).
No TTbar or MinBias here, so fakes come from signal samples with PU200 only.
No rectangular window scan.
The window scan's mean track count at the muon surface counts only tracks the ntuple propagated there (|deta| < 0.5 preselection), so it is a lower bound for w near 0.5 and above.
The truth rule for (b) bounds the distances it is used to measure. It requires |eta(SA) - eta(truth at vertex)| and |dphi(SA, truth at the station)| inside dR < 0.1. So the (b) deta distributions and the muon-surface dphi are cut near 0.1 by construction (this was already noted in sa_match.py step 5). The (b) OTS dphi is not cut directly, because the track at the OTS is a different point.
The (b) OTS dphi is two peaks of opposite sign (charge), at about +-0.2 rad for 10 GeV muons, the bending between r = 110 cm and the muon station. A charge-signed q*dphi would merge them. Not done, it is a definition for him.
L1 tracker muon (a) efficiency in the barrel is low (for example SingleMuPt10 79 of 284). This is the release anomaly already in STATE.md (13 Dec 17:02), not studied here.

## Run
14 Dec 2026 12:18-12:20 PT, out/run.log and out/<sample>.log. A first run at 12:15 failed on a CSV header, its log was overwritten. The 12:16 run (log out/run-1.log) had no zoom plot. Its outputs were overwritten by the 12:18 run. The counts and fakes lines of SingleMuPt10 and of all four samples printed at 12:17 match the 12:18 run (compared by eye, not file to file).
