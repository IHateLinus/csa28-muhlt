# l1-barrel-stub-test-v2 (muhlt, 14 Dec 2026). (a) released vs (b) patched barrel stub eta, several files of one sample combined.
# Input: the per-object csv of dump.py (unchanged copy of the v1 dump) for each file: <dumpdir>/<tag>_tkmu.csv, <tag>_gen.csv.
# Definitions, the same as v1 analyze.py (unchanged copy in this folder):
#  truth muon: generator muon, status 1, |pdgId| 13 (genParticles of the signal event only). Region by truth |eta|:
#              barrel < 0.83, overlap 0.83-1.24, endcap 1.24-2.4, outside >= 2.4.
#  found: at least one L1 tracker muon of the collection with dR(tk muon eta/phi, truth eta/phi at the vertex) < DR_CONE.
#  fake: an L1 tracker muon with no truth muon (any |eta|, any pT) within dR < DR_CONE. Region of a fake by its own |eta()|.
#  tk muon identity for the paired a/b lists: (file, event, hwPt, hwEta, hwPhi), as in v1 fake_pairs.py.
# New here
#  truth pT bins 2-3, 3-5, 5-10, > 10 GeV, with < 2 GeV kept as an underflow row.
#  L1 pT bins for fakes 2-5, 5-10, > 10 GeV, with < 2 GeV kept as an underflow row.
#  68% Clopper-Pearson for fractions (ROOT TEfficiency). 68% bootstrap over events (2000 resamples, seed 12345, 16-84% percentiles)
#  for fakes per event in (a), in (b) and for the paired difference (b) - (a) on the same resampled events.
# Changed 14 Dec 2026 (A. Yagil about 16:24 PT). Outputs made before are in <outdir>/earlier/dr0p02/.
#  DR_CONE = 0.025 (was 0.02), "Dr<0.025 cone.", for found truth muons and for fakes.
#  Truth pT bins 3-4 and 4-5 replace 3-5 ("maybe add a bin of 3-4, 4-5 given the steepness"). Tables carry 3-4, 4-5 and the sum 3-5
#  in every region. The barrel plot uses < 2, 2-3, 3-4, 4-5, 5-10, > 10. The overlap and endcap plots keep 3-5.
#  Charge ("add the charge when can"): column charge of the dump is phCharge. For each found truth muon, the tk muon with the
#  smallest dR inside the cone is compared with the truth charge -sign(pdgId). Output charge_region.csv.
#  Plot names "released L1" (a) and "fixed L1" (b).
# usage: python3 analyze_v2.py <outdir> <sample label> <dumpdir1>:<tag1> [<dumpdir2>:<tag2> ...]
import sys, csv, math, collections, os, random
import ROOT
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
outdir, label = sys.argv[1], sys.argv[2]
inputs = [a.split(':') for a in sys.argv[3:]]
os.makedirs(outdir, exist_ok=True)
CL = 0.682689492
# Match cone. A. Yagil, 14 Dec 2026 about 16:24 PT, "Dr<0.025 cone." (was 0.02). Used for found truth muons and for fakes.
DR_CONE = 0.025
def cp(k, n):
    if n == 0:
        return (float('nan'), float('nan'))
    return (ROOT.TEfficiency.ClopperPearson(n, k, CL, False), ROOT.TEfficiency.ClopperPearson(n, k, CL, True))
def dr(e1, p1, e2, p2):
    return math.hypot(e1 - e2, math.remainder(p1 - p2, 2 * math.pi))
def region(ae):
    if ae < 0.83: return 'barrel'
    if ae < 1.24: return 'overlap'
    if ae < 2.4: return 'endcap'
    return 'outside'
REGS = ['barrel', 'overlap', 'endcap', 'outside']
def tbin(pt):
    if pt < 2: return 'pt<2'
    if pt < 3: return '2-3'
    if pt < 4: return '3-4'
    if pt < 5: return '4-5'
    if pt < 10: return '5-10'
    return '>10'
TBINS = ['pt<2', '2-3', '3-4', '4-5', '5-10', '>10']
def inbin(r, pb):
    # table row selector: a single bin, '3-5' = 3-4 + 4-5, 'pt>=2', 'all'
    if pb == 'all': return True
    if pb == 'pt>=2': return r['ptbin'] != 'pt<2'
    if pb == '3-5': return r['ptbin'] == '3-4' or r['ptbin'] == '4-5'
    return r['ptbin'] == pb
def lbin(pt):
    if pt < 2: return 'pt<2'
    if pt < 5: return '2-5'
    if pt < 10: return '5-10'
    return '>10'
