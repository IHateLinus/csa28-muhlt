#!/usr/bin/env python3
"""l1-fix-misses (muhlt, 14 Dec 2026). One line per muon: what the released and the fixed GMT did with its L1 track, and the
cause class of the fixed miss. NOT CHECKED. The classes are mechanical rules on the parsed match and cleaning records:

  no L1 track      the muon has no L1 track (ntuple tp_nl1trk = 0).
  no stub near     no stub is tested against its track with |coord1 - propagated coord1| < 31 units (the delta saturates at 31,
                   TPSAlgorithm.cc deltaCoord, line 443-452), so nothing near in phi in its nonant.
  coord1 window    stubs are near (delta < 31) but every one fails a barrel match because coord1 delta > sigma_coord1
                   (line 465), with the eta test passing for at least one of them (line 498 or 512).
  eta window       coord1 passes for some stub, but eta1 and eta2 both fail for it (line 528 needs coord1 and (eta1 or eta2)).
  cleaning, higher the track has a valid premuon (>= 1 matched stub, line 628), but cleanAll discards it (lines 66-93): every
                   one of its stubs is also used by another premuon of higher quality (cleanMuon, line 767-770).
  cleaning, tie    as above, but no premuon sharing its stubs has a higher quality. Only equal-quality premuons share them,
                   and an equal quality also removes the shared stubs (line 767, strict ">" when the two are not identical).
Released result: "found" with the stubs it used, layer / wheel / sector / station, and whether that station has a sim hit of
  the muon (DT station = layer + 1 for barrel stubs).
Inputs out/per_muon.csv, out/per_muon_stubs.csv, out/cleaning_competitors.csv (analyze_misses.py), out/chosen.csv.
Outputs out/summary_per_muon.csv and out/summary_per_muon.md.
usage: classify.py <outdir>
"""
import sys, os
import pandas as pd

out = sys.argv[1]
pm = pd.read_csv(os.path.join(out, 'per_muon.csv'))
ps = pd.read_csv(os.path.join(out, 'per_muon_stubs.csv'))
cc = pd.read_csv(os.path.join(out, 'cleaning_competitors.csv'))
ch = pd.read_csv(os.path.join(out, 'chosen.csv')).rename(columns={'why_chosen': 'why'})
# truth columns from chosen.csv (per_muon.csv has them only for muons with an L1 track)
pm = pm.drop(columns=[c for c in ['pt', 'eta', 'phi', 'q', 'nst_dt', 'nst_csc', 'dtseg_st'] if c in pm.columns]).merge(
    ch[['why', 'evt', 'itp', 'pt', 'eta', 'phi', 'q', 'nst_dt', 'nst_csc', 'dtseg_st']], on=['why', 'evt', 'itp'], how='left', validate='many_to_one')


def simst(r):
    return {int(c) for c in str(int(r.dtseg_st))} if r.dtseg_st == r.dtseg_st else set()


def stubs_txt(s):
    t = []
    for _, x in s.iterrows():
        kind = 'DT' if x.type == 1 else 'EC'
        t.append(f'L{int(x.layer)} {kind} wh{int(x.wheel)} sec{int(x.sector)} st{int(x.station)}')
    return '; '.join(t) if t else '-'


def fixeta(evt, itp, why, y):
    f = ps[(ps.evt == evt) & (ps.itp == itp) & (ps.why == why) & (ps.coll == 'fix') & (ps.layer == y.layer)
           & (ps.st_c1 == y.st_c1) & (ps.st_c2 == y.st_c2)]
    if len(f) == 0:
        return '?'
    f = f.iloc[0]
    return 'passes' if (f.e1_m == 1 or f.e2_m == 1) else f'fails (eta1 {int(f.e1_d)}/{int(f.e1_r)}, eta2 {int(f.e2_d)}/{int(f.e2_r)})'


