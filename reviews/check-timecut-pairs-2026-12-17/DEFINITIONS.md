# Definitions for the recompute of time window and muon pairs. Counts only. Angles in rad, lengths in cm, momenta in GeV, times in ns.
Files. files.txt, sample and ntuple (tree probe/t). Events. odd = evt % 2 == 1, even = evt % 2 == 0. Tables and cuts were made on even events, so odd events are the test. Report odd and even separately.
Two methods. Method A = stored_muons_<sample>.npz, array M, columns run lumi evt pt eta phi q dz, use pt > 3. All of them count as matched to L1. Method A exists for odd events only. Method B = section 1.
Regions by |eta|. Barrel < 0.83, overlap 0.83 to 1.24, endcap above. L1 muons. l1tkfix_* with pt > 2.

## 1. Tracks
Global tracks trk_* with pT > 3.
Matched station. A track matches a station when at least one segment (ms_*) of the same event in a chamber of that station passes all conditions below. There are 8 stations, s = (det-1)*4 + st-1 from chambers.csv, so DT 1-4 are 0-3, CSC 1-4 are 4-7.
A segment is used only if ms_hasphi = 1. ms_id is the chamber id. A segment measures y if it is CSC, or if ms_haszed = 1.

Tables in tables.npz. First index tb = s, but tb = 8 for CSC station 1 with ring 1 or 4. Second index b = int(|trk_eta| / 0.05), at most 51. A pair is used only if ok[tb,b].
With u = 1/trk_pt and q = trk_q
 Position direction: phi = trk_phi + q (A0 u + A1 u^2 + A2 u^3), tan(lambda) = sinh(trk_eta) (1 + Bt0 u^2 + Bt1 u^3 + Bt2 u^4).
 Line from (0, 0, trk_dz) along (cos phi, sin phi, tan lambda). Intersect it with the chamber plane. Chamber centre (px,py,pz), local axes x = (xx,xy,xz), y = (yx,yy,yz), normal z = (zx,zy,zz). The intersection must lie in front (positive distance along the line). x_t, y_t = local coordinates.
 Inside the chamber with a 5 cm margin: |y_t| < hlen + 5 and |x_t| < hw + 5, where hw goes linearly from hwbot at y = -hlen to hwtop at y = +hlen, held constant outside.
 |ms_x - x_t| < 50.
 px = |ms_x - x_t| / sqrt(S0 + S1 u^2 + ms_xerr^2), py = |ms_y - y_t| / sqrt(S2 + S3 u^2 + ms_yerr^2), py = 0 if the segment does not measure y.
 Local direction: the same form with tables Ad (for A) and Bd (for Bt) gives a vector (cos phi, sin phi, tan lambda), turned into the chamber frame, slopes lx = dx/dz, ly = dy/dz.
 ax = |ms_dxdz - lx| / sqrt(Sd0 + Sd1 u^2 + ms_dxdzerr^2), ay = |ms_dydz - ly| / sqrt(Sd2 + Sd3 u^2 + ms_dydzerr^2), ay = 0 if the segment does not measure y.
Cuts. Bin of trk_pt: 3-4, 4-5, 5-10, 10-200, >200. Region of trk_eta.
 px < 0.95 Cs, py < 0.95 Ct, with Cs and Ct of position_cuts.csv (keys ptbin, region, det, st). "inf" or empty means no cut. The 0.95 is the key "scale" of tables.npz, applied once.
 ax < D[ptbin, region, s, 0], ay < D[ptbin, region, s, 1], D in tables.npz.


Rule U, stations needed by the region of the track. Barrel 1, overlap 1, endcap 2.
Rule V, 2 stations in every region.
L1 match of a track. dR < 0.025 to an L1 muon, eta and phi as stored.

Time window W. The time of a segment is ms_time + 0.174 for CSC and ms_time + 0.014 for DT. A DT time of exactly 0 or of -998 and below is no valid time. With W, a segment with a valid time outside +-12.5 cannot be used. Segments without a valid time stay. Do everything without W and with W.
Muons of method B
 M1 = rule U with an L1 match.
 M2 = rule U with an L1 match, or rule V (no L1 match asked).
 M3 = rule U, no L1 match asked. M4 = rule V, no L1 match asked.

## 2. Found and fakes
True muon: tp_* with tp_pt > 3, |tp_eta| < 2.4, hypot(tp_vx, tp_vy) < 1. Found by a method if a muon of the method lies within dR < 0.05. Samples BsToMuMu and ZMM. Region from tp_eta.
MinBias. A muon of a method is real if a true muon lies within dR < 0.05. True muons here: tp_* with tp_pt > 2, and pumu_* with pumu_pt > 2 and pumu_bx == 0. Any other is fake.
Give found and fakes for A, and for M1 to M4 without and with W, by region, and the muons gained and lost with W.

## 3. Pairs
Options, each a list of muons per event. PA = method A. P1 = M1. P2 = M2. P3 = M3. P1, P2, P3 without and with W. A pair is allowed only if at least one of its two muons has an L1 match.
dz of a track = trk_dz. dz of method A = column dz.
Signal. Events of BsToMuMu and ZMM with exactly two true muons (section 2), these two of opposite charge. For each true muon take the nearest muon of the option in dR. The pair counts as found if both are within 0.05, they are two different muons, and the pair is allowed.
MinBias. An event counts if any allowed pair of muons of the option passes the cuts.
Cuts. Opposite charge of the two muons, and |dz1 - dz2| < Z. Z is the 99.5 percentile of |dz1 - dz2| of the found pairs of opposite charge of option P3 without W, BsToMuMu and ZMM together, even events. Derive Z yourself and use it. Then in addition mass between 4.5 and 6.5, and mass above 12. Mass from pt, eta, phi and the muon mass 0.10566.
Give for each option the number of signal events in the denominator, found after charge and dz, after each mass range, and the MinBias events after the same cuts.
