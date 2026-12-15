"""Slide plots of the L1 barrel backup draft v2 (14 Dec 2026), made only from saved tables.
usage (CMSSW_20_1_0_pre5 python3, matplotlib, scipy):  python3 make_plots.py <out dir>
Inputs (read only):
  studies/io-seed/2026-12-14-l1-barrel-stub-test/out/SingleMuPt{100,10}/ana/per_truth.csv  (cone dR < 0.025)
  studies/io-seed/2026-12-14-l1-fix-signal-samples/out/tables/eff_prompt.csv
  studies/io-seed/2026-12-14-l1-fix-signal-samples/out/tables/barrel_3to5_stations_prompt.csv
Writes singlemu_eff_vs_abseta.png, barrel_eff_vs_pt_samples.png, barrel_3to5_stations.png and plotted_numbers.txt.
Released L1 = collection 'a' (rerun, identical to the stored one), fixed L1 = collection 'b'.
"""
import csv, os, sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import beta

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
ST = '/home/users/yagil/csa28/exchange/muhlt/studies/io-seed'
LOG = open(os.path.join(OUT, 'plotted_numbers.txt'), 'w')
plt.rcParams.update({'font.size': 15, 'font.family': 'DejaVu Sans'})
REL = ('released L1', '#1F5FAF', 'o')
FIX = ('fixed L1', '#C2410C', 's')


def cp(k, n, cl=0.6827):
    a = (1 - cl) / 2
    lo = 0.0 if k == 0 else beta.ppf(a, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - a, k + 1, n - k)
    return lo, hi


def point(ax, x, k, n, ser, open_marker, label=None, txt_y=None):
    lab, col, mk = ser
    if n == 0:
        if txt_y is not None:
            ax.text(x, txt_y, '0/0', color=col, ha='center', fontsize=11)
        return
    e = k / n; lo, hi = cp(k, n)
    ax.errorbar(x, e, yerr=[[e - lo], [hi - e]], fmt=mk, color=col, ms=7, mfc='white' if open_marker else col,
                capsize=2, label=label)
    if txt_y is not None:
        ax.text(x, txt_y, '%d/%d' % (k, n), color=col, ha='center', fontsize=11)


# ---------- B1: single-muon samples, efficiency vs truth |eta|, bin edges on the region boundaries
EDGES = [0, 0.2, 0.4, 0.6, 0.83, 1.04, 1.24, 1.6, 2.0, 2.4]
fig, axs = plt.subplots(1, 2, figsize=(13.5, 5.6), sharey=True)
for ax, s in zip(axs, ['SingleMuPt100', 'SingleMuPt10']):
    rows = list(csv.DictReader(open('%s/2026-12-14-l1-barrel-stub-test/out/%s/ana/per_truth.csv' % (ST, s))))
    nev = len(set(r['evt'] for r in rows))
    LOG.write('B1 %s, %d truth muons in %d events\n' % (s, len(rows), nev))
    nb = len(EDGES)  # last index = overflow |eta| >= 2.4
    for j, (ser, c) in enumerate([(REL, 'a'), (FIX, 'b')]):
        for i in range(nb):
            if i < nb - 1:
                sel = [r for r in rows if EDGES[i] <= abs(float(r['eta'])) < EDGES[i + 1]]
                x = (EDGES[i] + EDGES[i + 1]) / 2
            else:
                sel = [r for r in rows if abs(float(r['eta'])) >= 2.4]
                x = 2.6
            n = len(sel); k = sum(int(r['found_' + c]) for r in sel)
            LOG.write('  %s bin %d %s %d/%d\n' % (s, i, ser[0], k, n))
            of = i == nb - 1
            point(ax, x + (j - 0.5) * 0.03, k, n, ser, of, label=ser[0] if i == 0 else None,
                  txt_y=(0.12 + 0.07 * j) if (of or n < 10) else None)
    for b in (0.83, 1.24):
        ax.axvline(b, color='#4A5568', lw=0.8, ls='--')
    ax.axvline(2.4, color='#4A5568', lw=0.8, ls=':')
    ax.text(0.41, 1.07, 'barrel', ha='center', fontsize=13); ax.text(1.035, 1.07, 'overlap', ha='center', fontsize=13)
    ax.text(1.82, 1.07, 'endcap', ha='center', fontsize=13); ax.text(2.6, 1.07, 'overflow\n|η| > 2.4', ha='center', fontsize=11)
    ax.set_xlim(0, 2.8); ax.set_ylim(0, 1.15); ax.set_xlabel('truth muon |η|')
    ax.set_title('%s, %d events, 2 muons each' % (s, nev), fontsize=15, pad=34)
    ax.grid(axis='y', color='#E5E7EB')
axs[0].set_ylabel('fraction with an L1 tracker muon\nwithin ΔR < 0.025')
axs[0].legend(loc='lower left', bbox_to_anchor=(0.47, 0.3), fontsize=13, frameon=False)
fig.suptitle('PU200, D128. Same events, L1 tracker muons rerun twice. Open markers are the overflow,\nk/n written there and where n < 10. 68% Clopper-Pearson.',
             fontsize=13, x=0.01, ha='left')
fig.subplots_adjust(left=0.09, right=0.99, bottom=0.12, top=0.76, wspace=0.05)
fig.savefig(os.path.join(OUT, 'singlemu_eff_vs_abseta.png'), dpi=110)
plt.close(fig)

