# l1-barrel-stub-test: validation of the rerun (a) against the stored L1 tracker muons, and (a) vs (b) efficiency and fakes.
# Input: the csv files of dump.py for one sample. Output in <outdir>: validation.txt, eff_regions.csv, eff_vs_abseta.csv,
# fakes.csv, per_truth.csv, eff_vs_abseta.png, summary.txt (= stdout).
# Definitions
#  truth muon: generator muon, status 1, |pdgId| 13 (genParticles). Region by truth |eta|: barrel < 0.83, overlap 0.83-1.24,
#              endcap 1.24-2.4; |eta| >= 2.4 kept as "outside" (overflow).
#  found: at least one L1 tracker muon of the collection with dR(tk muon eta/phi, truth eta/phi at the vertex) < DR_CONE (0.025 since 14 Dec 2026).
#  fake: an L1 tracker muon with no truth muon (any |eta|) within dR < DR_CONE. Duplicate: a second or later tk muon within DR_CONE
#        of a truth muon already matched by another tk muon (counted separately, not as fake).
#  intervals: 68.27% Clopper-Pearson (ROOT TEfficiency::ClopperPearson).
#  Changed 14 Dec 2026: match cone DR_CONE = 0.025 (was 0.02) for found and for fakes; charge of the matched tk muon
#  (column charge = phCharge from dump.py) compared with the truth charge (= -sign(pdgId)); plot names "released L1" (a)
#  and "fixed L1" (b), k/n printed for every bin with n < 10. Outputs made with 0.02 are in <outdir>/earlier/dr0p02/.
#  Charge: for each found truth muon, the tk muon with the smallest dR inside the cone is "the matched" one.
# usage: python3 analyze.py <dumpdir> <tag> <outdir> <sample label>
import sys, csv, math, collections, os
import ROOT
ddir, tag, outdir, label = sys.argv[1:5]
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
out = open('%s/summary.txt' % outdir, 'w')
def P(*a):
    s = ' '.join(str(x) for x in a); print(s); out.write(s + '\n')

tk = collections.defaultdict(list)
for r in csv.DictReader(open('%s/%s_tkmu.csv' % (ddir, tag))):
    tk[(r['evt'], r['coll'])].append(r)
gen = collections.defaultdict(list)
for r in csv.DictReader(open('%s/%s_gen.csv' % (ddir, tag))):
    gen[r['evt']].append(r)
stubs = collections.defaultdict(list)
for r in csv.DictReader(open('%s/%s_stubs.csv' % (ddir, tag))):
    stubs[(r['evt'], r['coll'])].append(r)
events = sorted(set(k[0] for k in stubs) | set(gen), key=int)
P('sample', label, 'tag', tag, 'events', len(events))

# 1. validation: stored vs a, every column, per event and in order
val = open('%s/validation.txt' % outdir, 'w')
TKCOLS = ['pt', 'eta', 'phi', 'charge', 'hwPt', 'hwEta', 'hwPhi', 'hwQual', 'hwZ0', 'hwD0', 'nMatches', 'nStations', 'stub_layers', 'stub_types']
STCOLS = ['type', 'etaRegion', 'phiRegion', 'depth', 'tfLayer', 'bx', 'quality', 'etaQuality', 'coord1', 'coord2', 'eta1', 'eta2', 'id',
          'offline_coord1', 'offline_coord2', 'offline_eta1', 'offline_eta2']
def cmp(c1, c2, cols, store):
    ndiff_ev, n1, n2 = 0, 0, 0
    for ev in events:
        l1, l2 = store.get((ev, c1), []), store.get((ev, c2), [])
        n1 += len(l1); n2 += len(l2)
        same = len(l1) == len(l2) and all(all(x[c] == y[c] for c in cols) for x, y in zip(l1, l2))
        if not same:
            ndiff_ev += 1
            val.write('DIFF %s vs %s evt %s: %d vs %d objects\n' % (c1, c2, ev, len(l1), len(l2)))
    return n1, n2, ndiff_ev