LBINS = ['pt<2', '2-5', '5-10', '>10']
out = open('%s/summary.txt' % outdir, 'w')
def P(*a):
    s = ' '.join(str(x) for x in a); print(s); out.write(s + '\n')

tk = collections.defaultdict(list); gen = collections.defaultdict(list); events = []
for ddir, tag in inputs:
    evs = set()
    for r in csv.DictReader(open('%s/%s_tkmu.csv' % (ddir, tag))):
        tk[(tag, r['evt'], r['coll'])].append(r); evs.add(r['evt'])
    for r in csv.DictReader(open('%s/%s_gen.csv' % (ddir, tag))):
        gen[(tag, r['evt'])].append(r); evs.add(r['evt'])
    for r in csv.DictReader(open('%s/%s_stubs.csv' % (ddir, tag))):
        evs.add(r['evt'])
    events += [(tag, e) for e in sorted(evs, key=int)]
P('sample', label, 'files', [t for _, t in inputs], 'events', len(events))

# 1. truth muons, found in a / b
rows = []
for ev in events:
    for g in gen.get(ev, []):
        ge, gp, gpt = float(g['eta']), float(g['phi']), float(g['pt'])
        row = {'file': ev[0], 'evt': ev[1], 'pdgId': g['pdgId'], 'pt': g['pt'], 'eta': g['eta'], 'phi': g['phi'],
               'region': region(abs(ge)), 'ptbin': tbin(gpt), 'q_truth': -1 if int(g['pdgId']) > 0 else 1}
        for c in ['stored', 'a', 'b']:
            m = [t for t in tk.get(ev + (c,), []) if dr(float(t['eta']), float(t['phi']), ge, gp) < DR_CONE]
            row['found_' + c] = int(len(m) > 0)
            # charge of the matched tk muon (nearest in dR) vs truth charge; '' if not found
            if m:
                best = min(m, key=lambda t: dr(float(t['eta']), float(t['phi']), ge, gp))
                row['q_' + c] = int(best['charge']); row['qok_' + c] = int(int(best['charge']) == row['q_truth'])
            else:
                row['q_' + c] = ''; row['qok_' + c] = ''
            row['nst_' + c] = max([int(t['nStations']) for t in m], default=-1)
        rows.append(row)
if rows:
    with open('%s/per_truth.csv' % outdir, 'w') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
P('truth muons', len(rows), 'by region', dict(collections.Counter(r['region'] for r in rows)),
  'by pT bin', dict(collections.Counter(r['ptbin'] for r in rows)))
P('stored == a for every truth muon:', all(r['found_stored'] == r['found_a'] for r in rows))
with open('%s/eff_region_ptbin.csv' % outdir, 'w') as f:
    w = csv.writer(f)
    w.writerow(['sample', 'region', 'truth_pt_bin', 'n_truth', 'found_a', 'eff_a', 'cp68_lo_a', 'cp68_hi_a',
                'found_b', 'eff_b', 'cp68_lo_b', 'cp68_hi_b', 'both', 'only_a', 'only_b', 'neither'])
    P('FRACTION of truth muons with an L1 tk muon within dR < %g, (a) vs (b), 68%% CP; paired only a / only b' % DR_CONE)
    for reg in REGS:
        for pb in TBINS + ['3-5', 'all', 'pt>=2']:
            rr = [r for r in rows if r['region'] == reg and inbin(r, pb)]
            n = len(rr); ka = sum(r['found_a'] for r in rr); kb = sum(r['found_b'] for r in rr)
            both = sum(1 for r in rr if r['found_a'] and r['found_b'])
            oa = sum(1 for r in rr if r['found_a'] and not r['found_b']); ob = sum(1 for r in rr if r['found_b'] and not r['found_a'])
            la, ha = cp(ka, n); lb, hb = cp(kb, n)
            f3 = lambda x: '%.4f' % x if n else ''
            w.writerow([label, reg, pb, n, ka, f3(ka / n if n else 0), f3(la), f3(ha), kb, f3(kb / n if n else 0), f3(lb), f3(hb),
                        both, oa, ob, n - both - oa - ob])
            if n:
                P('  %-8s %-6s n %3d  a %3d %.3f [%.3f, %.3f]  b %3d %.3f [%.3f, %.3f]  only a %d only b %d' %
                  (reg, pb, n, ka, ka / n, la, ha, kb, kb / n, lb, hb, oa, ob))
            else:
                P('  %-8s %-6s n   0' % (reg, pb))
