# Definitions for the recompute of displaced and prompt standalone muons. Counts only. Angles in rad, lengths in cm, momenta in GeV, times in ns.
Files. files.txt, sample and ntuple (tree probe/t). GUN1 = muons starting up to 50 cm from the beam line. GUN2 = prompt muons. Both have two muons back to back and no pileup. MinBias has pileup 200.
Events. odd = evt % 2 == 1, even = evt % 2 == 0. Tables, windows and cuts were made on even events. The test is the odd events. Report odd for GUN1 and GUN2 and give even as an extra. MinBias, all events.
Regions by |eta|. Barrel < 0.83, overlap 0.83 to 1.24, endcap above.
wrap = angle into -pi to pi. clip(x, a, b) limits x to a..b.

## Stored tracks, methods S0, S1, S2
stored_tracks_<sample>.npz, array T, columns lumi evt kind pt eta phi q dxy nhits. kind 0, 1, 2 = method S0, S1, S2. Join to the ntuple by lumi and evt. Array ev lists the events processed.

## 1. Segments
ms_* of the ntuple. Station index st. DT 1 to 4 are 0 to 3. CSC station 1 ring 1 or 4 is 4, CSC station 1 other rings is 5, CSC 2, 3, 4 are 6, 7, 8. Stations 4 and 5 count as the same station (station number sid = 5 for both, else sid = st). ms_id is the chamber id of chambers.csv, with centre (px,py,pz) and local axes x = (xx,xy,xz), y = (yx,yy,yz), z = (zx,zy,zz).
Position X from local (ms_x, ms_y, 0), direction V from local (ms_dxdz, ms_dydz, 1). For a DT segment with ms_haszed = 0 put ms_y = 0 and ms_dydz = 0. Flip V if V.X < 0. R = hypot(Xx, Xy), phi, z = Xz, eta = asinh(z/R).
 vr = radial and vp = azimuthal component of V in the transverse plane at phi, vz = |Vz|.
 DT: b = atan2(vp, vr), t = Vz/vr - z/R. CSC: b = atan(vp/vz |z|/R), t = vr/vz - R/|z|.
 eb = min(1, ms_dxdzerr f), f = cos(b)^2 for DT, |z|/R for CSC. ep = ms_xerr / R.
 hz ("has z"): CSC always, DT if ms_haszed = 1. A segment is usable if ms_hasphi = 1 and b is finite.
Time. CSC ms_time + 0.174, DT ms_time + 0.014. A DT time of 0 or of -998 and below is "no valid time". Drop segments with a valid time outside +-12.5. Keep segments with no valid time.

## 2. First pass. Method B1 and its candidates
Pairs. Two usable segments a, b of one event with st_a < st_b, not the pair (4, 5). Pair number p = position in itertools.combinations(range(9), 2) with (4, 5) removed.
 eta of the pair = eta_a, but eta_b if a has no z and b has. Cell e = min(int(|eta|/0.1), 24).
 y = (b_a, b_b, wrap(phi_b - phi_a)). Six window values |y1|, |y2|, |y3|, |eta_b - eta_a| (0 unless both have z), |t_a| (0 without z), |t_b| (0 without z). Each must be <= W[p,e].
 The cell needs a finite A[p,e,0,0], and use[p] must be true. standalone_constants.npz holds A, C1, W, g, use.
 Fit of k = q/pT. Model F_m(k) = A[p,e,m,0] k + A[p,e,m,1] k|k| + A[p,e,m,2] k^3, m = 0, 1, 2. D = diag(eb_a^2 + 0.0015^2, eb_b^2 + 0.0015^2, ep_a^2 + ep_b^2 + 0.001^2). Covariance = D + C1[p,e] u^2.
 Start k = 0, u = 0.15. Four Gauss-Newton least squares steps, after each clip k to +-0.5 and set u = |k|. Then with the last k and u, chi2 and the expected error 1/sqrt(J W J).
 Keep the pair if chi2 < 10, or chi2 < 20 when |k| > 0.1 and e < 8.
