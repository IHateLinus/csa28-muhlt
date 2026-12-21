"""Nearest HLT general track to each prompt generator muon (pT > 20, |eta| < 2.4) in the 24 diagnostic events (21 Dec 2026, his "why is 0.02 so
far? show me the plot. also, break the match to dEta and dPhi"). NOT CHECKED. dEta = track eta - gen eta, dPhi = track phi - gen phi, both at the
point of closest approach (no propagation). Groups: the lost muons whose first failing step is "no general track within dR 0.01" (out/diag_lost.txt)
and every other generator muon of these events. Zero or below 1e-5 is drawn at 1e-5 (marked). Writes ../out/nearest_track.png and .csv."""
import csv, math, re
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from DataFormats.FWLite import Events, Handle

D = '/ceph/users/yagil/muhlt/menu-v1-v3rho/diag-lost-muons-1fa6cd3/out.root'
txt = open('../out/diag_lost.txt').read()
notrk = set()
for blk in txt.split('\n== ')[1:]:
    m = re.match(r'(\S+) event (\d+): gen pT ([\d.]+) eta ([-+\d.]+)', blk)
    if m and 'cause: no general track' in blk:
        notrk.add((int(m.group(2)), round(float(m.group(4)), 2)))
hg, ht = Handle('std::vector<reco::io_v1::GenParticle>'), Handle('std::vector<reco::io_v1::Track>')
rows = []
for e in Events(D):
    ev = e.eventAuxiliary().event(); e.getByLabel('genParticles', hg); e.getByLabel('hltGeneralTracks', ht); trk = list(ht.product())
    for g in hg.product():
        if not (abs(g.pdgId()) == 13 and g.status() == 1 and g.isPromptFinalState() and g.pt() > 20 and abs(g.eta()) < 2.4):
            continue
        best = None
        for t in trk:
            de = t.eta() - g.eta(); dp = (t.phi() - g.phi() + math.pi) % (2 * math.pi) - math.pi; d = math.hypot(de, dp)
            if best is None or d < best[0]:
                best = (d, de, dp, t.pt())
        rows.append((ev, g.pt(), g.eta(), (ev, round(g.eta(), 2)) in notrk) + best)
with open('../out/nearest_track.csv', 'w') as o:
    o.write('event,gen_pt,gen_eta,lost_no_track,dR,dEta,dPhi,track_pt\n')
    for r in rows:
        o.write(','.join(str(x) if not isinstance(x, float) else f'{x:.6g}' for x in r) + '\n')
lost = [r for r in rows if r[3]]; other = [r for r in rows if not r[3]]
print(f'generator muons {len(rows)}, lost with no track {len(lost)} (expected 12), others {len(other)}')
for nm, s in (('lost, no track', lost), ('others', other)):
    print(nm, 'dR min/median/max', *[f'{x:.4g}' for x in (min(r[4] for r in s), sorted(r[4] for r in s)[len(s) // 2], max(r[4] for r in s))],
          '| nearest track pT range', f'{min(r[7] for r in s):.1f}-{max(r[7] for r in s):.1f}')

FL = 1e-5
plt.rcParams.update({'font.size': 26})
fig, ax = plt.subplots(figsize=(16, 11), dpi=120)
for s, col, mk, lab in ((other, '#257de0', 'o', f'other generator muons ({len(other)}),\nnearest track pT {min(r[7] for r in other):.0f}-{max(r[7] for r in other):.0f} GeV'), (lost, '#f47230', 's', f'lost, no general track ({len(lost)}),\nnearest track pT {min(r[7] for r in lost):.1f}-{max(r[7] for r in lost):.1f} GeV')):
    x = [max(abs(r[5]), FL) for r in s]; y = [max(abs(r[6]), FL) for r in s]
    ax.scatter(x, y, s=160, c=col, marker=mk, edgecolors='white', linewidths=2, label=lab, zorder=3)
ax.set_xscale('log'); ax.set_yscale('log'); ax.set_xlim(5e-6, 1); ax.set_ylim(5e-6, 1)
ax.axvline(FL, color='grey', lw=1, ls=':'); ax.axhline(FL, color='grey', lw=1, ls=':')
th = [i / 100 * math.pi / 2 for i in range(101)]
ax.plot([0.01 * math.cos(t) for t in th], [0.01 * math.sin(t) for t in th], color='grey', lw=2, ls='--', label='dR = 0.01')
ax.set_xlabel('|dEta| to the nearest general track'); ax.set_ylabel('|dPhi| to the nearest general track')
ax.set_title('ZMM and W PU200, the 24 events with a lost muon\ngenerator muons pT > 20 GeV, |eta| < 2.4, values below 1e-5 on the dotted lines', fontsize=24)
ax.legend(loc='upper left', fontsize=24, framealpha=0.9); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig('../out/nearest_track.png')
# text size check: at least 24 px when the 1920 px wide figure is shown
w = fig.get_size_inches()[0] * fig.dpi
for t in fig.findobj(matplotlib.text.Text):
    if t.get_text() and t.get_fontsize() * fig.dpi / 72 * 1920 / w < 24:
        raise SystemExit(f'text too small: {t.get_text()[:30]} {t.get_fontsize()}')
print('plot ok')