# charge of the matched tk muon vs truth charge, found truth muons, per region (and truth pT >= 2)
with open('%s/charge_region.csv' % outdir, 'w') as f:
    w = csv.writer(f); w.writerow(['sample', 'region', 'truth_pt_bin', 'coll', 'n_found', 'n_charge_right', 'frac', 'cp68_lo', 'cp68_hi', 'n_charge_wrong'])
    P('CHARGE of the matched (nearest) tk muon equal to the truth charge, found truth muons, 68% CP')
    for reg in REGS + ['all']:
        for pb in ['all', 'pt>=2']:
            rr = [r for r in rows if (reg == 'all' or r['region'] == reg) and inbin(r, pb)]
            for c in ['stored', 'a', 'b']:
                fd = [r for r in rr if r['found_' + c]]; n = len(fd); k = sum(r['qok_' + c] for r in fd); lo, hi = cp(k, n)
                w.writerow([label, reg, pb, c, n, k, '%.4f' % (k / n) if n else '', '%.4f' % lo if n else '', '%.4f' % hi if n else '', n - k])
                if pb == 'all':
                    P('  %-8s %-6s %-6s right %3d / %3d  wrong %d' % (reg, pb, c, k, n, n - k))
with open('%s/truth_only_a_or_b.csv' % outdir, 'w') as f:
    w = csv.writer(f); w.writerow(['file', 'evt', 'pdgId', 'pt', 'eta', 'phi', 'region', 'found_a', 'found_b', 'nst_a', 'nst_b'])
    for r in rows:
        if r['found_a'] != r['found_b']:
            w.writerow([r[k] for k in ['file', 'evt', 'pdgId', 'pt', 'eta', 'phi', 'region', 'found_a', 'found_b', 'nst_a', 'nst_b']])

# 2. plots: fraction vs truth |eta| (truth pT >= 2) and vs truth pT per region; under and overflow bins in each series' colour
COL = {'a': '#1f6fb4', 'b': '#d9541e'}
NAME = {'a': 'released L1', 'b': 'fixed L1'}
COND = 'CMSSW_20_1_0_pre5 PU200 D128, %d events (%d files)' % (len(events), len(inputs))
def plot(bins, xpos, xlab, ticks, ticklabels, sel, fname, csvname, xlim):
    # bins: list of (name, lo, hi, selector); first and last are under and overflow
    with open('%s/%s' % (outdir, csvname), 'w') as f:
        w = csv.writer(f); w.writerow(['sample', 'selection', 'bin', 'lo', 'hi', 'coll', 'n_truth', 'n_found', 'eff', 'cp68_lo', 'cp68_hi'])
        fig, ax = plt.subplots(figsize=(10, 5.5))
        for j, c in enumerate(['a', 'b']):
            xs, ys, el, eh = [], [], [], []
            for i, (name, lo, hi, selfn) in enumerate(bins):
                rr = [r for r in rows if selfn(r)]
                n = len(rr); k = sum(r['found_' + c] for r in rr); l, h = cp(k, n)
                w.writerow([label, sel, name, lo, hi, c, n, k, '%.4f' % (k / n) if n else '', '%.4f' % l if n else '', '%.4f' % h if n else ''])
                x = xpos[i] + (-0.012 if c == 'a' else 0.012) * (xlim[1] - xlim[0]) / 3.0
                if n:
                    xs.append(x); ys.append(k / n); el.append(k / n - l); eh.append(h - k / n)
                elif c == 'a' and 0 < i < len(bins) - 1:
                    ax.annotate('no\ntruth', (xpos[i], 0.03), ha='center', fontsize=7, color='k')
                if i == 0 or i == len(bins) - 1 or n < 10:
                    ax.annotate('%d/%d' % (k, n), (xpos[i], 1.10 - 0.06 * j), ha='center', fontsize=7, color=COL[c])
            ax.errorbar(xs, ys, yerr=[el, eh], fmt='o', ms=4, color=COL[c], label=NAME[c], capsize=2)
        ax.set_xticks(ticks); ax.set_xticklabels(ticklabels); ax.set_xlim(*xlim); ax.set_ylim(0, 1.18)
        ax.set_xlabel(xlab); ax.set_ylabel('fraction with an L1 tracker muon within dR < %g' % DR_CONE)
        ax.set_title('%s, %s. Truth muons (status 1), %s.\nL1 tracker muon (GMT rerun) within dR < %g of truth direction. '
                     '68%% CP. k/n in series colour for under/overflow and bins with n < 10. NOT CHECKED' % (label, COND, sel, DR_CONE), fontsize=8.5)
        ax.legend(loc='upper left', bbox_to_anchor=(1.005, 1.0), fontsize=8.5)  # outside the axes, clear of points and k/n counts
        fig.tight_layout(); fig.savefig('%s/%s' % (outdir, fname), dpi=120); plt.close(fig)