for c1, c2, cols, store, name in [('stored', 'a', TKCOLS, tk, 'tracker muons'),
                                  ('stored_tps', 'a_tps', STCOLS, stubs, 'tps stubs'),
                                  ('stored_kmtf', 'a_kmtf', STCOLS, stubs, 'kmtf stubs'),
                                  ('stored_kmtf', 'b_kmtf', STCOLS, stubs, 'kmtf stubs (b)')]:
    n1, n2, nd = cmp(c1, c2, cols, store)
    s = 'VALIDATION %s: %s %d objects, %s %d objects, events differing %d of %d (all columns: %s)' % (name, c1, n1, c2, n2, nd, len(events), ','.join(cols))
    P(s); val.write(s + '\n')
# what (b) changes in the tps stubs
nb, nch, chcols = 0, 0, collections.Counter()
for ev in events:
    la, lb = stubs.get((ev, 'a_tps'), []), stubs.get((ev, 'b_tps'), [])
    assert len(la) == len(lb)
    for x, y in zip(la, lb):
        d = [c for c in STCOLS if x[c] != y[c]]
        if d:
            nch += 1; chcols[(x['type'], tuple(d))] += 1
P('b vs a tps stubs: %d stubs differ; (stub type, columns) %s' % (nch, dict(chcols)))
P('stub type of tps stubs (a):', dict(collections.Counter(r['type'] for ev in events for r in stubs.get((ev, 'a_tps'), []))))

# 2. efficiency
pt_rows = []
for ev in events:
    for g in gen.get(ev, []):
        ge, gp = float(g['eta']), float(g['phi'])
        row = {'evt': ev, 'pdgId': g['pdgId'], 'pt': g['pt'], 'eta': g['eta'], 'phi': g['phi'], 'region': region(abs(ge)),
               'q_truth': -1 if int(g['pdgId']) > 0 else 1}
        for c in ['stored', 'a', 'b']:
            m = [t for t in tk.get((ev, c), []) if dr(float(t['eta']), float(t['phi']), ge, gp) < DR_CONE]
            row['found_' + c] = int(len(m) > 0)
            # charge of the matched tk muon (nearest in dR) vs truth charge -sign(pdgId); '' if not found
            if m:
                best = min(m, key=lambda t: dr(float(t['eta']), float(t['phi']), ge, gp))
                row['q_' + c] = int(best['charge'])
                row['qok_' + c] = int(int(best['charge']) == row['q_truth'])
            else:
                row['q_' + c] = ''; row['qok_' + c] = ''
            row['nmatch_' + c] = len(m)
            row['nst_' + c] = max([int(t['nStations']) for t in m], default=-1)
        pt_rows.append(row)
with open('%s/per_truth.csv' % outdir, 'w') as f:
    w = csv.DictWriter(f, fieldnames=list(pt_rows[0].keys())); w.writeheader(); w.writerows(pt_rows)
with open('%s/eff_regions.csv' % outdir, 'w') as f:
    w = csv.writer(f); w.writerow(['sample', 'region', 'coll', 'n_truth', 'n_found', 'eff', 'cp68_lo', 'cp68_hi'])
    P('EFFICIENCY (truth muon with an L1 tk muon within dR < %g), 68%% CP' % DR_CONE)
    for reg in ['barrel', 'overlap', 'endcap', 'outside']:
        rr = [r for r in pt_rows if r['region'] == reg]
        n = len(rr)
        for c in ['stored', 'a', 'b']:
            k = sum(r['found_' + c] for r in rr)
            lo, hi = cp(k, n)
            w.writerow([label, reg, c, n, k, '%.4f' % (k / n if n else float('nan')), '%.4f' % lo, '%.4f' % hi])
            P('  %-8s %-6s %3d / %3d = %.3f [%.3f, %.3f]' % (reg, c, k, n, k / n if n else float('nan'), lo, hi))
        both = sum(1 for r in rr if r['found_a'] and r['found_b']); only_a = sum(1 for r in rr if r['found_a'] and not r['found_b'])
        only_b = sum(1 for r in rr if r['found_b'] and not r['found_a'])
        P('  %-8s paired: both %d, only a %d, only b %d, neither %d' % (reg, both, only_a, only_b, n - both - only_a - only_b))