# ---------- B2: barrel efficiency vs truth pT, released and fixed, every signal sample
eff = list(csv.DictReader(open('%s/2026-12-14-l1-fix-signal-samples/out/tables/eff_prompt.csv' % ST)))
nfile = {}
for line in open('%s/2026-12-14-l1-fix-signal-samples/out/files_used.txt' % ST):
    nfile[line.split()[0]] = nfile.get(line.split()[0], 0) + 1
LOG.write('B2 files per sample %s\n' % nfile)
PT = ['< 3', '3-4', '4-5', '5-10', '10-40', '40-200', '> 200']
PTL = ['<3\nunder-\nflow', '3-4', '4-5', '5-\n10', '10-\n40', '40-\n200', '>200\nover-\nflow']
SAMP = ['BsToMuMu', 'Upsilon1S', 'EtaBToJpsiJpsi', 'ZMM', 'WToMuNu', 'ZpToMM6TeV', 'SingleMuPt1000']
fig, axs = plt.subplots(2, 4, figsize=(14, 8.2), sharey=True)
for ax, s in zip(axs.flat, SAMP):
    sub = {r['pt']: r for r in eff if r['sample'] == s and r['region'] == 'barrel'}
    for i, b in enumerate(PT):
        r = sub[b]; n = int(r['n'])
        edge = b in ('< 3', '> 200')
        for j, (ser, kk) in enumerate([(REL, 'rel_k'), (FIX, 'fix_k')]):
            k = int(r[kk])
            LOG.write('  %s barrel %s %s %d/%d\n' % (s, b, ser[0], k, n))
            point(ax, i + (j - 0.5) * 0.22, k, n, ser, edge, label=ser[0] if (i == 3 and s == 'BsToMuMu') else None,
                  txt_y=(0.6 + 0.1 * j) if (edge or n < 10) else None)
    ax.axvline(0.5, color='#4A5568', lw=0.8, ls=':'); ax.axvline(len(PT) - 1.5, color='#4A5568', lw=0.8, ls=':')
    ax.set_xticks(range(len(PT))); ax.set_xticklabels(PTL, fontsize=11)
    ax.set_xlim(-0.6, len(PT) - 0.4); ax.set_ylim(0, 1.05); ax.grid(axis='y', color='#E5E7EB')
    ax.set_title('%s, %d file%s' % ({'ZpToMM6TeV': 'ZpToMM_m6000'}.get(s, s), nfile[s], '' if nfile[s] == 1 else 's'), fontsize=13.5)
for ax in axs[:, 0]:
    ax.set_ylabel('fraction found')
axs[1, 3].axis('off')
h, l = axs[0, 0].get_legend_handles_labels()
axs[1, 3].legend(h, l, loc='center', fontsize=15, frameon=False)
axs[1, 3].text(0.5, 0.15, 'truth muon pT [GeV] on the x axis', ha='center', fontsize=13, transform=axs[1, 3].transAxes)
fig.suptitle('Barrel, truth |η| < 0.83, prompt truth muons (made within 1 cm of the beam line). PU200, D128.\nFound means an L1 tracker muon within ΔR < 0.025.\n'
             'Open markers are under- and overflow, k/n written there and where n < 10. 68% Clopper-Pearson.', fontsize=14, x=0.01, ha='left')
fig.subplots_adjust(left=0.06, right=0.99, bottom=0.1, top=0.84, wspace=0.06, hspace=0.45)
fig.savefig(os.path.join(OUT, 'barrel_eff_vs_pt_samples.png'), dpi=110)
plt.close(fig)

# ---------- B3: BsToMuMu barrel 3-5 GeV, found or not by the fixed L1, by number of DT stations the muon reaches in simulation
st = [r for r in csv.DictReader(open('%s/2026-12-14-l1-fix-signal-samples/out/tables/barrel_3to5_stations_prompt.csv' % ST))
      if r['sample'] == 'BsToMuMu']
fig, axs = plt.subplots(1, 2, figsize=(12, 6.2), sharey=True)
LOG.write('B3 BsToMuMu barrel, pT bin, sim DT stations, n, fixed found, released found\n')
for ax, b in zip(axs, ['3-4', '4-5']):
    for nst in range(5):
        r = [x for x in st if x['pt'] == b and int(x['sim_dt_stations']) == nst]
        n = int(r[0]['n']) if r else 0; k = int(r[0]['fix_found']) if r else 0
        kr = int(r[0]['rel_found']) if r else 0
        LOG.write('  %s %d n %d fixed %d released %d\n' % (b, nst, n, k, kr))
        ax.bar(nst, k, color=FIX[1], width=0.7, label='found by fixed L1' if nst == 2 else None)
        ax.bar(nst, n - k, bottom=k, color='#D9DCE3', width=0.7, label='not found' if nst == 2 else None)
        ax.text(nst, n + 1.5, '%d/%d' % (k, n), ha='center', fontsize=13, color=FIX[1])
    ax.set_xticks(range(5)); ax.set_xlabel('DT stations the muon reaches in simulation')
    ax.set_title('truth pT %s GeV' % b, fontsize=15)
axs[0].set_ylabel('BsToMuMu barrel prompt muons')
axs[1].legend(loc='upper left', fontsize=13, frameon=False)
fig.suptitle('BsToMuMu, %d files, PU200, D128. Barrel, truth |η| < 0.83. Found means an L1 tracker muon within ΔR < 0.025. NOT CHECKED.' % nfile['BsToMuMu'],
             fontsize=12, x=0.01, ha='left')
fig.subplots_adjust(left=0.09, right=0.99, bottom=0.13, top=0.86, wspace=0.06)
fig.savefig(os.path.join(OUT, 'barrel_3to5_stations.png'), dpi=110)
plt.close(fig)
LOG.close()
print('done', OUT)
