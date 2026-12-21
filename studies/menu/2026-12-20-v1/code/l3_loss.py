"""Loss of good muons in MuhltPromptMuons (21 Dec 2026, his "agree. need more stats for this fix."). NOT CHECKED.
Input: the 50 ZMM/W PU200 signal files rerun with rho on (menu-v1-v3rho/depthiso-sig-rho-ebc5137, fixL1=1: the fixed L1 for both release and ours,
all events kept). Denominator: status-1 prompt generator muons (isPromptFinalState) with pT > 20 GeV and |eta| < 2.4.
Found by: L1 = an L1 tracker muon (muhltTkMuonsGmtFix) within dR < 0.1; release = hltPhase2L3Muons within dR < 0.05; ours = muhltL3Muons (reco::Muon)
within dR < 0.05. Counts by |eta| region and pT bin, 68% Clopper-Pearson intervals. Writes per generator muon to ../out/l3_loss_muons.csv.
usage: l3_loss.py > ../out/l3_loss.txt"""
import glob, math
from DataFormats.FWLite import Events, Handle
from scipy.stats import beta

O = '/ceph/users/yagil/muhlt/menu-v1-v3rho/depthiso-sig-rho-ebc5137'
hg, hl, hr, ho = (Handle('std::vector<reco::io_v1::GenParticle>'), Handle('std::vector<l1t::io_v1::TrackerMuon>'),
                  Handle('std::vector<reco::io_v1::Muon>'), Handle('std::vector<reco::io_v1::Muon>'))
ETA = [(0, 0.9, 'barrel 0-0.9'), (0.9, 1.2, 'overlap 0.9-1.2'), (1.2, 1.6, 'endcap 1.2-1.6'), (1.6, 2.4, 'endcap 1.6-2.4')]
PT = [(20, 30), (30, 45), (45, 60), (60, 1e9)]


def dr(a, b, c, d):
    dp = abs(b - d); dp = 2 * math.pi - dp if dp > math.pi else dp
    return math.hypot(a - c, dp)


def near(g, coll, cut):
    return min([dr(g.eta(), g.phi(), o.eta(), o.phi()) for o in coll] or [9.]) < cut


def ci(k, n):
    lo = beta.ppf(0.16, k, n - k + 1) if k > 0 else 0.; hi = beta.ppf(0.84, k + 1, n - k) if k < n else 1.
    return f'{k:5d} of {n:5d} {100 * k / n:5.1f}% [{100 * lo:5.1f}, {100 * hi:5.1f}]' if n else '    -'


rows = []; absent = {'L1': 0, 'release': 0, 'ours': 0}; nev = 0


def get(e, label, h, key):
    # FIXME: a product is absent when its path did not run in the event (no L1 seed). Counted as nothing found, and the events are counted.
    if e.getByLabel(label, h) and h.isValid():
        return list(h.product())
    absent[key] += 1
    return []
for f in sorted(glob.glob(f'{O}/RelVal*/*/out.root')):
    smp = f.split('/')[-3]
    for e in Events(f):
        e.getByLabel('genParticles', hg); nev += 1
        l1 = get(e, 'muhltTkMuonsGmtFix', hl, 'L1'); rel = get(e, 'hltPhase2L3Muons', hr, 'release'); our = get(e, 'muhltL3Muons', ho, 'ours')
        for g in hg.product():
            if abs(g.pdgId()) == 13 and g.status() == 1 and g.isPromptFinalState() and g.pt() > 20 and abs(g.eta()) < 2.4:
                rows.append((smp, e.eventAuxiliary().event(), g.pt(), g.eta(), g.phi(), near(g, l1, 0.1), near(g, rel, 0.05), near(g, our, 0.05)))
with open('../out/l3_loss_muons.csv', 'w') as o:
    o.write('sample,event,pt,eta,phi,l1,release,ours\n')
    for r in rows:
        o.write(f'{r[0]},{r[1]},{r[2]:.5g},{r[3]:.5g},{r[4]:.5g},{int(r[5])},{int(r[6])},{int(r[7])}\n')
print(__doc__.split('usage')[0])
print(f'events {nev}, events with the product absent (path not run): {absent}; generator muons: {len(rows)}\n')
print('| |eta| region | generator muons | found by L1 | found by release L3 | found by ours | release finds, ours not (of release) | ours finds, release not |')
print('|---|---|---|---|---|---|---|')
for a, b, nm in ETA + [(0, 2.4, 'all')]:
    s = [r for r in rows if a <= abs(r[3]) < b]; n = len(s)
    rel = [r for r in s if r[6]]
    print(f'| {nm} | {n} | {ci(sum(r[5] for r in s), n)} | {ci(len(rel), n)} | {ci(sum(r[7] for r in s), n)} | {ci(sum(1 for r in rel if not r[7]), len(rel))} | {sum(1 for r in s if r[7] and not r[6])} |')
print('\nRelease finds, ours not, as a share of muons the release finds, by pT (GeV) and |eta| region')
print('| pT | ' + ' | '.join(nm for _, _, nm in ETA) + ' |\n|---|' + '---|' * len(ETA))
for p0, p1 in PT:
    cells = []
    for a, b, _ in ETA:
        rel = [r for r in rows if a <= abs(r[3]) < b and p0 <= r[2] < p1 and r[6]]
        cells.append(ci(sum(1 for r in rel if not r[7]), len(rel)))
    print(f'| {p0}-{"" if p1 > 1e8 else p1} | ' + ' | '.join(cells) + ' |')
