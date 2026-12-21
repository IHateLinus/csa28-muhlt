"""Plots of the HGCAL depth isolation for the live page (21 Dec 2026, A. Yagil "make live page plots"). NOT CHECKED.
1. depthiso_sig_bkg.png: isolation = ET of TOPCLUS clusters of all four depths in a cone of 0.3 (no veto, no threshold, no pileup
   subtraction) over muon pT, from out/l8_*.csv with the same definitions as ana_l8.py. Prompt muons (ZMM, W, ttbar) against ttbar
   muons from hadron decays, pT > 24 GeV, 1.5 < abs(eta) < 2.4, RelVal PU200 D128, CMSSW_20_1_0_pre5, TOPCLUS hadronic 2 from layer 8.
   The 99% cut is taken from even-event prompt muons, as in ana_l8.py.
2. depthiso_pu140.png: the same isolation, raw and with tower rho subtracted, PU140 against PU200 (DYToLL M-50 Phase2Fall26), from
   out/pu_muons.csv (written by ana_pu.py).
Every histogram has an overflow bin (values above the range) drawn and counted; there is no underflow for raw values (ET >= 0), the
rho-subtracted variable gets an underflow bin. All text is checked to be at least 24 px when the figure is shown 1920 px wide.
usage: plots_live.py [1|2|all]"""
import sys
import numpy as np, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

OUT = '/home/users/yagil/csa28/exchange/muhlt/studies/iso/2026-12-20-hgcal-depth-iso/out'
D = ['EM1', 'EM2', 'HAD1', 'HAD2']
C1, C2, C3 = '#257de0', '#f47230', '#00b894'
W_IN, DPI = 13.33, 144
plt.rcParams.update({'font.size': 17, 'axes.titlesize': 18, 'axes.labelsize': 18, 'legend.fontsize': 15, 'xtick.labelsize': 16,
                     'ytick.labelsize': 16})


def check_text(fig):
    """FAIL if any text would be below 24 px with the figure shown 1920 px wide."""
    scale = 1920 / (W_IN * DPI)
    small = [(t.get_text()[:30], t.get_fontsize()) for t in fig.findobj(matplotlib.text.Text)
             if t.get_text().strip() and t.get_visible() and t.get_fontsize() * DPI / 72 * scale < 24]
    if small:
        raise SystemExit(f'text below 24 px: {small}')


def hist_of(v, edges, under):
    """counts in edges, plus overflow (and underflow if asked) as extra bins at the ends"""
    v = np.asarray(v)
    n, _ = np.histogram(np.clip(v, edges[0], edges[-1] - 1e-9), edges)
    over = int((v >= edges[-1]).sum()); n[-1] -= over
    lo = int((v < edges[0]).sum())
    if under:
        n[0] -= lo
    return n, over, lo


def step(ax, v, edges, color, label, under=False, ls='-'):
    n, over, lo = hist_of(v, edges, under)
    w = edges[1] - edges[0]
    x = list(edges) + [edges[-1] + w]; y = list(n) + [over]
    if under:
        x = [edges[0] - w] + x; y = [lo] + y
    y = np.array(y, float) / len(v)
    ax.step(x[:-1], y, where='post', color=color, lw=2.5, ls=ls, label=label)
    ax.plot([x[-2], x[-1]], [y[-1], y[-1]], color=color, lw=2.5, ls=ls)
    return over, lo


