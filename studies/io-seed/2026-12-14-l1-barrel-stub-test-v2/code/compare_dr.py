# 14 Dec 2026: side by side, match cone dR < 0.02 (outputs in earlier/dr0p02/) vs dR < 0.025 (current outputs), for the 4 samples
# of the l1 barrel stub test (v1 SingleMuPt100, SingleMuPt10; v2 BsToMuMu, MinBias). Reads only the saved csv of analyze.py / analyze_v2.py.
# Paired per truth muon from per_truth.csv (same rows in the same order): gained = found at 0.025 and not at 0.02, lost = the reverse.
# Efficiencies with 68% Clopper-Pearson (taken from the csv). Fakes: counts and per event (v2 also with the 68% bootstrap from the csv).
# usage: python3 compare_dr.py <v1 out dir> <v2 out dir>   (writes <v2 out dir>/compare_dr0p02_dr0p025.md)
import sys, csv, collections
v1, v2 = sys.argv[1], sys.argv[2]
out = open('%s/compare_dr0p02_dr0p025.md' % v2, 'w')
def P(s=''):
    print(s); out.write(s + '\n')
def rd(p): return list(csv.DictReader(open(p)))
COLL = {'a': 'released L1', 'b': 'fixed L1'}
def f(x, lo, hi): return '%s [%s, %s]' % (x, lo, hi) if x != '' else 'n/a'
def paired(old, new, keyf):
    assert len(old) == len(new)
    g, l = collections.Counter(), collections.Counter()
    for o, n in zip(old, new):
        assert (o['evt'], o['eta'], o['phi']) == (n['evt'], n['eta'], n['phi'])
        for c in 'ab':
            for k in keyf(n):
                if int(n['found_' + c]) and not int(o['found_' + c]): g[(k, c)] += 1
                if int(o['found_' + c]) and not int(n['found_' + c]): l[(k, c)] += 1
    return g, l
P('# Match cone dR < 0.02 (old) vs dR < 0.025 (new), 14 Dec 2026. NOT CHECKED')
P()
P('Efficiency = fraction of truth muons with an L1 tracker muon in the cone, 68% Clopper-Pearson. gained / lost = paired truth muons.')
P()
for s in ['SingleMuPt100', 'SingleMuPt10']:
    d = '%s/%s/ana' % (v1, s)
    eo = {(r['region'], r['coll']): r for r in rd(d + '/earlier/dr0p02/eff_regions.csv')}
    en = {(r['region'], r['coll']): r for r in rd(d + '/eff_regions.csv')}
    g, l = paired(rd(d + '/earlier/dr0p02/per_truth.csv'), rd(d + '/per_truth.csv'), lambda r: [r['region']])
    P('## %s, efficiency by truth region' % s); P()
    P('| region | L1 | n | old found | old frac [68% CP] | new found | new frac [68% CP] | gained | lost |'); P('|---|---|---|---|---|---|---|---|---|')
    for reg in ['barrel', 'overlap', 'endcap', 'outside']:
        for c in 'ab':
            o, n = eo[(reg, c)], en[(reg, c)]
            P('| %s | %s | %s | %s | %s | %s | %s | %d | %d |' % (reg, COLL[c], n['n_truth'], o['n_found'], f(o['eff'], o['cp68_lo'], o['cp68_hi']),
                                                         n['n_found'], f(n['eff'], n['cp68_lo'], n['cp68_hi']), g[(reg, c)], l[(reg, c)]))
    fo = {(r['coll'], r['tk_region'], r['pt_bin']): r for r in rd(d + '/earlier/dr0p02/fakes.csv')}
    fn = {(r['coll'], r['tk_region'], r['pt_bin']): r for r in rd(d + '/fakes.csv')}
    P(); P('## %s, fake L1 tracker muons (region by tk muon |eta|), %s events' % (s, fn[('a', 'all', 'all')]['n_events'])); P()
    P('| L1 | tk region | L1 pT | old fakes | old per event | new fakes | new per event | old duplicates | new duplicates |'); P('|---|---|---|---|---|---|---|---|---|')
    for c in 'ab':
        for reg in ['all', 'barrel', 'overlap', 'endcap', 'outside']:
            for pb in (['all', 'pt>5'] if reg == 'all' else ['all']):
                o, n = fo[(c, reg, pb)], fn[(c, reg, pb)]
                P('| %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (COLL[c], reg, pb, o['n_fake'], o['fake_per_event'], n['n_fake'], n['fake_per_event'],
                                                                o['n_duplicate'], n['n_duplicate']))
    P()