# stations of the matched tk muon
P('matched-tk-muon station count (best match) per region, a vs b:')
for reg in ['barrel', 'overlap', 'endcap']:
    for c in ['a', 'b']:
        P('  %-8s %s %s' % (reg, c, dict(sorted(collections.Counter(r['nst_' + c] for r in pt_rows if r['region'] == reg).items()))))

# 2b. charge of the matched tk muon vs truth charge, per region, found truth muons only
with open('%s/charge_regions.csv' % outdir, 'w') as f:
    w = csv.writer(f); w.writerow(['sample', 'region', 'coll', 'n_found', 'n_charge_right', 'frac', 'cp68_lo', 'cp68_hi', 'n_charge_wrong'])
    P('CHARGE of the matched (nearest) tk muon equal to the truth charge, found truth muons, 68% CP')
    for reg in ['barrel', 'overlap', 'endcap', 'outside', 'all']:
        rr = [r for r in pt_rows if reg == 'all' or r['region'] == reg]
        for c in ['stored', 'a', 'b']:
            fd = [r for r in rr if r['found_' + c]]; n = len(fd); k = sum(r['qok_' + c] for r in fd); lo, hi = cp(k, n)
            w.writerow([label, reg, c, n, k, '%.4f' % (k / n) if n else '', '%.4f' % lo if n else '', '%.4f' % hi if n else '', n - k])
            P('  %-8s %-6s right %3d / %3d  wrong %d' % (reg, c, k, n, n - k))

# 3. fakes per event
with open('%s/fakes.csv' % outdir, 'w') as f:
    w = csv.writer(f); w.writerow(['sample', 'coll', 'tk_region', 'pt_bin', 'n_events', 'n_tk', 'n_fake', 'fake_per_event', 'n_duplicate'])
    P('FAKES (tk muon with no truth muon within dR < %g) per event; duplicates separately' % DR_CONE)
    for c in ['stored', 'a', 'b']:
        cnt = collections.Counter()
        for ev in events:
            used = set()
            for t in tk.get((ev, c), []):
                te, tp = float(t['eta']), float(t['phi'])
                reg = region(abs(te)); pb = 'pt>5' if float(t['pt']) > 5 else 'pt<=5'
                best = None
                for i, g in enumerate(gen.get(ev, [])):
                    if dr(te, tp, float(g['eta']), float(g['phi'])) < DR_CONE:
                        best = i
                for key in [(reg, pb), (reg, 'all'), ('all', pb), ('all', 'all')]:
                    cnt[key + ('tk',)] += 1
                    if best is None:
                        cnt[key + ('fake',)] += 1
                    elif best in used:
                        cnt[key + ('dup',)] += 1
                if best is not None:
                    used.add(best)
        for reg in ['all', 'barrel', 'overlap', 'endcap', 'outside']:
            for pb in ['all', 'pt>5', 'pt<=5']:
                nt, nf, nd = cnt[(reg, pb, 'tk')], cnt[(reg, pb, 'fake')], cnt[(reg, pb, 'dup')]
                w.writerow([label, c, reg, pb, len(events), nt, nf, '%.3f' % (nf / len(events)), nd])
                if pb == 'all' or reg == 'all':
                    P('  %-6s %-8s %-6s tk %4d  fake %4d (%.2f / event)  duplicates %d' % (c, reg, pb, nt, nf, nf / len(events), nd))
    ncap = {c: sum(1 for ev in events if len(tk.get((ev, c), [])) >= 12) for c in ['stored', 'a', 'b']}
    P('events at the GMT cap of 12 tk muons:', ncap)

