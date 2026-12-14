#!/usr/bin/env python3
"""Checks on the CSC station 1 |dx| tail, from the tables written by csc1_tail.py (out/<sample>/chambers.csv,
segments.csv). Usage: tail_checks.py <sample> [...]. Writes out/<sample>/checks.txt and a dy plot.

1. ME1/1 pairing: does each ME1/1 chamber row (ring 1 = ME1/1b, ring 4 = ME1/1a) come with a row of the other ring for
   the same track and the same chamber position (track local x and y equal within 0.01 cm)?
2. For ME1/1 tail rows (best |dx| > 10): is the muon's own segment in the partner row (the other half of ME1/1)?
3. |dy| of the best segment, tail against core.
4. Tail rows with the track outside the chamber (edgex > 0 or edgey > 0): does another station-1 row of the track
   hold an own segment within 10 cm?
5. ME1/3 own-segment rows: q*dx (sign of the offset relative to the charge), against track p.
"""
import csv
import os
import sys

import matplotlib
import numpy as np

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out')
TAIL = 10.0
PAIRTOL = 1.0  # cm, ring1/ring4 rows of one track closer than this in track local (x,y) are one ME1/1 chamber (choice)
ETAB = 2.14  # |eta| boundary ME1/1b (ring 1) / ME1/1a (ring 4), read off the own segments (check 1 prints it)