# vs |eta|, 0.1 bins 0-2.4, underflow |eta| < 0 (empty by construction), overflow |eta| >= 2.4; truth pT >= 2 GeV
eb = [('under', '-inf', 0.0, lambda r: abs(float(r['eta'])) < 0)]
for i in range(24):
    lo, hi = round(0.1 * i, 1), round(0.1 * (i + 1), 1)
    eb.append(('%.1f-%.1f' % (lo, hi), lo, hi, (lambda lo, hi: lambda r: lo <= abs(float(r['eta'])) < hi and float(r['pt']) >= 2)(lo, hi)))
eb.append(('over', 2.4, 'inf', lambda r: abs(float(r['eta'])) >= 2.4 and float(r['pt']) >= 2))
eb[0] = ('under', '-inf', 0.0, lambda r: abs(float(r['eta'])) < 0 and float(r['pt']) >= 2)
plot(eb, [-0.15] + [0.05 + 0.1 * i for i in range(24)] + [2.55], 'truth muon |eta|',
     [-0.15, 0.0, 0.4, 0.83, 1.24, 1.6, 2.0, 2.4, 2.55], ['under\n(<0)', '0', '0.4', '0.83', '1.24', '1.6', '2.0', '2.4', 'over\n(>=2.4)'],
     'truth pT >= 2 GeV, all |eta|', 'eff_vs_abseta.png', 'eff_vs_abseta.csv', (-0.3, 2.7))
# vs pT per region: underflow < 2, then the table bins, overflow > 10; x positions evenly spaced.
# Barrel: 2-3, 3-4, 4-5, 5-10 (A. Yagil 14 Dec 2026, "maybe add a bin of 3-4, 4-5 given the steepness"). Overlap, endcap: 2-3, 3-5, 5-10.
for reg in ['barrel', 'overlap', 'endcap']:
    if reg == 'barrel':
        bl = [('pt<2', 0, 2), ('2-3', 2, 3), ('3-4', 3, 4), ('4-5', 4, 5), ('5-10', 5, 10), ('>10', 10, 'inf')]
    else:
        bl = [('pt<2', 0, 2), ('2-3', 2, 3), ('3-5', 3, 5), ('5-10', 5, 10), ('>10', 10, 'inf')]
    pbins = [(pb, lo, hi, (lambda pb, reg: lambda r: r['region'] == reg and inbin(r, pb))(pb, reg)) for pb, lo, hi in bl]
    lim = {'barrel': '|eta| < 0.83', 'overlap': '0.83 <= |eta| < 1.24', 'endcap': '1.24 <= |eta| < 2.4'}[reg]
    nb = len(bl)
    plot(pbins, list(range(nb)), 'truth muon pT [GeV]', list(range(nb)),
         ['under\n(<2)'] + [b[0] for b in bl[1:-1]] + ['over\n(>10)'],
         '%s %s, all pT' % (reg, lim), 'eff_vs_pt_%s.png' % reg, 'eff_vs_pt_%s.csv' % reg, (-0.6, nb - 0.4))

# 3. fakes per event, by region (tk |eta|) and L1 pT bin, (a) vs (b), 68% bootstrap over events; paired lists
fk = {}   # (coll) -> list of fake rows with key
perev = collections.defaultdict(lambda: collections.Counter())   # (coll, reg, lbin) -> Counter over events
fakerows = []
for c in ['stored', 'a', 'b']:
    keys = set()
    for ev in events:
        for t in tk.get(ev + (c,), []):
            te, tp = float(t['eta']), float(t['phi'])
            if any(dr(te, tp, float(g['eta']), float(g['phi'])) < DR_CONE for g in gen.get(ev, [])):
                continue
            reg, lb = region(abs(te)), lbin(float(t['pt']))
            for k in [(reg, lb), (reg, 'all'), ('all', lb), ('all', 'all'), (reg, 'pt>=2'), ('all', 'pt>=2')]:
                if k[1] == 'pt>=2' and lb == 'pt<2':
                    continue
                perev[(c,) + k][ev] += 1
            key = (ev[0], ev[1], t['hwPt'], t['hwEta'], t['hwPhi'])
            keys.add(key)
            if c in ('a', 'b'):
                fakerows.append((c, key, t, reg, lb))
    fk[c] = keys
