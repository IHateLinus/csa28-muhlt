"""Python reference for the type 2 check: the standalone candidates and their track, for every event of one probe ntuple file. NOT a new definition:
the steps are those of studies/io-match/2026-12-17-sa-with-track/code/objects.py ('free' segments, SA pT > 3, L1 SA, track pairs) and the pick of
cone.py with box f = 2 (used by 2026-12-17-prompt-id/code/id.py for the design), then one track used once (clean.py: the earlier standalone keeps it).
usage: ref_type2.py <probe ntuple .root> <out.txt> [<final.txt> <sample>]     out: one line per standalone, the columns of the C++ dump (MuhltPromptMuons type2Dump), track pT in place of its index.
22 Dec 21:4x PT, optional final.txt: the last two steps of the C++ (track chi2/ndof < 2.04 up to 200 GeV, from the trackfit npz of
sa-with-track-v1 as nol1.py; the track is not already a muon of type 4 = no L1, two stations, pT > 3, same chi2 rule), one line 'T2 lumi evt trackpT' per type 2 muon."""
import sys, os
IO = '/home/users/yagil/csa28/exchange/muhlt/studies/io-match/'
sys.path.insert(0, IO + '2026-12-17-sa-with-track/code'); sys.argv_ = sys.argv; sys.argv = ['x']
import objects as O; from objects import *          # sa.py, chi2_cut, light_sa as m, match.py as mn, tables
W = np.load(IO + '2026-12-17-sa-with-track/out/windows.npz')['W']
def run(p, out, fin=None, lab=None):
    a = uproot.open(p)['probe/t'].arrays(BRX); n = len(a); S = m.segments(a); dt = S['st'] < 4; tm = f(a.ms_time); good = ~dt | ((tm > -998) & (tm != 0)); t = tm - np.where(dt, OFF[1], OFF[0]); ok = ~good | (np.abs(t) < WT)
    rp = lambda b: np.repeat(np.arange(n), m.num(a[b])); C = lambda q: np.c_[rp(q + '_pt'), f(a[q + '_eta']), f(a[q + '_phi']), f(a[q + '_pt'])]
    trk = C('trk'); kt = f(a.trk_q) / trk[:, 3]; l1 = C('l1tkfix'); l1 = l1[l1[:, 3] > 2]; L = nearest(trk[:, :3], l1[:, :3])[1] < .025
    q = mn.pairs(a, TN); k = mn.passes(q, float(TN['scale']), TN['D']) & ok[q['m']]; ns = mn.nst(mn.mask(q, k)); r1 = (ns >= np.where(reg(trk[:, 1]) == 2, 2, 1)) & (trk[:, 3] > 3); io = r1 & L
    cl = np.zeros(len(dt), bool); cl[q['m'][k & io[q['t']]]] = True; ls = C('l1sa'); hi = trk[:, 3] > 2
    c = build(S, np.where(S['ok'] & ok & ~cl)[0], 'support')[0]; c = c[1 / np.abs(c[:, 1]) > 3]; s = c[:, 8].astype(int); ph = m.wrap(c[:, 5] + O.bend(c[:, 1], s, c[:, 4]))
    L1E, EV = np.asarray(a.lumi), np.asarray(a.evt); used = set(); rows = []; BT = []
    for x in range(len(c)):
        e = int(c[x, 0]); z = ls[ls[:, 0] == e]; de = dp = np.nan
        if len(z):
            d1, d2 = z[:, 1] - c[x, 4], m.wrap(z[:, 2] - ph[x]); w = np.where(np.abs(d1) < .6)[0]
            if len(w): b = w[np.abs(d2[w]).argmin()]; de, dp = d1[b], d2[b]
        l1ok = (abs(de) < .3) & (abs(dp) < .1)
        j = np.where((trk[:, 0] == e) & hi & ~io)[0]; g = j[np.abs(trk[j, 1] - c[x, 4]) < .3]; pr = m.wrap(ph[x] - O.bend(kt[g], np.full(len(g), s[x]), np.full(len(g), c[x, 4])))
        dphi = m.wrap(trk[g, 2] - pr); g, dphi = g[np.abs(dphi) < .3], dphi[np.abs(dphi) < .3]
        r = int(reg(np.array([c[x, 4]]))[0]); pb = int(np.digitize(1 / abs(c[x, 1]), [5, 10])); qq = np.abs(np.c_[dphi, trk[g, 1] - c[x, 4], (kt[g] - c[x, 1]) / c[x, 2]]) / W[r, pb]
        h = (qq < 2).all(1) & l1ok & (trk[g, 3] > 3); bt = -1
        if h.any(): o = np.where(h)[0]; bt = int(g[o[np.argmin((qq[o] ** 2).sum(1))]])
        first = bt >= 0 and bt not in used; BT.append(bt) if first else None; used.add(bt) if bt >= 0 else None
        rows.append('SA %d %d %.9g %.9g %.9g %.9g %.9g %d %d %d %d %.9g %.9g %d %.9g %d' % (L1E[e], EV[e], c[x, 1], c[x, 2], c[x, 3], c[x, 4], c[x, 5], c[x, 6], c[x, 7], c[x, 8], c[x, 9], de, dp, l1ok, trk[bt, 3] if bt >= 0 else 0, first))
    if fin:
        F = np.load(f'/ceph/users/yagil/muhlt/sa-with-track-v1/trackfit/{lab}__{os.path.basename(p)[:-5]}.npz')['T']; by = {(int(u[0]), int(u[1]), np.float32(u[2])): u[5] / max(u[6], 1) for u in F}
        c2 = np.array([by[(int(L1E[int(e)]), int(EV[int(e)]), np.float32(pt))] if pt > 1.5 else 0. for e, pt in trk[:, [0, 3]]]); cok = (trk[:, 3] > 200) | (c2 < 2.04)
        t4 = ~L & (ns >= 2) & (trk[:, 3] > 3) & cok; fr = []
        for b in BT:
            if cok[b] and not t4[b]: fr.append('T2 %d %d %.9g' % (L1E[int(trk[b, 0])], EV[int(trk[b, 0])], trk[b, 3]))
        open(fin, 'w').write('\n'.join(fr) + ('\n' if fr else '')); print('type 2 muons', len(fr))
    open(out, 'w').write('\n'.join(rows) + '\n'); print('events', n, 'standalones', len(rows), 'with a track', sum(r.split()[-1] == '1' for r in rows)); print('END ok')
if __name__ == '__main__': run(*sys.argv_[1:5])