def read(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def num(r, k):
    return float(r[k])


def qs(v):
    v = np.asarray(v, float)
    if len(v) == 0:
        return 'N=0'
    return (f'N={len(v)} q10 {np.quantile(v, .1):.2f} q50 {np.quantile(v, .5):.2f} q90 {np.quantile(v, .9):.2f} '
            f'max {v.max():.2f}')


def main():
    for sample in sys.argv[1:]:
        od = os.path.join(OUT, sample)
        ch = read(os.path.join(od, 'chambers.csv'))
        L = [f'sample {sample}: checks on {len(ch)} selected CSC station-1 chamber rows (chambers.csv)']
        for c in ch:
            c['ring'] = int(c['ring'])
            c['bdx'] = num(c, 'best_dx')
            c['tail'] = c['best_cls'] != 'noseg' and abs(c['bdx']) > TAIL
        bytrk = {}
        for c in ch:
            bytrk.setdefault((c['ie'], c['trk']), []).append(c)

        # 1. pairing
        me11 = [c for c in ch if c['ring'] in (1, 4)]
        npair = 0
        dmin = []
        for c in me11:
            other = 4 if c['ring'] == 1 else 1
            c['partner'] = None
            best = 1e9
            for d in bytrk[(c['ie'], c['trk'])]:
                if d['ring'] == other:
                    dd = np.hypot(num(d, 'ch_x') - num(c, 'ch_x'), num(d, 'ch_y') - num(c, 'ch_y'))
                    if dd < best:
                        best = dd
                        if dd < PAIRTOL:
                            c['partner'] = d
            dmin.append(best)
            npair += c['partner'] is not None
        dmin = np.asarray(dmin)
        L.append(f'\n1. ME1/1 rows {len(me11)}; distance in track local (x,y) to the nearest row of the other ring of the '
                 f'same track: <0.01 cm {int(np.sum(dmin < .01))}, 0.01-0.1 {int(np.sum((dmin >= .01) & (dmin < .1)))}, '
                 f'0.1-1 {int(np.sum((dmin >= .1) & (dmin < 1)))}, 1-10 {int(np.sum((dmin >= 1) & (dmin < 10)))}, '
                 f'>=10 {int(np.sum((dmin >= 10) & (dmin < 1e9)))}, no row of the other ring {int(np.sum(dmin >= 1e9))}')
        L.append(f'   paired (distance < {PAIRTOL} cm, my choice): {npair}')
        # ME1/1a/b half test by track |eta|: boundary from the own segments (ring1 own max, ring4 own min)
        e1 = [abs(num(c, 'trk_eta')) for c in me11 if c['ring'] == 1 and c['best_cls'] == 'own']
        e4 = [abs(num(c, 'trk_eta')) for c in me11 if c['ring'] == 4 and c['best_cls'] == 'own']
        L.append(f'   own best segments: ring1 |eta| max {max(e1):.3f} (N={len(e1)}), ring4 |eta| min {min(e4):.3f} '
                 f'(N={len(e4)}); boundary used {ETAB}')
        for c in me11:
            ae = abs(num(c, 'trk_eta'))
            c['half_ok'] = (c['ring'] == 1 and ae < ETAB) or (c['ring'] == 4 and ae >= ETAB)
        for lab, s in (('tail |dx|>10', [c for c in me11 if c['tail']]),
                       ('core |dx|<=10', [c for c in me11 if c['best_cls'] != 'noseg' and not c['tail']]),
                       ('noseg', [c for c in me11 if c['best_cls'] == 'noseg'])):
            L.append(f'   {lab:14s}: N={len(s)}, track |eta| in this row\'s half {sum(c["half_ok"] for c in s)}, '
                     f'in the other half {sum(not c["half_ok"] for c in s)}; of the latter outside the chamber '
                     f'(edgex>0 or edgey>0) {sum((not c["half_ok"]) and (num(c, "edgex") > 0 or num(c, "edgey") > 0) for c in s)}')
        wh = [c for c in me11 if not c['half_ok'] and c['best_cls'] != 'noseg']
        L.append(f'   rows in the other half with a segment: {len(wh)}; best class '
                 + ', '.join(f'{k} {sum(c["best_cls"] == k for c in wh)}' for k in ('own', 'other', 'none'))
                 + f'; none with |dx|<=10 {sum(c["best_cls"] == "none" and abs(c["bdx"]) <= TAIL for c in wh)}, '
                   f'none with |dx|<3 (release cut) {sum(c["best_cls"] == "none" and abs(c["bdx"]) < 3 for c in wh)}')
        rh = [c for c in me11 if c['half_ok'] and c['best_cls'] != 'noseg']
        L.append(f'   rows in the right half with a segment: {len(rh)}; best class '
                 + ', '.join(f'{k} {sum(c["best_cls"] == k for c in rh)}' for k in ('own', 'other', 'none'))
                 + f'; none with |dx|<3 {sum(c["best_cls"] == "none" and abs(c["bdx"]) < 3 for c in rh)}')
        t_in = [c for c in me11 if c['tail'] and c['half_ok']]
        L.append(f'   tail rows in the right half: {len(t_in)}, of which track outside the chamber '
                 f'{sum(num(c, "edgex") > 0 or num(c, "edgey") > 0 for c in t_in)}; inside: '
                 + '; '.join(f'ev {c["evt"]} ring {c["ring"]} eta {num(c, "trk_eta"):+.3f} edgex {num(c, "edgex"):+.2f} '
                             f'edgey {num(c, "edgey"):+.2f} dx {c["bdx"]:+.2f} own seg in any ME1 row of track '
                             f'{any(d["best_cls"] == "own" for d in bytrk[(c["ie"], c["trk"])])}'
                             for c in t_in if not (num(c, "edgex") > 0 or num(c, "edgey") > 0)))
        same_edge = sum(1 for c in me11 if c['partner'] is not None and
                        abs(num(c, 'edgey') - num(c['partner'], 'edgey')) < 0.01 and
                        abs(num(c, 'edgex') - num(c['partner'], 'edgex')) < 0.01)
        L.append(f'   of these, with equal edgex and edgey in both rows: {same_edge}')

        # 2. ME1/1 tail rows: own segment in partner
        t11 = [c for c in me11 if c['tail']]
        own_in_partner = [c for c in t11 if c['partner'] is not None and c['partner']['best_cls'] == 'own' and
                          abs(num(c['partner'], 'best_dx')) < TAIL]
        L.append(f'\n2. ME1/1 tail rows {len(t11)} (ring1 {sum(c["ring"] == 1 for c in t11)}, '
                 f'ring4 {sum(c["ring"] == 4 for c in t11)}); best-segment class: '
                 + ', '.join(f'{k} {sum(c["best_cls"] == k for c in t11)}' for k in ('own', 'other', 'none')))
        L.append(f'   own segment (|dx|<10) in the partner row of the other ME1/1 half: {len(own_in_partner)}')
        rest = [c for c in t11 if c not in own_in_partner]
        L.append(f'   remaining {len(rest)}:')
        for c in rest:
            p = c['partner']
            L.append(f'     ev {c["evt"]} trk {c["trk"]} ring {c["ring"]} eta {num(c, "trk_eta"):+.3f} '
                     f'edgex {num(c, "edgex"):+.2f} edgey {num(c, "edgey"):+.2f} best {c["best_cls"]} dx {c["bdx"]:+.2f}; '
                     + (f'partner best {p["best_cls"]} dx {num(p, "best_dx"):+.2f} nseg {p["nseg"]}' if p else 'no partner')
                     + f'; own seg anywhere in ME1 rows of this track: '
                       f'{any(d["best_cls"] == "own" for d in bytrk[(c["ie"], c["trk"])])}')
        # which half holds the own segment, against |eta|
        L.append('   rows whose best segment is own, |trk_eta| quantiles: ring1 '
                 + qs([abs(num(c, 'trk_eta')) for c in me11 if c['ring'] == 1 and c['best_cls'] == 'own'])
                 + ' | ring4 ' + qs([abs(num(c, 'trk_eta')) for c in me11 if c['ring'] == 4 and c['best_cls'] == 'own']))

        # 3. dy
        core = [c for c in ch if c['best_cls'] != 'noseg' and not c['tail']]
        tail = [c for c in ch if c['tail']]
        L.append('\n3. |dy| of best segment [cm]')
        L.append('   core (|dx|<=10): ' + qs([abs(num(c, 'best_dy')) for c in core]))
        L.append('   tail (|dx|>10):  ' + qs([abs(num(c, 'best_dy')) for c in tail]))
        L.append('   tail ME1/1 none: ' + qs([abs(num(c, 'best_dy')) for c in tail if c['ring'] in (1, 4)
                                              and c['best_cls'] == 'none']))
        L.append('   tail own:        ' + qs([abs(num(c, 'best_dy')) for c in tail if c['best_cls'] == 'own']))
        L.append('   best-segment nown (hits owned by the best signal muon) in tail none rows: '
                 + str(np.bincount([int(c['best_nown']) for c in tail if c['best_cls'] == 'none'] or [0]).tolist())
                 + ' (index = nown)')

        # 4. outside chamber
        out = [c for c in tail if num(c, 'edgex') > 0 or num(c, 'edgey') > 0]
        n4 = 0
        for c in out:
            if any(d is not c and d['best_cls'] == 'own' and abs(num(d, 'best_dx')) < TAIL
                   for d in bytrk[(c['ie'], c['trk'])]):
                n4 += 1
        L.append(f'\n4. tail rows with the track outside the chamber (edgex>0 or edgey>0): {len(out)}; '
                 f'with an own segment |dx|<10 in another station-1 row of the same track: {n4}')

        # 5. ME1/3 own
        m13 = [c for c in ch if c['ring'] == 3 and c['best_cls'] == 'own']
        L.append(f'\n5. ME1/3 rows with own best segment: {len(m13)}')
        for lo, hi in ((0, 20), (20, 40), (40, 100), (100, 1e9)):
            s = [c for c in m13 if lo <= num(c, 'trk_p') < hi]
            if s:
                qdx = [int(c['trk_q']) * c['bdx'] for c in s]
                L.append(f'   p {lo:g}-{hi:g}: q*dx ' + qs(qdx) + f'; n(q*dx<0) {sum(v < 0 for v in qdx)}, '
                         f'n(|dx|>10) {sum(abs(c["bdx"]) > TAIL for c in s)}, nown/nhit of tail rows '
                         + str([f'{c["best_nown"]}/{c["best_nhit"]}' for c in s if abs(c['bdx']) > TAIL]))
        tl13 = [c for c in m13 if abs(c['bdx']) > TAIL]
        L.append('   ME1/3 own tail rows (|dx|>10): ' + '; '.join(
            f'ev {c["evt"]} q {int(c["trk_q"]):+d} p {num(c, "trk_p"):.1f} eta {num(c, "trk_eta"):+.3f} dx {c["bdx"]:+.2f} '
            f'pullx {num(c, "best_dx") / max(num(c, "ch_xerr"), 1e-6):+.1f}(dx/track xerr) track xerr {num(c, "ch_xerr"):.2f}'
            for c in tl13))

        # 6. edges of paired ME1/1 rows
        pe = [(abs(num(c, 'edgex') - num(c['partner'], 'edgex')), abs(num(c, 'edgey') - num(c['partner'], 'edgey')))
              for c in me11 if c['partner'] is not None]
        if pe:
            pe = np.asarray(pe)
            L.append(f'\n6. paired ME1/1 rows: |edgex(ring1)-edgex(ring4)| {qs(pe[:, 0])}; |edgey diff| {qs(pe[:, 1])}')

        # 7. exclusive classification of all tail rows
        L.append('\n7. all tail rows, exclusive classes (first that applies)')
        cls7 = {}
        for c in tail:
            outside = num(c, 'edgex') > 0 or num(c, 'edgey') > 0
            if c['best_cls'] == 'own':
                k = 'A own segment of the muon, far from the track'
            elif c['ring'] in (1, 4) and not c['half_ok'] and not outside:
                k = 'B ME1/1 half the track does not cross (by |eta|), track inside chamber bounds'
            elif c['ring'] in (1, 4) and not c['half_ok']:
                k = 'C ME1/1 half the track does not cross (by |eta|), track outside chamber bounds'
            elif outside:
                k = 'D track outside chamber bounds (within the 5 cm preselection)'
            else:
                k = 'E other: right half, track inside'
            o = any(d is not c and d['best_cls'] == 'own' and abs(num(d, 'best_dx')) < TAIL
                    for d in bytrk[(c['ie'], c['trk'])])
            cls7.setdefault(k, [0, 0])
            cls7[k][0] += 1
            cls7[k][1] += o
        for k in sorted(cls7):
            L.append(f'   {k}: {cls7[k][0]}; own segment |dx|<10 in another station-1 row of the same track {cls7[k][1]}')
        txt = '\n'.join(L)
        with open(os.path.join(od, 'checks.txt'), 'w') as fo:
            fo.write(txt + '\n')
        print(txt)

        # dy plot: |dy| of best segment, core vs tail, ME1/1 only
        fig, ax = plt.subplots(figsize=(6, 4.2))
        for lab, s, col in (('|dx|<=10', [c for c in core if c['ring'] in (1, 4)], 'tab:blue'),
                            ('|dx|>10', [c for c in tail if c['ring'] in (1, 4)], 'tab:red')):
            v = np.abs([num(c, 'best_dy') for c in s])
            w = 5.0
            nu, no = int(np.sum(v < 0)), int(np.sum(v > 150))
            vv = np.where(v > 150, 150 + w / 2, v)
            ax.hist(vv, bins=32, range=(-w, 150 + w), histtype='step', color=col,
                    label=f'{lab} N={len(v)}, under {nu}, over {no}')
        ax.axvline(150, color='0.5', linestyle=':', linewidth=0.8)
        ax.axvline(0, color='0.5', linestyle=':', linewidth=0.8)
        ax.set_xlabel('|dy| best segment [cm] (y not cut by the builder)')
        ax.set_yscale('log')
        ax.legend(fontsize=7)
        ax.set_title(f'{sample}, true prompt mu tracks pT>2, ME1/1 (ring 1 and 4) rows, best seg, |dx|<50', fontsize=8)
        fig.tight_layout()
        fig.savefig(os.path.join(od, 'absdy_me11_core_tail.png'), dpi=110)
        plt.close(fig)


if __name__ == '__main__':
    main()
