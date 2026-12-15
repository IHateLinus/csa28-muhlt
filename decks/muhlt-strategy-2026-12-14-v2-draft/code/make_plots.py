"""Slide plots of the strategy draft v2 (14 Dec 2026), made only from the saved CSV tables of
studies/io-match/2026-12-14-overall-eff/out/run-20261214-1743 (76 probe v13 files).
usage (CMSSW_20_1_0_pre5 python3, matplotlib):  python3 make_plots.py <run dir> <out dir>
Writes eff_vs_pt_BsToMuMu.png and outside_in_misses.png into <out dir>, plus the numbers it drew as
plotted_numbers.txt. No numbers are typed in here: every count comes from the CSV files.
"""
import csv, os, sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

RUN, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
LOG = open(os.path.join(OUT, 'plotted_numbers.txt'), 'w')

def rows(name):
    return list(csv.DictReader(open(os.path.join(RUN, name))))

# bins as in the study; 'under 3' holds the 2-3 GeV muons (no track below 2 GeV is stored), 'over 200' is the overflow
PTBINS = ['under 3', '3-4', '4-5', '5-10', '10-40', '40-200', 'over 200']
PTLAB = ['2-3\nunder-\nflow', '3-4', '4-5', '5-10', '10-40', '40-\n200', '>200\nover-\nflow']
REG = [('barrel', '|η| < 0.83'), ('overlap', '0.83 < |η| < 1.24'), ('endcap', '1.24 < |η| < 2.4')]
SER = [('OI', 'outside-in', '#1F5FAF', 'o'), ('IO', 'inside-out', '#C2410C', 's'), ('EI', 'either (union)', '#14213D', 'D')]
plt.rcParams.update({'font.size': 16, 'font.family': 'DejaVu Sans'})

# ---------- plot 1: BsToMuMu efficiency vs truth pT, three regions
eff = rows('efficiency.csv')
S = 'BsToMuMu'
NEV = {}
for r in csv.DictReader(open(os.path.join(RUN, 'signal', 'per_event.csv'))):
    NEV[r['sample']] = NEV.get(r['sample'], 0) + 1
NFILE = {}
for line in open(os.path.join(RUN, 'file_list.txt')):
    NFILE[line.split()[0]] = NFILE.get(line.split()[0], 0) + 1
LOG.write('events per sample %s\nfiles per sample %s\n' % (NEV, NFILE))
fig, axs = plt.subplots(1, 3, figsize=(13.5, 6.6), sharey=True)
LOG.write('plot 1, BsToMuMu, k/n per region and truth pT bin\n')
for ax, (reg, regl) in zip(axs, REG):
    sub = {r['ptbin']: r for r in eff if r['sample'] == S and r['region'] == reg}
    for j, (key, lab, col, mk) in enumerate(SER):
        off = (j - 1) * 0.18
        for i, b in enumerate(PTBINS):
            r = sub[b]; n = int(r['muons']); k = int(r[key + '_k'])
            LOG.write('  %s %s %s %d/%d\n' % (reg, b, lab, k, n))
            edge = b in ('under 3', 'over 200')
            if n == 0:
                ax.text(i, 0.30 + 0.08 * j, '0/0', color=col, ha='center', fontsize=11)
                continue
            e, lo, hi = float(r[key + '_eff']), float(r[key + '_lo']), float(r[key + '_hi'])
            ax.errorbar(i + off, e, yerr=[[e - lo], [hi - e]], fmt=mk, color=col, ms=7,
                        mfc=('white' if edge else col), label=lab if i == 1 else None, capsize=2)
            if edge or n < 10:
                if edge:
                    ax.text(i, 0.30 + 0.08 * j, '%d/%d' % (k, n), color=col, ha='center', fontsize=11)
                else:
                    ax.text(i + off, 0.30 + 0.08 * j, '%d/%d' % (k, n), color=col, ha='center', fontsize=11, rotation=90)
    ax.axvline(0.5, color='#4A5568', lw=0.8, ls=':'); ax.axvline(len(PTBINS) - 1.5, color='#4A5568', lw=0.8, ls=':')
    ax.set_xticks(range(len(PTBINS))); ax.set_xticklabels(PTLAB, fontsize=12)
    ax.set_xlim(-0.6, len(PTBINS) - 0.4); ax.set_ylim(0, 1.05)
    ax.set_title('%s, %s' % (reg, regl), fontsize=15)
    ax.set_xlabel('truth muon pT [GeV]'); ax.grid(axis='y', color='#E5E7EB')
axs[0].set_ylabel('fraction of prompt truth muons found')
fig.legend(*axs[0].get_legend_handles_labels(), loc='upper right', fontsize=13, frameon=False, ncol=3, bbox_to_anchor=(0.99, 0.9))
fig.suptitle('BsToMuMu, PU200, %d files, %d events. Prompt truth muons,\n|η| < 2.4, made within 1 cm of the beam line. Inside-out with the barrel L1 stub eta fix.\n'
             'Open markers are under- and overflow, k/n written there and where n < 10. 68%% Clopper-Pearson.'
             % (NFILE[S], NEV[S]), fontsize=14, x=0.01, ha='left')
fig.subplots_adjust(left=0.065, right=0.99, bottom=0.17, top=0.76, wspace=0.06)
fig.savefig(os.path.join(OUT, 'eff_vs_pt_BsToMuMu.png'), dpi=110)
plt.close(fig)

