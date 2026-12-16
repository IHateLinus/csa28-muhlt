"""Release standalone (L2, FIXED L1, rerun in the pilot) against our light standalone from ALL segments, same odd BsToMuMu events of the pilot files. NOT CHECKED.
usage: compare.py <pilot npz dir> <tag>
found: pT > 3 GeV within dR < 0.2 of the true muon, same rule for both. L2 = the UpdatedAtVtx instance, l2 as fitted is given as a cross-check. Ours without time cut, and with it.
linked = the true muon has a fixed L1 tracker muon above 2 GeV within dR < 0.025 (link rule of the final table, applied here to the true muon because a standalone direction is too coarse for it)."""
import sys; from lib import *; from steps import steps, NAMES
C = load('BsToMuMu', pilot=sys.argv[1]); tag = sys.argv[2]; M = C['mu']; m = mu(C); n = len(M); x = own(C); v = rel(C); u = rel(C, 'l2'); r = reg(M[:, 2]); p = pbin(M[:, 1]); rng = np.random.default_rng(1)
assert (np.sort(C['fix'][:, :4].astype('f4'), 0) == np.sort(C['fixjob'].astype('f4'), 0)).all()
io, do = nearest(m, x, x[:, 3] > 3); iv, dv = nearest(m, v, v[:, 3] > 3); iu, du = nearest(m, u, u[:, 3] > 3); O, V, U = do < CONE, dv < CONE, du < CONE; Ot = nearest(m, x, (x[:, 3] > 3) & tin(x[:, 5]))[1] < CONE
fx = np.c_[C['fix'][:, [0, 2, 3, 1]]]; link = nearest(m, fx, fx[:, 3] > 2)[1] < .025; link35 = nearest(m, fx, fx[:, 3] >= 3.5)[1] < .025
print('files', len({int(e // 1000) for e in M[:, 0]}), 'odd events', C['n'], 'muons', n, '| ours', O.sum(), 'with time cut', Ot.sum(), '| L2 at vertex', V.sum(), 'L2 as fitted', U.sum(), '| linked to fixed L1', link.sum(), 'ours and linked', (O & link).sum(), 'L2 and not linked', (V & ~link).sum(), '| ours of all BsToMuMu: 2898 of 3720')
rows = []
for nm, d in (('all', np.ones(n, bool)), ('linked', link)):
    for g in list(range(3)) + [-1]:
        for b in list(range(4)) + [-1]:
            h = d & ((r == g) | (g < 0)) & ((p == b) | (b < 0)); a, c = int((h & V & ~O).sum()), int((h & O & ~V).sum()); k = h.sum()
            rows.append([nm, RG[g] if g >= 0 else 'all', PN[b] if b >= 0 else 'all', int(k), int((h & V & O).sum()), a, c, int((h & ~V & ~O).sum()), int((h & V).sum()), int((h & O).sum()), c - a, '%.1f' % np.sqrt(a + c), int((h & U).sum()), int((h & Ot).sum())])
write(f'paired_{tag}', ['true muons', 'region', 'pt', 'muons', 'both', 'L2 only', 'ours only', 'neither', 'L2', 'ours', 'ours minus L2', 'error', 'L2 as fitted', 'ours with time cut'], rows)

R = steps(C); rows = []
for g in range(3):
    for b in list(range(4)) + [-1]: h = V & ~O & (r == g) & ((p == b) | (b < 0)); rows.append([RG[g], PN[b] if b >= 0 else 'all', int(h.sum())] + [int((h & (R['step'] == k)).sum()) for k in range(7)])
h = V & ~O; rows.append(['all', 'all', int(h.sum())] + [int((h & (R['step'] == k)).sum()) for k in range(7)]); write(f'why_L2_only_{tag}', ['region', 'pt', 'L2 only'] + NAMES[:7], rows)
# L2 hits: segments of the ms_ list used by each L2
S = C['seg']; H = C['hit']; det = H[:, 2].astype(np.int64); sub = (det >> 25) & 7                     # 1 DT 2 CSC 3 RPC 4 GEM
key = lambda ev, i, xx: ev * 1e14 + (i % 2**33) * 1e4                                              # event and chamber, x is compared below
L = C['l2']; seg_i, hit_i = join(H[:, 0], S[:, 0]); k = (det[seg_i] == S[hit_i, 11].astype(np.int64)) & (np.abs(H[seg_i, 3] - S[hit_i, 12]) < .02) & (np.abs(H[seg_i, 4] - S[hit_i, 13]) < .02); seg_i, hit_i = seg_i[k], hit_i[k]
isseg = np.isin(sub, (1, 2)); print('L2 hits', len(H), 'DT, CSC, RPC, GEM', [int((sub == s).sum()) for s in (1, 2, 3, 4)], '| DT and CSC hits found in the segment list', len(np.unique(seg_i)), 'of', int(isseg.sum()))
a_, b_ = join(C['l2v'][:, 0], L[:, 0]); k = (C['l2v'][a_, 5] == L[b_, 5]) & (np.abs(C['l2v'][a_, 11] - L[b_, 11]) < 1e-3 * (1 + L[b_, 11])); key2 = np.full(len(v), -1); key2[a_[k]] = b_[k]; assert (np.bincount(a_[k], minlength=len(v)) == 1).all(); print('L2 at vertex linked to L2 as fitted by hits and chi2', (key2 >= 0).sum(), 'of', len(v), 'more than one', (np.bincount(a_[k], minlength=len(v)) > 1).sum())                                                              # L2 at vertex -> L2 as fitted
rows = []
for i in np.where(V & ~O)[0]:
    l = key2[iv[i]]; hs = hit_i[H[seg_i, 1] == l]; sg = S[hs]; same = sg[:, 9] == M[i, 17]; allow = [x_ for x_ in sg]; st = [['MB1', 'MB2', 'MB3', 'MB4', 'ME1', 'ME1', 'ME2', 'ME3', 'ME4'][int(s)] for s in sg[:, 1]]
    ownst = len({s for s, o in zip(st, same) if o}); usable = len({s for s, o in zip(st, sg[:, 6]) if o})
    rows.append([RG[r[i]], '%.2f' % M[i, 1], '%.2f' % M[i, 2], NAMES[R['step'][i]], int(R['nst'][i]), int(M[i, 12] + M[i, 13]), int(M[i, 14]), int(M[i, 15]), '%.2f' % v[iv[i], 3], '%.3f' % dv[i], '+'.join(sorted(set(st))), len(set(st)), ownst, usable, int(L[l, 8]), int(L[l, 9]), int(link[i]),
                 '%.2f' % R['candpt'][i], '%.3f' % R['canddr'][i], '%.2f' % R['ownpt'][i], '%.3f' % R['owndr'][i], '%.1f' % R['chi2'][i], '%.2f' % R['wratio'][i], ['ba', 'bb', 'dphi', 'deta', 'ta', 'tb'][R['worst'][i]] if R['worst'][i] >= 0 else '', ';'.join('%.0f' % t for t in sg[:, 8])])
write(f'L2_only_muons_{tag}', ['region', 'true pt', 'true eta', 'step', 'own stations with segment', 'sim DT+CSC stations', 'sim RPC stations', 'sim GEM stations', 'L2 pt', 'L2 dR', 'L2 stations', 'n L2 stations', 'of these own', 'of these with phi', 'L2 RPC hits', 'L2 GEM hits', 'linked', 'cand pt', 'cand dR', 'own pair pt', 'own pair dR', 'smallest chi2', 'window ratio', 'window', 'L2 segment times'], rows)
rows_L2 = rows; q = np.array([[c[3] in NAMES[:2], c[11] >= 2, c[12] >= 2, c[14] + c[15] > 0] for c in rows], bool).reshape(-1, 4); z = q[:, 0]
print('L2-only muons with own segments in fewer than two stations:', z.sum(), '| L2 uses segments in two or more stations', (z & q[:, 1]).sum(), '| L2 in one station plus RPC or GEM hits', (z & ~q[:, 1] & q[:, 3]).sum(), '| one station, no RPC or GEM', (z & ~q[:, 1] & ~q[:, 3]).sum())
# same table with the time cut on ours
rows = []
for nm, d in (('all', np.ones(n, bool)), ('linked', link)):
    for g in list(range(3)) + [-1]:
        for b in list(range(4)) + [-1]: h = d & ((r == g) | (g < 0)) & ((p == b) | (b < 0)); a, c = int((h & V & ~Ot).sum()), int((h & Ot & ~V).sum()); rows.append([nm, RG[g] if g >= 0 else 'all', PN[b] if b >= 0 else 'all', int(h.sum()), int((h & V & Ot).sum()), a, c, int((h & ~V & ~Ot).sum()), c - a, '%.1f' % np.sqrt(a + c)])
write(f'paired_timecut_{tag}', ['true muons', 'region', 'pt', 'muons', 'both', 'L2 only', 'ours only', 'neither', 'ours minus L2', 'error'], rows)
print('L2 only, linked:', int((V & ~O & link).sum()), 'by step', dict(zip(NAMES[:7], [int((V & ~O & link & (R['step'] == k)).sum()) for k in range(7)])), '| L2 found, ours lost only by the time cut', int((V & O & ~Ot).sum()))
# pT under 3 and direction: is the candidate pulled away by segments that are not the muon's. The pair that gives the candidate its pT is the one with the smallest expected error
def candpair(i):
    c = nearest(m[i:i + 1], x)[0][0]; cs = C['cs_all']; sg = cs[cs[:, 0] == c, 1].astype(int); return c, sg
pl = []
for i in np.where(V & ~O & np.isin(R['step'], (5, 6)))[0]:
    s_ = S[:, 9] == M[i, 17]; sc = np.unique(C['cs_all'][np.isin(C['cs_all'][:, 1], np.where(s_)[0]), 0]); g_ = C['cs_all'][np.isin(C['cs_all'][:, 0], sc), 1].astype(int); fo = g_[~s_[g_]]
    pl.append([RG[r[i]], '%.2f' % M[i, 1], '%.2f' % M[i, 2], NAMES[R['step'][i]], int(R['ownok'][i]), '%.2f' % R['ownpt'][i], '%.3f' % R['owndr'][i], '%.2f' % R['candpt'][i], len(g_) - len(fo), len(fo), int((np.abs(S[fo, 8]) > 12.5).sum()), ';'.join('%.0f' % t for t in S[fo, 8])])
write(f'pulled_{tag}', ['region', 'true pt', 'true eta', 'step', 'own pair right', 'own pair pt', 'own pair dR', 'cand pt', 'own segments', 'other segments', 'of these |t| > 12.5 ns', 'times of the others'], pl)
# does the stored L2 (released L1) equal the one with the fixed L1, by region
st = C['l2s'][:, [0, 2, 3, 1]]; rows = []
for g in range(3): h = reg(u[:, 1]) == g; e = nearest(u[h][:, :3], st[:, :3]); ok = (e[1] < 1e-3) & (np.abs(st[e[0], 3] / u[h][:, 3] - 1) < 1e-3); h2 = reg(st[:, 1]) == g; rows.append([RG[g], int(h.sum()), int(h2.sum()), int(ok.sum())])
write(f'l2_released_vs_fixed_{tag}', ['region', 'L2 fixed L1', 'L2 released L1', 'same muon in both'], rows)
# ours only
sd = C['seed']; s4 = np.c_[sd[:, [0, 3, 4, 2]]]; seeded = nearest(m, s4)[1] < .025; anyL2 = nearest(m, u)[1]; anyV = nearest(m, v)[1]
w = np.select([~link, ~link35, ~seeded, anyV >= .2], [0, 1, 2, 3], 4); rows = []; nn = ['no fixed L1 muon above 2 GeV', 'L1 muon under 3.5 GeV', 'L1 muon, no seed', 'seed, no L2 within 0.2', 'L2 pT under 3']
for g in list(range(3)) + [-1]: h = O & ~V & ((r == g) | (g < 0)); rows.append([RG[g] if g >= 0 else 'all', int(h.sum())] + [int((h & (w == k)).sum()) for k in range(5)])
write(f'why_ours_only_{tag}', ['region', 'ours only'] + nn, rows)
# quality on muons both find
def qty(y): a, b, c = np.percentile(y, [16, 50, 84]); return b, (c - a) / 2
B = V & O; rows = []
for g in range(3):
    for b in range(4):
        h = np.where(B & (r == g) & (p == b))[0]; nh = len(h)
        if nh < 10: rows.append([RG[g], PN[b], nh] + ['few'] * 10); continue
        row = [RG[g], PN[b], nh]; Y = {}
        for nm, ob, ix in (('L2', v, iv), ('ours', x, io)): o = ob[ix[h]]; t = M[h]; Y[nm] = (o[:, 3] / t[:, 1], wrap(o[:, 2] - t[:, 3]) * t[:, 4] * 1e3, (o[:, 1] - t[:, 2]) * 1e3, o[:, 4] == t[:, 4])
        bt = rng.integers(0, nh, (500, nh))
        for nm in ('L2', 'ours'):
            f = Y[nm]; a = [(qty(f[0][k])[0], qty(f[0][k])[1] / qty(f[0][k])[0], qty(f[1][k])[1], qty(f[2][k])[1]) for k in bt]; e = np.std(a, 0); c = (qty(f[0])[0], qty(f[0])[1] / qty(f[0])[0], qty(f[1])[1], qty(f[2])[1]); row += ['%.3f+-%.3f' % (c[0] - 1, e[0]), '%.3f+-%.3f' % (c[1], e[1]), '%.0f+-%.0f' % (c[2], e[2]), '%.0f+-%.0f' % (c[3], e[3]), int((~f[3]).sum())]
        rows.append(row)
write(f'quality_{tag}', ['region', 'pt', 'both found'] + [f'{a} {b}' for a in ('L2', 'ours') for b in ('pT bias', 'pT width', 'phi width mrad', 'eta width e-3', 'wrong charge')], rows)
# fakes in the same events: true muon of crossing 0 above 2 GeV within 0.2 = real
T = np.r_[C['tin0'][C['tin0'][:, 1] > 2][:, [0, 2, 3]], C['pu'][(C['pu'][:, 1] > 2) & (C['pu'][:, 4] == 0)][:, [0, 2, 3]]]; rows = []
for nm, o in (('L2, fixed L1', v), ('ours, all segments', x), ('ours, time cut', x[tin(x[:, 5])]), ('ours, time cut, fixed L1 within 0.2', x[tin(x[:, 5]) & (nearest(x[:, :3], fx, fx[:, 3] > 2)[1] < .2)])):
    for th in (3, 5, 10): o_ = o[o[:, 3] > th]; re = nearest(o_[:, :3], T)[1] < CONE; rows.append([nm, th, len(o_), int(re.sum()), int((~re).sum()), '%.4f+-%.4f' % ((~re).sum() / C['n'], np.sqrt((~re).sum()) / C['n'])])
write(f'fakes_signal_events_{tag}', ['what', 'pT above', 'objects', 'real', 'fake', 'fakes per event'], rows)
print('END ok')
h = [c for c in rows_L2]; c2 = [c for c in h if c[3] == 'chi2']; w_ = [c for c in h if c[3] == 'windows']
print('chi2 losses', len(c2), 'smallest chi2 sorted', sorted(float(c[21]) for c in c2), '| L2 uses fewer of the own stations than there are', sum(c[12] < c[4] for c in c2), '| only two own stations', sum(c[4] == 2 for c in c2)); print('window losses', len(w_), 'ratio to the window', sorted(float(c[22]) for c in w_), [c[23] for c in w_])
print('all L2 only: L2 stations with DT or CSC segment', np.bincount([c[11] for c in h]).tolist(), 'RPC hits >= 1 in', sum(c[14] > 0 for c in h), 'GEM hits >= 1 in', sum(c[15] > 0 for c in h), 'of', len(h)); allst = [len({int(s) for s in np.where(S[hit_i[H[seg_i, 1] == key2[k]], 1] == 4, 5, S[hit_i[H[seg_i, 1] == key2[k]], 1])}) for k in iv[V]]; print('all L2 found muons: L2 stations', np.bincount(allst).tolist())
one_ = [c for c in h if c[3] in NAMES[:2]]; print('fewer than two own stations, L2 stations', [c[10] for c in one_], 'RPC hits', [c[14] for c in one_], 'GEM', [c[15] for c in one_], 'true pT', [c[1] for c in one_], 'L2 pT', [c[8] for c in one_], 'sim stations', [c[5] for c in one_])
# muons with segments in fewer than two own stations, all of them: does L2 find them
h1 = R['nst'] < 2
for k in (0, 1): z_ = R['nst'] == k; print('own stations', k, 'muons', int(z_.sum()), 'linked', int((z_ & link).sum()), 'L1 above 3.5', int((z_ & link35).sum()), 'L2 found', int((z_ & V).sum()), 'ours found', int((z_ & O).sum()))
print('END2')
# L2 found with few stations: valid hits, pT against the fixed L1 muon it was seeded from and against the truth
hh = np.where(V & link35)[0]; lf = nearest(m, fx, fx[:, 3] >= 3.5)[0]; ns = np.array([len({int(5 if s == 4 else s) for s in S[hit_i[H[seg_i, 1] == key2[k]], 1]}) for k in iv[hh]]); vh = C['l2v'][iv[hh], 5]
hb = np.isin(hh, np.where(~O)[0]); rows = []
for nm, s_ in (('L2 without DT or CSC segment', ns == 0), ('one station', ns == 1), ('two', ns == 2), ('three or four', ns > 2)):
    a = v[iv[hh[s_]], 3]; L1p = fx[lf[hh[s_]], 3]; t = M[hh[s_], 1]; rows.append([nm, int(s_.sum()), int((s_ & hb).sum()), int((vh[s_] == 0).sum()), int((vh[s_] <= 3).sum()), '%.3f' % np.median(np.abs(a / L1p - 1)), '%.3f' % np.median(np.abs(a / t - 1)), '%.3f' % np.median(a / t - 1)])
write(f'L2_by_stations_{tag}', ['L2', 'found muons', 'of these L2 only', 'no valid hit', 'three or fewer valid hits', 'median |L2 pT / L1 pT - 1|', 'median |L2 pT / true pT - 1|', 'median L2 pT / true pT - 1'], rows)
k0 = hh[ns == 0]; print('L2 without segment: true pT, L1 pT, L2 pT, valid hits, RPC hits', [(round(M[k, 1], 2), round(fx[lf[k], 3], 2), round(v[iv[k], 3], 2), int(C['l2v'][iv[k], 5]), int(C['l2v'][iv[k], 8])) for k in k0])
print('END3')