P('stored == a for the fake set:', fk['stored'] == fk['a'])
rng = random.Random(12345); NB = 2000
boot_idx = [[rng.randrange(len(events)) for _ in events] for _ in range(NB)]
def q(v, p):
    v = sorted(v); return v[min(len(v) - 1, max(0, int(round(p * (len(v) - 1)))))]
with open('%s/fakes_per_event.csv' % outdir, 'w') as f:
    w = csv.writer(f)
    w.writerow(['sample', 'tk_region', 'l1_pt_bin', 'n_events', 'n_fake_a', 'per_event_a', 'boot68_lo_a', 'boot68_hi_a',
                'n_fake_b', 'per_event_b', 'boot68_lo_b', 'boot68_hi_b', 'diff_b_minus_a', 'boot68_lo_diff', 'boot68_hi_diff',
                'common', 'only_a', 'only_b'])
    P('FAKES per event (tk muon with no truth muon within dR < %g), region by tk |eta|, 68%% bootstrap over events' % DR_CONE)
    for reg in ['all'] + REGS:
        for lb in ['all', 'pt>=2'] + LBINS:
            ca, cb = perev[('a', reg, lb)], perev[('b', reg, lb)]
            va = [ca[e] for e in events]; vb = [cb[e] for e in events]
            na, nb = sum(va), sum(vb); N = len(events)
            ba, bb, bd = [], [], []
            for idx in boot_idx:
                sa = sum(va[i] for i in idx) / N; sb = sum(vb[i] for i in idx) / N
                ba.append(sa); bb.append(sb); bd.append(sb - sa)
            sel = lambda x: (reg == 'all' or x[3] == reg) and (lb == 'all' or x[4] == lb or (lb == 'pt>=2' and x[4] != 'pt<2'))
            ka = set(x[1] for x in fakerows if x[0] == 'a' and sel(x)); kb = set(x[1] for x in fakerows if x[0] == 'b' and sel(x))
            com, oa, ob = len(ka & kb), len(ka - kb), len(kb - ka)
            w.writerow([label, reg, lb, N, na, '%.3f' % (na / N), '%.3f' % q(ba, 0.16), '%.3f' % q(ba, 0.84),
                        nb, '%.3f' % (nb / N), '%.3f' % q(bb, 0.16), '%.3f' % q(bb, 0.84),
                        '%.3f' % ((nb - na) / N), '%.3f' % q(bd, 0.16), '%.3f' % q(bd, 0.84), com, oa, ob])
            P('  %-8s %-6s a %4d %.3f [%.3f, %.3f]  b %4d %.3f [%.3f, %.3f]  b-a %.3f [%.3f, %.3f]  common %d only a %d only b %d' %
              (reg, lb, na, na / N, q(ba, .16), q(ba, .84), nb, nb / N, q(bb, .16), q(bb, .84), (nb - na) / N, q(bd, .16), q(bd, .84), com, oa, ob))
# paired list of fakes: one row per fake tk muon (identity key), in a, in b
with open('%s/fakes_paired.csv' % outdir, 'w') as f:
    w = csv.writer(f)
    w.writerow(['file', 'evt', 'hwPt', 'hwEta', 'hwPhi', 'in_a', 'in_b', 'pt', 'eta', 'phi', 'tk_region', 'l1_pt_bin',
                'nStations_a', 'stub_types_a', 'nStations_b', 'stub_types_b'])
    byk = collections.defaultdict(dict)
    for c, key, t, reg, lb in fakerows:
        byk[key][c] = (t, reg, lb)
    for key in sorted(byk, key=lambda k: (k[0], int(k[1]), int(k[3]), int(k[4]))):
        d = byk[key]; t, reg, lb = d.get('a', d.get('b'))
        w.writerow(list(key) + [int('a' in d), int('b' in d), t['pt'], t['eta'], t['phi'], reg, lb,
                                d['a'][0]['nStations'] if 'a' in d else '', d['a'][0]['stub_types'] if 'a' in d else '',
                                d['b'][0]['nStations'] if 'b' in d else '', d['b'][0]['stub_types'] if 'b' in d else ''])
for c in ['a', 'b']:
    cnt = collections.Counter((x[3], 'with barrel stub' if '1' in x[2]['stub_types'] else 'no barrel stub') for x in fakerows if x[0] == c)
    P('  fakes in', c, 'by region and barrel stub:', dict(sorted(cnt.items())))
P('events at the GMT cap of 12 tk muons:', {c: sum(1 for ev in events if len(tk.get(ev + (c,), [])) >= 12) for c in ['stored', 'a', 'b']})
P('wrote', outdir)
