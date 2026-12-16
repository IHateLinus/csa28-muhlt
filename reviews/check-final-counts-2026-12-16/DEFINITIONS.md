# Definitions for the recompute. Counts only. Angles in rad, lengths in cm, momenta in GeV, times in ns.
Files. files.txt, sample and ntuple (tree probe/t). Events. odd = evt % 2 == 1, even = evt % 2 == 0. All tables and cuts were made on even events, so odd events are the independent test.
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

## 2. The standalone muon
Made from segments ms_* alone. Station index st. DT 1 to 4 are 0 to 3. CSC station 1 ring 1 or 4 is 4, CSC station 1 other rings is 5, CSC 2, 3, 4 are 6, 7, 8. Stations 4 and 5 count as the same station.
Segment in global coordinates. Position X from local (ms_x, ms_y, 0), direction V from local (ms_dxdz, ms_dydz, 1). For a DT segment with ms_haszed = 0 put ms_y = 0 and ms_dydz = 0. Flip V if V.X < 0. r = hypot(Xx, Xy), phi, z = Xz, eta = asinh(z/r).
 vr = radial and vp = azimuthal component of V in the transverse plane at phi, vz = |Vz|.
 DT: b = atan2(vp, vr), t = Vz/vr - z/r. CSC: b = atan(vp/vz |z|/r), t = vr/vz - r/|z|.
 Error of b: eb = min(1, ms_dxdzerr f), f = cos(b)^2 for DT, |z|/r for CSC. Error of phi: ep = ms_xerr / r.
 "Has z": CSC always, DT if ms_haszed = 1. A segment is usable if ms_hasphi = 1 and b is finite.
Time. CSC ms_time + 0.174, DT ms_time + 0.014. A DT time of 0 or of -998 and below is "no valid time". Drop segments with a valid time outside +-12.5. Keep segments with no valid time.
Pairs. Two usable segments a, b of one event with st_a < st_b, not the pair (4, 5). Pair number p = position in itertools.combinations(range(9), 2) with (4, 5) removed.
 eta of the pair = eta_a, but eta_b if a has no z and b has. Cell e = min(int(|eta|/0.1), 24).
 y = (b_a, b_b, phi_b - phi_a wrapped). Six window values |y1|, |y2|, |y3|, |eta_b - eta_a| (0 unless both have z), |t_a| (0 without z), |t_b| (0 without z). Each must be <= W[p,e].
 The cell needs a finite A[p,e,0,0], and use[p] must be true. standalone_constants.npz holds A, C1, W, g, use.
 Fit of k = q/pT. Model F_m = A[p,e,m,0] k + A[p,e,m,1] k|k| + A[p,e,m,2] k^3, m = 0, 1, 2. Covariance = diag(eb_a^2 + 0.0015^2, eb_b^2 + 0.0015^2, ep_a^2 + ep_b^2 + 0.001^2) + C1[p,e] u^2.
 Start k = 0, u = 0.15. Four Gauss-Newton least squares steps, after each clip k to +-0.5 and set u = |k|. Then with the last k and u, chi2 and the expected error 1/sqrt(J W J).
 Keep the pair if chi2 < 10, or chi2 < 20 when |k| > 0.1 and e < 8.
Candidate. All kept pairs linked by shared segments form one candidate. For a pair (a, b), count the stations (other than those of a and b) with a segment l for which (a, l) and (b, l) are both kept pairs. The pair with the highest count gives the candidate its values. Ties go to the smallest expected error.
 pT = 1/|k|, charge = sign k, eta = eta of the pair, phi = phi_a - sign(k) (g0 |k| + g1 k^2 + g2 |k|^3) with g[st_a, e] (0 if not finite).
Two forms. "All" uses every segment. "Rest" first removes the claimed segments. Claimed = the segment passes all conditions of section 1 with a track above 3 GeV that meets rule U. The track needs no L1 match to claim.
L1 match of a candidate. dR < 0.2 to an L1 muon.

## Found (BsToMuMu and ZMM)
True muon: tp_* with tp_pt > 3, |tp_eta| < 2.4, hypot(tp_vx, tp_vy) < 1. Found by a method if a muon of the method lies within dR < 0.05. Region of the true muon from tp_eta.
## Real and fake (MinBias)
A muon of a method is real if a true muon lies within dR < 0.05. True muons here: tp_* with tp_pt > 2, and pumu_* with pumu_pt > 2 and pumu_bx == 0. Any other is fake. Region from the eta of the muon of the method.

For the standalone use dR < 0.2 in place of 0.05, for found and for real.
Added by the standalone = true muon found by the standalone of the form "Rest" and not by the tracks. Its fakes are added to those of the tracks.

## 3. Pairs of muons
Take BsToMuMu events with exactly two true muons. Both must be found by tracks. Leg 1 is found by a track of rule U with an L1 match. Leg 2 is found by a track of
 W1. rule U with L1 match. W2. rule U with L1 match, or rule V without L1 match. W3. rule U, with or without L1 match.
MinBias. Events with two or more tracks, at least one of rule U with L1 match, the others counted by the same three options.