Candidate. All kept pairs linked by shared segments form one candidate. Its segments are all segments of these pairs. For a pair (a, b), count the stations sid (other than those of a and b) with a segment l for which l makes a kept pair with a and a kept pair with b. The pair with the highest count gives the candidate its values. Ties go to the smallest expected error.
 k1 = k, eta = eta of the pair, phi = phi_a - sign(k) (g0 |k| + g1 k^2 + g2 |k|^3) with g[st_a, e] (0 if not finite).
Method B1 = these candidates with q/pT = k1.

## 3. Pair fit with a free distance, fit2(a, b)
Unknowns k = q/pT and d. p, e, y, A, C1, D as in section 2. A pair is valid if A[p,e,:,0] and C1[p,e] are all finite.
 q_a = tan(b_a) R_a / max(|z_a|, 1), the same for b. lim = 0.9 min(R_a, R_b). Start k = 0, d = 0, u = 0.15.
 Each pass. s_a = sqrt(R_a^2 - d^2), s_b likewise. ds = s_b - s_a, if |ds| < 5 put ds = 5 (or -5 if negative). c = (z_b - z_a)/ds. rel = min(1.5 * 1.414 / |ds|, 1).
  For CSC segments b' = asin(clip(q |c|, -0.95, 0.95)), for DT b' = b. Y = (b'_a, b'_b, y3). Covariance = D + C1 u^2, and for each CSC segment add (b' rel)^2 to the diagonal element of its b'.
  Residual r = Y - F(k) - G, G = (-asin(d/R_a), -asin(d/R_b), -asin(d/R_a) + asin(d/R_b)).
  Gauss-Newton step in k and d together (the dependence of b' and of the covariance on d is ignored in the derivatives). After the step clip k to +-0.5, d to +-lim, set u = |k|.
 11 steps, then the values at the last k, d, u. chi2 = r W r. Error sk = error of k from the 2x2 matrix.
 Longitudinal values L, all 0 unless both have hz. L1 = z_a - c s_a. L2 = wrap(th_a - tl), L3 = wrap(th_b - tl), L4 = eta_b - eta_a. tl = atan2(1, c). th of a DT = atan2(1, t + z/R). th of a CSC = atan2(t + R/max(|z|,1), sign(z)).
Refit of a candidate of the first pass. Over all pairs of its segments with st_a < st_b, not (4,5), use[p] true and valid, take the pair with the smallest sk. Values k2, d2, sk2. A candidate without such a pair is left out of method B2.

## 4. Second pass
Segments used by any candidate of the first pass are removed. From the rest, usable and in time, pairs as in section 2 with |phi_b - phi_a| < 1.2, |b_a| < 1.2, |b_b| < 1.2, |eta_b - eta_a| < 0.6 and use[p] true (the windows W of section 2 are not used).
 fit2. Keep valid pairs with |d| < 100, |k| < 0.4999, chi2 < chi2[p], |L_i| <= W[p,i], i = 1 to 4. second_pass_windows.npz holds W and chi2.
 Count of confirming stations as in section 2, among these pairs. Go through the pairs by the count, highest first, then by sk, smallest first. Skip a pair if one of its two segments is taken. Else it makes a candidate with its two segments and all its confirming segments that are not taken. These are then taken.
 Values k, sk, d of the pair, eta = eta_a, phi = phi_a.
Method B2 = the refitted candidates of the first pass (k2, with eta and phi of section 2) and the candidates of the second pass.

## 5. Fit of all stations. Method B3
For each candidate, starting values k0, d0 = k2, d2 (first pass) or k, d (second pass).
 station_tables.npz holds B, P (index st, e, 3 coefficients) and M (index e, 18, 18). e = min(int(|eta of the segment|/0.1), 24). Use only segments with finite B[st,e,0]. B_s(k) = B0 k + B1 k|k| + B2 k^3, the same for P_s.
 One segment per station sid. For every segment of the candidate f_i = wrap(phi - P_s(k0) - g), g = asin(clip(d0/R, -0.95, 0.95)). fm = angle of the sum of exp(i f_i) over all segments of the candidate. Score = |wrap(f_i - fm)| + 0.3 |b - B_s(k0) + g|. Keep the lowest score in each sid. At most 6 stations, the lowest sid first. At least 2 are needed.
 Unknowns k, d, f. lim = 0.9 min R. Start k0, clip(d0, -lim, lim), f = 0 relative to the phi of the first segment (lowest sid).
 Each pass. s_i = sqrt(max(R_i^2 - d^2, 1)), means ms of s and mz of z, vs = sum (s_i - ms)^2, c = |sum (s_i - ms)(z_i - mz)| / max(vs, 25), rel = min(1.5 / sqrt(max(vs, 25)), 1).
  CSC b' = asin(clip(q c, -0.95, 0.95)) with q of section 3, DT b' = b.
  Residuals b'_i - B_i(k) + asin(clip(d/R_i,-0.95,0.95)) and wrap(phi_i - phi_1 - f - P_i(k) - asin(clip(d/R_i,-0.95,0.95))).
  Covariance = u^2 M' + diagonal. u = max(|k|, 0.001). Diagonal eb^2 + 0.001^2, for CSC plus (b' rel)^2, and ep^2 + 0.0002^2. M' = the block of M[e of the first segment] for the stations st in the fit, order of M is b of st 0 to 8, then phi of st 0 to 8, with its negative eigenvalues set to 0.
  Gauss-Newton step in k, d, f with a very weak prior of d (0 +- 10000 cm). Clip k to +-0.5 and d to +-lim.
 13 steps, then chi2 at the last values.
 If there are 3 or more stations and chi2 > 20, repeat the fit with each station left out in turn, same start. Take the one with the lowest chi2 if it is lower than the first by more than 20.
Method B3 = all candidates with this k. If the fit does not exist the value of B2 is used.

## 6. Counts in GUN1 and GUN2
True muons. tp_pt > 2, |tp_eta| < 2.4, rr = hypot(tp_vx, tp_vy) < 50 in GUN1 and < 1 in GUN2. dxy = |-tp_vx sin(tp_phi) + tp_vy cos(tp_phi)|.
An object belongs to a muon if it lies within dR < 0.5. The pT given to the muon is the highest pT among its objects. Its q/pT is that of the nearest object. L1 standalone = any l1sa_* within dR < 0.5.
T1. tp_pt > 3. Muons, and found (any object at any pT), for B1, B2, B3, candidates of the second pass alone, S0, S1, S2, L1 standalone. Bins of dxy 0-5, 5-10, 10-20, 20-30, 30-50, also 20-50. By region and all together. GUN2 without dxy bins.
T2. Muons with a pT above 10 and above 20. Bins of tp_pt 2-5, 5-10, 10-15, 15-20, 10-20, 20-30, 30-40, 30-100. dxy 0-5, 5-20, 20-50. By region. Same methods.
T3. Value (q/pT of the object) * tp_q * tp_pt for found muons. Median, half of the 16 to 84 percentile width and the share above 0. tp_pt 3-10, 10-30, 30-100, dxy 0-5, 5-20, 20-50, by region. B1, B2, B3, S0, S1, S2.
T4. GUN1 only, tp_pt > 3, all events (odd and even). Within dR < 0.5 of the muon: l3_* with l3_pt > 3, trk_* with trk_pt > 3, B1 with pT > 3, and B1 with pT > 3 that also has an l1sa_* within dR < 0.3 of it. Bins of dxy 0-1, 1-5, 5-10, 10-20, 20-50 and all.

## 7. MinBias
Tracks. Global tracks trk_* with pT > 3. Matching to segments as follows, only with segments inside the time window of section 1. L1 muons here are l1tkfix_* with pt > 2. In this part CSC station 1 ring 1 or 4 has tb = 8, not the station index of section 1.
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

Good track. Rule U with an L1 match, or rule V. Claimed segment = it passes all conditions with a good track.
Real. A true muon within dR < 0.5. True muons here tp_* with tp_pt > 2, and pumu_* with pumu_pt > 2 and pumu_bx == 0.
T5. Methods B2 and B3 made from all segments, and made from the segments that are not claimed. For MinBias use min(chi2[p], 30) as the chi2 cut of the second pass. Events with at least one candidate above 3, 5, 10, 20 GeV, the same with an l1sa_* within dR < 0.3 of it, and the number of these events with one that is not real. First pass, second pass and either, separately.
T6. S0, S1, S2 in the same events. Events with at least one above 3, 5, 10, 20 GeV. The same for those with no good track within dR < 0.3. The same with an l1sa_* within dR < 0.3. And the number of events with one that is not real.
