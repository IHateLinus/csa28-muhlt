"""Slide 2 of the strategy draft v3 (14 Dec 2026): efficiency versus truth pT for BsToMuMu with four series
(release, outside-in, inside-out, either), plus the numbers of the slide 2 table, made only from the saved CSV tables of
studies/io-match/2026-12-14-overall-eff-release-fakes/out/run-20261214-185144 (91 probe v13 files). NOT CHECKED.
usage (CMSSW_20_1_0_pre5 python3, matplotlib):  python3 make_slide2_v3.py <run dir> <out dir>
Writes eff_vs_pt_four_BsToMuMu.png, slide2_table.html (table rows pasted into the slide) and slide2_numbers.txt into <out dir>.
No numbers are typed in here: every count comes from the CSV files.
release = REL050 (HLT muon pT > 3 within dR < 0.05 of the truth muon). Unmatched objects = rule cls_link, all regions, pT > 3.
"""
import csv, os, sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

RUN, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
LOG = open(os.path.join(OUT, 'slide2_numbers.txt'), 'w')

def rows(name):
    return list(csv.DictReader(open(os.path.join(RUN, name))))

PTBINS = ['under 3', '3-4', '4-5', '5-10', '10-40', '40-200', 'over 200']
PTLAB = ['2-3\nunder-\nflow', '3-4', '4-5', '5-10', '10-40', '40-\n200', '>200\nover-\nflow']
REG = [('barrel', '|η| < 0.83'), ('overlap', '0.83 < |η| < 1.24'), ('endcap', '1.24 < |η| < 2.4')]
# key in the CSVs, legend name, colour, marker. No grey.
SER = [('REL050', 'release', '#7E3FA8', '^'), ('OI', 'outside-in', '#1F5FAF', 'o'),
       ('IO', 'inside-out', '#C2410C', 's'), ('EI', 'either', '#0F766E', 'D')]
plt.rcParams.update({'font.size': 16, 'font.family': 'DejaVu Sans'})

NFILE = {}
for line in open(os.path.join(RUN, 'file_list.txt')):
    NFILE[line.split()[0]] = NFILE.get(line.split()[0], 0) + 1
NEV = {}
for sub in ('signal', 'minbias'):
    for r in csv.DictReader(open(os.path.join(RUN, sub, 'per_event.csv'))):
        NEV[r['sample']] = NEV.get(r['sample'], 0) + 1
LOG.write('files per sample %s\nevents per sample %s\n' % (NFILE, NEV))

# ---------- table numbers
eff = rows('efficiency_four.csv')
obj = rows('objects_per_event.csv')
SAMPLES = ['ZMM', 'WToMuNu', 'ZpToMM_m6000', 'SingleMuPt1000', 'Upsilon1S', 'EtaBToJpsiJpsi', 'BsToMuMu']
html = []
LOG.write('table: sample, muons, k per path (release, outside-in, inside-out, either), unmatched per event [68%% bootstrap] (count)\n')
def unm(s, p):
    r = [x for x in obj if x['sample'] == s and x['rule'] == 'cls_link' and x['path'] == p
         and x['region'] == 'all' and x['ptbin'] == 'all > 3']
    assert len(r) == 1, (s, p, len(r))
    return r[0]
for s in SAMPLES + ['MinBias']:
    cells = ['<td>%s</td>' % s]
    line = s
    if s != 'MinBias':
        r = [x for x in eff if x['sample'] == s and x['region'] == 'all' and x['ptbin'] == 'all > 3'][0]
        n = int(r['muons']); cells.append('<td>%d</td>' % n); line += ' n %d' % n
        for key, *_ in SER:
            k = int(r[key + '_k'])
            cells.append('<td>%d %.2f</td>' % (k, k / n)); line += ' %s %d/%d' % (key, k, n)
    else:
        cells.append('<td>%d ev</td>' % NEV[s]); cells += ['<td></td>'] * 4
    for key, *_ in SER:
        u = unm(s, key)
        cells.append('<td>%.2f</td>' % float(u['unmatched_mean']))
        line += ' | %s unm %s [%s,%s] (%s) all %s dup %s' % (key, u['unmatched_mean'], u['unmatched_lo'], u['unmatched_hi'],
                                                           u['unmatched_n'], u['all_n'], u['duplicate_n'])
    html.append('<tr>' + ''.join(cells) + '</tr>')
    LOG.write('  ' + line + '\n')