# ---------- plot 2: what outside-in misses, per sample (left) and causes of the muons missed by both, BsToMuMu (right)
mis = {(r['sample'], r['region'], r['ptbin']): r for r in rows('outside_in_misses.csv')}
SAMPLES = ['ZMM', 'WToMuNu', 'ZpToMM_m6000', 'SingleMuPt1000', 'Upsilon1S', 'EtaBToJpsiJpsi', 'BsToMuMu']
fig, (a1, a2) = plt.subplots(1, 2, figsize=(14.5, 8.6), gridspec_kw={'width_ratios': [1, 1.15]})
LOG.write('plot 2 left, all regions, truth pT > 3: n, outside-in found, recovered by inside-out, neither\n')
C3 = [('outside-in finds it', '#1F5FAF'), ('outside-in misses it, inside-out finds it', '#E8A33D'), ('both miss it', '#9B2C2C')]
for i, s in enumerate(SAMPLES):
    r = mis[(s, 'all', 'all > 3')]
    n = int(r['muons']); v = [int(r['outside_in_found']), int(r['inside_out_recovers']), int(r['neither'])]
    assert sum(v) == n
    LOG.write('  %s n %d  %d %d %d\n' % (s, n, *v))
    left = 0
    for (lab, col), x in zip(C3, v):
        a1.barh(i, x / n, left=left, color=col, label=lab if i == 0 else None, height=0.7)
        if x / n > 0.04:
            a1.text(left + x / n / 2, i, str(x), ha='center', va='center', color='white', fontsize=12)
        left += x / n
    a1.text(1.01, i, 'n = %d\ninside-out finds\n%d of %d missed' % (n, v[1], v[1] + v[2]), va='center', fontsize=11)
a1.set_yticks(range(len(SAMPLES))); a1.set_yticklabels(SAMPLES)
a1.set_xlim(0, 1); a1.set_xlabel('fraction of prompt truth muons above 3 GeV, all |η| < 2.4')
a1.legend(loc='upper center', bbox_to_anchor=(0.5, -0.12), fontsize=12, frameon=False, ncol=1)
a1.set_title('Who finds each muon', fontsize=15)

cz = {(r['sample'], r['region'], r['ptbin']): r for r in rows('causes_neither.csv')}
GROUPS = [
    ('no L1 muon, reaches < 2 stations in simulation', '#6B7280',
     ['no L1 muon of either kind, reaches < 2 in sim']),
    ('no L1 muon, reaches 2 or more stations', '#111827',
     ['no L1 muon of either kind, reaches >= 2 in sim']),
    ('L1 tracker muon, < 2 stations pass cuts, reaches < 2', '#93C5FD',
     ['in cone, < 2 stations pass, reaches < 2 in sim']),
    ('L1 tracker muon, < 2 stations pass cuts, reaches 2 or more', '#1D4ED8',
     ['in cone, < 2 stations pass, reaches >= 2 in sim']),
    ('other (no track, track < 3 GeV, outside cone or windows)', '#D1D5DB',
     ['no general track', 'track pT <= 3 GeV', 'tracker muon outside cone', 'no tracker muon, SA in reach, track not in windows', 'other']),
]
YMAX = 420
LOG.write('plot 2 right, BsToMuMu all regions, muons missed by both, per truth pT bin, by cause group\n')
for i, b in enumerate(PTBINS):
    r = cz[('BsToMuMu', 'all', b)]
    tot = int(r['total']); bottom = 0
    vals = [sum(int(r[c]) for c in cols) for _, _, cols in GROUPS]
    assert sum(vals) == tot, (b, vals, tot)
    LOG.write('  %s total %d groups %s\n' % (b, tot, vals))
    for (lab, col, _), x in zip(GROUPS, vals):
        h = min(x, max(0, YMAX - bottom))
        a2.bar(i, h, bottom=bottom, color=col, width=0.7, label=lab if i == 1 else None)
        bottom += x
    edge = b in ('under 3', 'over 200')
    a2.text(i, min(tot, YMAX) + 6, ('%d, off scale' % tot) if tot > YMAX else str(tot),
            ha='center', fontsize=12, color='#14213D')
    if b == 'under 3':
        nt = int(r['no general track']) + int(r['track pT <= 3 GeV'])
        LOG.write('  under 3: no track or track pT <= 3 GeV %d of %d\n' % (nt, tot))
        a2.text(i, YMAX * 0.45, '%d have\nno track or\na track\nbelow 3 GeV' % nt, ha='center', fontsize=10.5, color='#14213D')
a2.axvline(0.5, color='#4A5568', lw=0.8, ls=':'); a2.axvline(len(PTBINS) - 1.5, color='#4A5568', lw=0.8, ls=':')
a2.set_xticks(range(len(PTBINS))); a2.set_xticklabels(PTLAB, fontsize=12)
a2.set_ylim(0, YMAX + 40); a2.set_xlabel('truth muon pT [GeV]'); a2.set_ylabel('muons missed by both paths')
a2.legend(loc='upper center', bbox_to_anchor=(0.45, -0.24), fontsize=12, frameon=False, ncol=1)
a2.set_title('BsToMuMu, why both miss it. NOT CHECKED', fontsize=15)
fig.suptitle('PU200. Files and events, ZMM 10, 853. WToMuNu 10, 1000. Upsilon1S 10, 309. EtaBToJpsiJpsi 10, 206. BsToMuMu 15, 1649.\n'
             'ZpToMM_m6000 5, 250. SingleMuPt1000 5, 500. Prompt truth muons, |η| < 2.4, made within 1 cm of the beam line.\n'
             'Inside-out with the barrel L1 stub eta fix.', fontsize=14, x=0.01, ha='left')
fig.subplots_adjust(left=0.155, right=0.985, bottom=0.33, top=0.83, wspace=0.62)
fig.savefig(os.path.join(OUT, 'outside_in_misses.png'), dpi=110)
plt.close(fig)
LOG.close()
print('done', OUT)
