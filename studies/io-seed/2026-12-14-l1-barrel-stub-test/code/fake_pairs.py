# l1-barrel-stub-test: which fake tracker muons (no truth muon within dR < DR_CONE) are common to (a) and (b), only in (a), only in (b),
# split by tk muon region (|eta| from hwEta * LSBeta, LSBeta = 2pi/8192). Also: fakes in (a) that carry a barrel stub (stub type 1).
# A tk muon is identified by (event, hwPt, hwEta, hwPhi). usage: python3 fake_pairs.py <dumpdir> <tag>
import sys, csv, collections, math
# Match cone. A. Yagil, 14 Dec 2026 about 16:24 PT, "Dr<0.025 cone." (was 0.02). Old output: out/earlier/dr0p02/fake_pairs.txt.
DR_CONE = 0.025
d, tag = sys.argv[1], sys.argv[2]
def rem(x): return (x + math.pi) % (2 * math.pi) - math.pi
tk = list(csv.DictReader(open('%s/%s_tkmu.csv' % (d, tag))))
gen = collections.defaultdict(list)
for g in csv.DictReader(open('%s/%s_gen.csv' % (d, tag))):
    gen[g['evt']].append(g)
def matched(t):
    return any(math.hypot(float(t['eta']) - float(g['eta']), rem(float(t['phi']) - float(g['phi']))) < DR_CONE for g in gen[t['evt']])
LSB = 2 * math.pi / 8192
def reg(hweta):
    a = abs(int(hweta)) * LSB
    return 'barrel' if a < 0.83 else ('overlap' if a < 1.24 else ('endcap' if a < 2.4 else 'outside'))
F = {c: set((t['evt'], t['hwPt'], t['hwEta'], t['hwPhi']) for t in tk if t['coll'] == c and not matched(t)) for c in 'ab'}
print(tag, 'fakes a', len(F['a']), 'b', len(F['b']), 'common', len(F['a'] & F['b']))
print('  only in a, by region', dict(collections.Counter(reg(x[2]) for x in F['a'] - F['b'])))
print('  only in b, by region', dict(collections.Counter(reg(x[2]) for x in F['b'] - F['a'])))
for c in 'ab':
    cnt = collections.Counter((reg(t['hwEta']), 'with barrel stub' if '1' in t['stub_types'] else 'no barrel stub')
                              for t in tk if t['coll'] == c and not matched(t))
    print('  fakes in', c, 'by region and barrel stub:', dict(sorted(cnt.items())))