open(os.path.join(OUT, 'slide2_table.html'), 'w').write('\n'.join(html) + '\n')

# ---------- plot: BsToMuMu efficiency vs truth pT, three regions, four series
S = 'BsToMuMu'
fig, axs = plt.subplots(1, 3, figsize=(13.5, 5.8), sharey=True)
LOG.write('plot, BsToMuMu, k/n per region and truth pT bin\n')
for ax, (reg, regl) in zip(axs, REG):
    sub = {r['ptbin']: r for r in eff if r['sample'] == S and r['region'] == reg}
    for j, (key, lab, col, mk) in enumerate(SER):
        off = (j - 1.5) * 0.17
        for i, b in enumerate(PTBINS):
            r = sub[b]; n = int(r['muons']); k = int(r[key + '_k'])
            LOG.write('  %s %s %s %d/%d\n' % (reg, b, lab, k, n))
            edge = b in ('under 3', 'over 200')
            if n == 0:
                ax.text(i, 0.26 + 0.075 * j, '0/0', color=col, ha='center', fontsize=12)
                continue
            e, lo, hi = float(r[key + '_eff']), float(r[key + '_lo']), float(r[key + '_hi'])
            ax.errorbar(i + off, e, yerr=[[e - lo], [hi - e]], fmt=mk, color=col, ms=7,
                        mfc=('white' if edge else col), label=lab if i == 1 else None, capsize=2)
            if edge:
                ax.text(i, 0.26 + 0.075 * j, '%d/%d' % (k, n), color=col, ha='center', fontsize=12)
            elif n < 10:
                ax.text(i, 0.26 + 0.075 * j, '%d/%d' % (k, n), color=col, ha='center', fontsize=12, zorder=5,
                        bbox=dict(facecolor='white', edgecolor='none', pad=0.5))
    ax.axvline(0.5, color='#4A5568', lw=0.8, ls=':'); ax.axvline(len(PTBINS) - 1.5, color='#4A5568', lw=0.8, ls=':')
    ax.set_xticks(range(len(PTBINS))); ax.set_xticklabels(PTLAB, fontsize=13)
    ax.set_xlim(-0.6, len(PTBINS) - 0.4); ax.set_ylim(0, 1.05)
    ax.set_title('%s, %s' % (reg, regl), fontsize=15)
    ax.set_xlabel('truth muon pT [GeV]'); ax.grid(axis='y', color='#E5E7EB')
axs[0].set_ylabel('fraction of prompt truth muons found')
fig.legend(*axs[0].get_legend_handles_labels(), loc='upper right', fontsize=15, frameon=False, ncol=4, bbox_to_anchor=(0.995, 0.80))
fig.suptitle('BsToMuMu, PU200, %d files, %d events. Prompt truth muons, |η| < 2.4, made within 1 cm of the beam line.\n'
             'The release is seeded by the released L1 and is NOT CHECKED. Outside-in uses L1 standalone muons,\n'
             'inside-out and either the fixed L1 tracker muons. The 2-3 GeV underflow is outside the slide denominator.\n'
             'Open markers are under- and overflow, with k/n written there and where n < 10. Error bars are 68%% Clopper-Pearson.'
             % (NFILE[S], NEV[S]), fontsize=15, x=0.01, ha='left')
fig.subplots_adjust(left=0.06, right=0.995, bottom=0.2, top=0.66, wspace=0.05)
fig.savefig(os.path.join(OUT, 'eff_vs_pt_four_BsToMuMu.png'), dpi=110)
plt.close(fig)
LOG.close()
print('done', OUT)