def plot1():
    m = pd.read_csv(f'{OUT}/l8_muons.csv'); c = pd.read_csv(f'{OUT}/l8_clusters.csv')
    m = m[(m.pt > 24) & (m.eta.abs() > 1.5) & (m.eta.abs() < 2.4)].set_index('mu')
    c = c[c.mu.isin(m.index) & (c.dr < 0.3)]
    iso = c.groupby('mu').et.sum().reindex(m.index, fill_value=0) / m.pt
    sig = m.gen == 1; bkg = (m['sample'] == 'TTbar') & (m.gen == 0)
    cut = np.quantile(iso[sig & (m.odd == 0)], 0.99)
    kept_s = int((iso[sig & (m.odd == 1)] <= cut).sum()); n_s = int((sig & (m.odd == 1)).sum())
    kept_b = int((iso[bkg] <= cut).sum()); n_b = int(bkg.sum())
    ns = {s: int(((m['sample'] == s) & sig).sum()) for s in ('ZMM', 'WToMuNu', 'TTbar')}
    edges = np.arange(0, 3.0001, 0.1)
    fig, ax = plt.subplots(figsize=(W_IN, 7.5), dpi=DPI)
    o1, _ = step(ax, iso[sig], edges, C1, f'prompt muons, {int(sig.sum())} (ZMM {ns["ZMM"]}, W {ns["WToMuNu"]}, ttbar {ns["TTbar"]})')
    o2, _ = step(ax, iso[bkg], edges, C2, f'ttbar muons from hadron decays, {n_b}')
    ax.axvline(cut, color='#191919', lw=2, ls='--')
    ax.text(0.55, 0.62, f'dashed: 99% cut from even events, {cut:.2f}\nkept, odd prompt {kept_s} of {n_s}\nkept, background {kept_b} of {n_b}',
            transform=ax.transAxes, fontsize=15, va='center', bbox=dict(facecolor='white', edgecolor='none'))
    ax.axvspan(3.0, 3.1, color='#e6e6e6', zorder=0)
    ax.text(3.05, 0.97, 'overflow', transform=ax.get_xaxis_transform(), ha='center', va='top', fontsize=14, rotation=90)
    ax.set_xlim(0, 3.1); ax.set_yscale('log'); ax.set_ylim(4e-4, 1.5)
    ax.set_xlabel('HGCAL isolation, ET of four depths in cone 0.3 / muon pT')
    ax.set_ylabel('fraction of muons per 0.1')
    ax.set_title(f'Prompt and background muons, pT > 24 GeV, 1.5 < |eta| < 2.4, RelVal PU200 D128\n'
                 f'CMSSW_20_1_0_pre5, no veto, no threshold, no pileup subtraction\nOverflow bin: prompt {o1}, background {o2}', loc='left')
    ax.legend(loc='upper left', bbox_to_anchor=(0.42, 1.0), frameon=False); ax.grid(axis='y', color='#e6e6e6')
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    fig.tight_layout(); check_text(fig)
    fig.savefig(f'{OUT}/depthiso_sig_bkg.png'); pd.DataFrame({'iso': iso, 'sample': m['sample'], 'gen': m.gen, 'odd': m.odd}).to_csv(f'{OUT}/depthiso_sig_bkg.csv')
    print(f'plot 1: prompt {int(sig.sum())}, background {n_b}, cut {cut:.3f}, odd prompt kept {kept_s}/{n_s}, background kept {kept_b}/{n_b}, overflow {o1} {o2}')


def plot2():
    r = pd.read_csv(f'{OUT}/pu_muons.csv')
    raw = r[[f'raw_{d}' for d in D]].sum(axis=1) / r.pt; sub = r[[f'sub_{d}' for d in D]].sum(axis=1) / r.pt
    p1, p2 = r.pu140 == 1, r.pu140 == 0
    fig, axs = plt.subplots(1, 2, figsize=(W_IN, 7.5), dpi=DPI, sharey=True)
    edges = np.arange(-0.6, 1.6001, 0.1)
    msg = []
    for ax, v, name, under in ((axs[0], raw, 'raw', True), (axs[1], sub, 'tower rho subtracted', True)):
        o2, u2 = step(ax, v[p2], edges, C1, f'PU200, {int(p2.sum())} muons', under=under)
        o1, u1 = step(ax, v[p1], edges, C2, f'PU140, {int(p1.sum())} muons', under=under, ls='--')
        q2, q1 = np.quantile(v[p2], 0.9), np.quantile(v[p1], 0.9)
        ax.axvline(q2, color=C1, lw=1.5, ls=':'); ax.axvline(q1, color=C2, lw=1.5, ls=':')
        ax.set_title(f'{name}, dotted: 90% point\nPU200 {q2:.2f}, PU140 {q1:.2f}', loc='left')
        w = 0.1
        ax.axvspan(1.6, 1.7, color='#e6e6e6', zorder=0)
        ax.text(1.65, 0.97, 'overflow', transform=ax.get_xaxis_transform(), ha='center', va='top', fontsize=14, rotation=90)
        if under:
            ax.axvspan(-0.7, -0.6, color='#e6e6e6', zorder=0)
            ax.text(-0.65, 0.97, 'underflow', transform=ax.get_xaxis_transform(), ha='center', va='top', fontsize=14, rotation=90)
            ax.set_xlim(-0.7, 1.7)
        else:
            ax.set_xlim(0, 1.7)
        ax.set_xlabel('isolation, four depths, cone 0.3 / pT')
        ax.grid(axis='y', color='#e6e6e6')
        for s in ('top', 'right'):
            ax.spines[s].set_visible(False)
        ax.set_title(f'{name}, dotted: 90% point\nPU200 {q2:.2f}, PU140 {q1:.2f}\nunder/overflow: PU200 {u2}/{o2}, PU140 {u1}/{o1}', loc='left')
        msg.append(f'{name}: overflow PU200 {o2} PU140 {o1}, underflow PU200 {u2} PU140 {u1}, 90% {q2:.3f} {q1:.3f}')
    axs[0].set_ylabel('fraction of muons per 0.1'); axs[0].set_yscale('log'); axs[0].set_ylim(1e-3, 1)
    axs[0].legend(loc='upper left', bbox_to_anchor=(0.08, 1.0), frameon=False)
    fig.suptitle('Prompt muons pT > 24 GeV, 1.5 < |eta| < 2.4, DYToLL M-50 Phase2Fall26, PU140 against PU200', x=0.01, ha='left', fontsize=18)
    fig.tight_layout(); check_text(fig)
    fig.savefig(f'{OUT}/depthiso_pu140.png')
    print('plot 2: ' + ' | '.join(msg))


if __name__ == '__main__':
    a = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if a in ('1', 'all'):
        plot1()
    if a in ('2', 'all'):
        plot2()