# 4. efficiency vs |eta| plot, 0.1 bins 0-2.4, underflow (|eta| < 0, empty by construction) and overflow (|eta| >= 2.4)
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
edges = [round(0.1 * i, 1) for i in range(25)]
def ibin(ae):
    if ae < 0: return 'under'
    if ae >= 2.4: return 'over'
    return min(int(ae / 0.1), 23)
with open('%s/eff_vs_abseta.csv' % outdir, 'w') as f:
    w = csv.writer(f); w.writerow(['sample', 'bin', 'abseta_lo', 'abseta_hi', 'coll', 'n_truth', 'n_found', 'eff', 'cp68_lo', 'cp68_hi'])
    fig, ax = plt.subplots(figsize=(10, 5.5))
    colors = {'a': '#1f6fb4', 'b': '#d9541e'}
    names = {'a': 'released L1', 'b': 'fixed L1'}
    for j, c in enumerate(['a', 'b']):
        xs, ys, el, eh = [], [], [], []
        bins = ['under'] + list(range(24)) + ['over']
        for b in bins:
            rr = [r for r in pt_rows if ibin(abs(float(r['eta']))) == b]
            n = len(rr); k = sum(r['found_' + c] for r in rr)
            lo, hi = cp(k, n)
            if b == 'under': x, a_lo, a_hi = -0.15, '-inf', 0.0
            elif b == 'over': x, a_lo, a_hi = 2.55, 2.4, 'inf'
            else: x, a_lo, a_hi = edges[b] + 0.05, edges[b], edges[b + 1]
            w.writerow([label, b, a_lo, a_hi, c, n, k, '%.4f' % (k / n) if n else '', '%.4f' % lo if n else '', '%.4f' % hi if n else ''])
            dx = -0.012 if c == 'a' else 0.012
            if n:
                xs.append(x + dx); ys.append(k / n); el.append(k / n - lo); eh.append(hi - k / n)
            elif b not in ('under', 'over') and c == 'a':
                ax.annotate('no\ntruth', (x, 0.03), ha='center', fontsize=7, color='k')
            if b in ('under', 'over') or n < 10:
                ax.annotate('%d/%d' % (k, n), (x, 1.10 - 0.06 * j), ha='center', fontsize=7, color=colors[c])
        ax.errorbar(xs, ys, yerr=[el, eh], fmt='o', ms=4, color=colors[c], label=names[c], capsize=2)
    for v in (0.83, 1.24):
        ax.axvline(v, color='k', ls=':', lw=0.8)
    ax.axvline(0.0, color='k', lw=0.6); ax.axvline(2.4, color='k', lw=0.6)
    ax.set_xticks([-0.15] + [0.0, 0.4, 0.83, 1.24, 1.6, 2.0, 2.4] + [2.55])
    ax.set_xticklabels(['under\n(<0)', '0', '0.4', '0.83', '1.24', '1.6', '2.0', '2.4', 'over\n(>=2.4)'])
    ax.set_xlim(-0.3, 2.7); ax.set_ylim(0, 1.18)
    ax.set_xlabel('truth muon |eta|'); ax.set_ylabel('fraction with an L1 tracker muon within dR < %g' % DR_CONE)
    ax.set_title('%s, CMSSW_20_1_0_pre5 PU200 D128, %d events. Truth muons (status 1), all pT.\n'
                 'L1 tracker muon (GMT rerun) within dR < %g of truth direction. 68%% CP intervals. k/n in series colour for under/overflow and n < 10. NOT CHECKED'
                 % (label, len(events), DR_CONE), fontsize=8.5)
    ax.legend(loc='upper left', bbox_to_anchor=(1.005, 1.0), fontsize=8.5)  # outside the axes, clear of points and k/n counts
    fig.tight_layout(); fig.savefig('%s/eff_vs_abseta.png' % outdir, dpi=120)
P('wrote', outdir)
