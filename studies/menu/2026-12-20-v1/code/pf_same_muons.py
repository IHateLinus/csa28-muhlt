"""PF muon tests on the same generator muons: matched in hltPhase2L3Muons and muhltGlobalMuons (pfprobe_table.py csv), barrel |eta| < 1.2,
endcap 1.2 to 2.4. With a second csv (an earlier muhltGlobalMuons version on the same events), its PF muon count on the same muons too.
usage: python3 pf_same_muons.py <muons csv> [<earlier muons csv>]"""
import sys, csv
def load(p):
    d = {}
    for r in csv.DictReader(open(p)): d.setdefault((r['run'], r['lumi'], r['event'], r['genPt'], r['genEta']), {})[r['coll']] = r
    return d
d = load(sys.argv[1]); e = load(sys.argv[2]) if len(sys.argv) > 2 else None
for reg, sel in [('barrel', lambda eta: abs(eta) < 1.2), ('endcap', lambda eta: abs(eta) >= 1.2)]:
    ks = [k for k, v in d.items() if sel(float(k[4])) and v.get('hltPhase2L3Muons', {}).get('matched') == '1' and v.get('muhltGlobalMuons', {}).get('matched') == '1']
    if e is not None: ks = [k for k in ks if e.get(k, {}).get('muhltGlobalMuons', {}).get('matched') == '1']
    n = len(ks)
    c = lambda coll, f, src=d: sum(src[k][coll][f] == '1' for k in ks)
    rel, our = c('hltPhase2L3Muons', 'isMuon'), c('muhltGlobalMuons', 'isMuon')
    ro = sum(d[k]['hltPhase2L3Muons']['isMuon'] == '1' and d[k]['muhltGlobalMuons']['isMuon'] != '1' for k in ks)
    mo = sum(d[k]['hltPhase2L3Muons']['isMuon'] != '1' and d[k]['muhltGlobalMuons']['isMuon'] == '1' for k in ks)
    rl, ml = c('hltPhase2L3Muons', 'isLoose'), c('muhltGlobalMuons', 'isLoose')
    p = lambda x: f'{x} ({100 * x / n:.1f}%)' if n else str(x)
    line = f'{reg}: N {n} | release PF muon {p(rel)} | muhlt PF muon {p(our)} | release only {ro} | muhlt only {mo} | release PF loose {p(rl)} | muhlt PF loose {p(ml)}'
    if e is not None: line += f' | earlier muhlt PF muon {p(c("muhltGlobalMuons", "isMuon", e))}'
    two = sum(d[k]['muhltGlobalMuons']['isMuon'] != '1' and d[k]['muhltGlobalMuons']['nMatchesArb'] == '2' for k in ks)
    tworel = sum(d[k]['hltPhase2L3Muons']['isMuon'] != '1' and d[k]['hltPhase2L3Muons']['nMatchesArb'] == '2' for k in ks)
    print(line + f' | failures with 2 chambers release {tworel} muhlt {two}')
