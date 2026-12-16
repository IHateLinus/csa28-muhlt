# Definitions for the recompute. Counts only. All angles in rad, lengths in cm, momenta in GeV.
Files. files.txt, one line per file: sample, ntuple (tree probe/t), matching EDM file of method M1 (made for odd events only).
Events. odd = evt % 2 == 1, even = evt % 2 == 0.
Regions by |eta|: barrel < 0.83, overlap 0.83 to 1.24, endcap above.

## Muons of method M1 (odd events)
Collection vector<reco::io_v1::Muon>, label hltPhase2L3Muons, process MURELFIX, pT > 3. Match events by run, lumi, event.

## Muons of methods P, Q, R, S, T (odd and even events)
A global track (trk_*) with pT > 3 that
 (1) has enough matched stations, see the last table, and
 (2) lies within dR < 0.025 of an L1 muon (l1tkfix_pt > 2, l1tkfix_eta, l1tkfix_phi), eta and phi as stored, no propagation.
Matched station. A track matches a station when at least one segment (ms_*) of the same event in a chamber of that station passes all conditions below. There are 8 stations, s = (det-1)*4 + st-1 from chambers.csv, so DT 1-4 are 0-3, CSC 1-4 are 4-7.
A segment is used only if ms_hasphi = 1. ms_id is the chamber id. A segment measures y if it is CSC, or if ms_haszed = 1.

Tables in tables.npz. First index tb = s, but tb = 8 for CSC station 1 with ring 1 or 4. Second index b = int(|trk_eta| / 0.05), at most 51. A pair is used only if ok[tb,b].
With u = 1/trk_pt and q = trk_q
 Position direction: phi = trk_phi + q (A0 u + A1 u^2 + A2 u^3), tan(lambda) = sinh(trk_eta) (1 + Bt0 + Bt1 u^2 + Bt2 u^3).
 Line from (0, 0, trk_dz) along (cos phi, sin phi, tan lambda). Intersect it with the chamber plane. Chamber centre (px,py,pz), local axes x = (xx,xy,xz), y = (yx,yy,yz), normal z = (zx,zy,zz). The intersection must lie in front (positive distance along the line). x_t, y_t = local coordinates.
 Inside the chamber with a 5 cm margin: |y_t| < hlen + 5 and |x_t| < hw + 5, where hw goes linearly from hwbot at y = -hlen to hwtop at y = +hlen, held constant outside.
 |ms_x - x_t| < 50.
 px = |ms_x - x_t| / sqrt(S0 + S1 u^2 + ms_xerr^2), py = |ms_y - y_t| / sqrt(S2 + S3 u^2 + ms_yerr^2), py = 0 if the segment does not measure y.
 Local direction: the same form with tables Ad (for A) and Bd (for Bt) gives a vector (cos phi, sin phi, tan lambda), turned into the chamber frame, slopes lx = dx/dz, ly = dy/dz.
 ax = |ms_dxdz - lx| / sqrt(Sd0 + Sd1 u^2 + ms_dxdzerr^2), ay = |ms_dydz - ly| / sqrt(Sd2 + Sd3 u^2 + ms_dydzerr^2), ay = 0 if the segment does not measure y.
Cuts. Bin of trk_pt: 3-4, 4-5, 5-10, 10-200, >200. Region of trk_eta.
 px < 0.95 Cs, py < 0.95 Ct, with Cs and Ct of position_cuts.csv (keys ptbin, region, det, st). An empty value means no cut.
 ax < D[ptbin, region, s, 0], ay < D[ptbin, region, s, 1], D in tables.npz.

Stations needed, by the region and pT of the TRACK
| method | barrel | overlap | endcap |
|---|---|---|---|
| P | 1 | 1 | 2 |
| Q | 2 | 2 | 2 |
| R | 1 | 1 | 1 |
| S | 1 below 5 GeV, else 2 | 1 below 5 GeV, else 2 | 2 |
| T | 1 below 5 GeV, else 2 | 1 below 5 GeV, else 2 | 1 below 5 GeV, else 2 |

## Found (BsToMuMu and ZMM)
True muon: tp_* with tp_pt > 3, |tp_eta| < 2.4, hypot(tp_vx, tp_vy) < 1. Found by a method if a muon of the method lies within dR < 0.05. Region of the true muon from tp_eta.
## Real and fake (MinBias)
A muon of a method is real if a true muon lies within dR < 0.05. True muons here: tp_* with tp_pt > 2, and pumu_* with pumu_pt > 2 and pumu_bx == 0. Any other is fake. Region from the eta of the muon of the method.