rows = []
for (why, evt, itp), g in pm.groupby(['why', 'evt', 'itp'], sort=False):
    r = {'group': why, 'evt': evt, 'itp': itp}
    a = g.iloc[0]
    r.update(pt=round(a.pt, 2), eta=round(a.eta, 3), phi=round(a.phi, 3), q=int(a.q) if a.q == a.q else '',
             sim_dt_st=int(a.nst_dt), sim_csc_st=int(a.nst_csc), own_dtseg_st=('' if a.dtseg_st != a.dtseg_st else str(int(a.dtseg_st))))
    if a.get('l1trk') == 'none' or a.l1trk_idx != a.l1trk_idx:
        r.update(l1trk='none', rel='-', fix='-', cause='no L1 track')
        rows.append(r); continue
    r['l1trk'] = f'pt {a.l1trk_pt:.2f} eta {a.l1trk_eta:+.3f} phi {a.l1trk_phi:+.3f}'
    for coll in ['rel', 'fix']:
        x = g[g.coll == coll].iloc[0]
        s = ps[(ps.evt == evt) & (ps.itp == itp) & (ps.coll == coll) & (ps.why == why)].drop_duplicates(
            ['layer', 'st_c1', 'st_c2', 'st_eta1', 'st_eta2'])
        valid = s[s.gq > 0]
        near = s[s.c1_d < 31]
        txt = f'premuon {"valid" if x.premu_valid == 1 else "none"}'
        if x.premu_valid == 1:
            txt += f' (q {int(x.premu_quality)}, stubs {stubs_txt(valid)}), {x.clean}'
        txt += f'; final {"yes" if x.final_tkmu == 1 else "no"}'
        r[coll] = txt
        if coll == 'fix':
            r['fix_near_stubs'] = '; '.join(
                f'L{int(y.layer)} {"DT" if y.type == 1 else "EC"} wh{int(y.wheel)} sec{int(y.sector)} st{int(y.station)} etaQ{int(y.etaQuality)}: '
                f'c1 {int(y.c1_d)}/{int(y.c1_r)} e1 {int(y.e1_d)}/{int(y.e1_r)} e2 {int(y.e2_d)}/{int(y.e2_r)}' + (' MATCH' if y.gq > 0 else '')
                for _, y in near.iterrows()) or '-'
            if x.final_tkmu == 1:
                cause = 'found'
            elif x.premu_valid == 1 and x.clean == 'discarded':
                c = cc[(cc.evt == evt) & (cc.itp == itp) & (cc.coll == 'fix') & (cc.why == why)]
                higher = c[c.other_quality > c.own_quality]
                if len(higher):
                    h = higher.sort_values('other_quality').iloc[-1]
                    tm = ('a truth muon' if h.other_near_tp_dr < 0.05 else 'no truth muon')
                    cause = f'cleaning, higher (own q {int(h.own_quality)} < {int(h.other_quality)}, winner track pt {h.other_pt:.2f}, {tm} within 0.05)'
                else:
                    e = c[c.other_quality == c.own_quality]
                    cause = f'cleaning, tie (q {int(e.own_quality.iloc[0]) if len(e) else "?"}, {len(e)} equal premuon(s) share its stubs)'
            elif len(near) == 0:
                cause = 'no stub near'
            else:
                bar = near[near.is_barrel == 1]
                c1ok = bar[bar.c1_m == 1]
                etaok = bar[(bar.e1_m == 1) | (bar.e2_m == 1)]
                if len(bar) == 0:
                    cause = 'no barrel-propagated match (endcap branch)'
                elif len(etaok):
                    # stubs whose (fixed) eta agrees with the track are the likely own stubs; they all fail coord1
                    cause = (f'coord1 window (on {len(etaok)} eta-compatible stub(s), coord1 delta '
                             + ', '.join(f'{int(d)}/{int(w)}' for d, w in zip(etaok.c1_d, etaok.c1_r)) + ')')
                elif len(c1ok):
                    cause = 'eta window (coord1 passes only on eta-incompatible stubs)'
                else:
                    cause = 'coord1 window (eta fails too)'
            r['cause'] = cause
        else:
            r['rel_stubs_sim'] = ''
            if len(valid):
                own = simst(a)
                r['rel_stubs_sim'] = '; '.join(
                    f'L{int(y.layer)} {"DT" if y.type == 1 else "EC"} wh{int(y.wheel)} sec{int(y.sector)} st{int(y.station)}'
                    + (f' (own reco DT seg in st{int(y.station)}: {"yes" if int(y.station) in own else "no"}'
                       f'; eta test with fixed stub eta: {fixeta(evt, itp, why, y)})' if y.type == 1 else '')
                    for _, y in valid.iterrows())
    rows.append(r)
df = pd.DataFrame(rows)
df.to_csv(os.path.join(out, 'summary_per_muon.csv'), index=False)
cols = ['group', 'evt', 'itp', 'pt', 'eta', 'phi', 'q', 'sim_dt_st', 'sim_csc_st', 'own_dtseg_st', 'l1trk', 'rel', 'rel_stubs_sim', 'fix',
        'fix_near_stubs', 'cause']
with open(os.path.join(out, 'summary_per_muon.md'), 'w') as f:
    f.write('| ' + ' | '.join(cols) + ' |\n|' + '---|' * len(cols) + '\n')
    for _, r in df.iterrows():
        f.write('| ' + ' | '.join(str(r.get(c, '')) for c in cols) + ' |\n')
print(df[['group', 'evt', 'itp', 'pt', 'eta', 'sim_dt_st', 'own_dtseg_st', 'cause']].to_string())
print()
print(df.groupby(['group'])['cause'].apply(lambda s: s.str.split(' \\(').str[0].value_counts()).to_string())