for s in ['BsToMuMu', 'MinBias']:
    d = '%s/%s' % (v2, s)
    eo = {(r['region'], r['truth_pt_bin']): r for r in rd(d + '/earlier/dr0p02/eff_region_ptbin.csv')}
    en = {(r['region'], r['truth_pt_bin']): r for r in rd(d + '/eff_region_ptbin.csv')}
    def keys(r):
        k = [(r['region'], r['ptbin']), (r['region'], 'all')]
        if r['ptbin'] != 'pt<2': k.append((r['region'], 'pt>=2'))
        if r['ptbin'] in ('3-4', '4-5'): k.append((r['region'], '3-5'))
        return k
    g, l = paired(rd(d + '/earlier/dr0p02/per_truth.csv'), rd(d + '/per_truth.csv'), keys)
    P('## %s, efficiency by truth region and truth pT [GeV] (200 events)' % s); P()
    P('3-4 and 4-5 are new bins (no old value). 3-5 is their sum, comparable with the old 3-5.'); P()
    P('| region | pT | L1 | n | old found | old frac [68% CP] | new found | new frac [68% CP] | gained | lost |'); P('|---|---|---|---|---|---|---|---|---|---|')
    for reg in ['barrel', 'overlap', 'endcap', 'outside']:
        for pb in ['pt<2', '2-3', '3-4', '4-5', '3-5', '5-10', '>10', 'pt>=2', 'all']:
            n = en.get((reg, pb)); o = eo.get((reg, pb))
            if n is None or n['n_truth'] == '0':
                continue
            for c in 'ab':
                oc = (o['found_' + c], f(o['eff_' + c], o['cp68_lo_' + c], o['cp68_hi_' + c])) if o else ('-', 'new bin')
                if o: assert o['n_truth'] == n['n_truth']
                P('| %s | %s | %s | %s | %s | %s | %s | %s | %d | %d |' % (reg, pb, COLL[c], n['n_truth'], oc[0], oc[1], n['found_' + c],
                   f(n['eff_' + c], n['cp68_lo_' + c], n['cp68_hi_' + c]), g[((reg, pb), c)], l[((reg, pb), c)]))
    fo = {(r['tk_region'], r['l1_pt_bin']): r for r in rd(d + '/earlier/dr0p02/fakes_per_event.csv')}
    fn = {(r['tk_region'], r['l1_pt_bin']): r for r in rd(d + '/fakes_per_event.csv')}
    P(); P('## %s, fake L1 tracker muons per event (region by tk muon |eta|, L1 pT), 68%% bootstrap over the 200 events' % s); P()
    P('| tk region | L1 pT | L1 | old fakes | old per event [68%] | new fakes | new per event [68%] | old fixed - released [68%] | new fixed - released [68%] |')
    P('|---|---|---|---|---|---|---|---|---|')
    for reg in ['all', 'barrel', 'overlap', 'endcap', 'outside']:
        for pb in ['all', '2-5', '5-10', '>10']:
            o, n = fo[(reg, pb)], fn[(reg, pb)]
            for c in 'ab':
                P('| %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (reg, pb, COLL[c], o['n_fake_' + c], f(o['per_event_' + c], o['boot68_lo_' + c], o['boot68_hi_' + c]),
                   n['n_fake_' + c], f(n['per_event_' + c], n['boot68_lo_' + c], n['boot68_hi_' + c]),
                   f(o['diff_b_minus_a'], o['boot68_lo_diff'], o['boot68_hi_diff']) if c == 'b' else '',
                   f(n['diff_b_minus_a'], n['boot68_lo_diff'], n['boot68_hi_diff']) if c == 'b' else ''))
    P()
