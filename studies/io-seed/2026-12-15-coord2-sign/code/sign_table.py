#!/usr/bin/env python3
"""coord2-sign (15 Dec 2026). Sign agreement between the barrel stub coord2 and the propagated coord2 of the true muon's own
L1 track, for the fixed L1 (fix, released coord2 scale phiBend/256) and the fixed L1 + coord2 scale (c1), by DT wheel and track
charge. NOT CHECKED.

Inputs (one verbose job, 2 BsToMuMu files 00916ac8 + 01be2cce):
  <O>/parsed/sign_matches.csv  parse_tps_log.py output, one row per track x stub test (prop_c2, st_c1, st_c2, c1_m, c2_m, layer ...)
  <O>/sign_stubs.csv           dump_variants.py stubs of fix_tps and c1_tps (etaRegion = wheel, offline_coord1 = global phi)
  probe v13 ntuples of the 2 files (tp_ truth)
Definitions
  true muon     = prompt (production radius < 1 cm) truth muon, pT > 2, |eta| < 1.24 (stub tests in the barrel only).
  its L1 track  = a track of the verbose log in the same event with the same charge, |pt - tp_l1trk_pt| < 0.05 GeV (tp_l1trk_pt is
                  the pT of the L1 track truth-linked to the muon in the ntuple) and dR(track at vertex, truth) < 0.02.
                  FIXME: kinematic stand-in for the L1 track truth link, which the verbose log does not print.
  stub tests    = barrel tests (is_barrel == 1) where coord1 matched (c1_m == 1), stub coord2 read from the log (st_c2).
  wheel         = etaRegion of the stub, found by joining (event, collection, layer, coord1, coord2) to the stub dump.
  own stub      = additionally the stub's global phi (offline_coord1) is within 0.05 rad of the truth muon's sim position at DT
                  station 1 or 2 (tp_dt1_phi, tp_dt2_phi).
  agree / disagree = sign(stub coord2) == / != sign(propagated coord2), both non-zero. zero = either is 0.
usage: sign_table.py <O> <outdir>"""
import sys
import numpy as np, pandas as pd, uproot

O, out = sys.argv[1:3]
P = '/ceph/users/yagil/muhlt/probe-v13-prod-v1/RelValBsToMuMu_14TeV'
FILES = ['00916ac8-620f-4370-8ab7-ce7fa6aae2a3', '01be2cce-a64f-4fb8-b8a8-2afccad24c73']
log = open(f'{out}/sign_table_log.txt', 'w')


def say(*x):
    s = ' '.join(str(y) for y in x)
    print(s); log.write(s + '\n')


def dphi(a, b):
    return (a - b + np.pi) % (2 * np.pi) - np.pi


tr = []
for f in FILES:
    a = uproot.open(f'{P}/{f}.root')['probe/t'].arrays(['evt', 'tp_pt', 'tp_eta', 'tp_phi', 'tp_q', 'tp_vx', 'tp_vy', 'tp_l1trk_pt',
                                                         'tp_dt1_phi', 'tp_dt2_phi'], library='np')
    for ie, e in enumerate(a['evt']):
        for j in range(len(a['tp_pt'][ie])):
            tr.append(dict(file=f[:8], evt=int(e), itp=j, pt=float(a['tp_pt'][ie][j]), eta=float(a['tp_eta'][ie][j]),
                           phi=float(a['tp_phi'][ie][j]), q=int(a['tp_q'][ie][j]), l1pt=float(a['tp_l1trk_pt'][ie][j]),
                           dt1=float(a['tp_dt1_phi'][ie][j]), dt2=float(a['tp_dt2_phi'][ie][j]),
                           r=float(np.hypot(a['tp_vx'][ie][j], a['tp_vy'][ie][j]))))
tr = pd.DataFrame(tr)
assert not tr.duplicated(['evt', 'itp']).any() and tr.groupby('evt').file.nunique().max() == 1, 'event numbers not unique over the 2 files'
mu = tr[(tr.r < 1) & (tr.pt > 2) & (tr.eta.abs() < 1.24) & (tr.l1pt > 0)]
say(f'truth muons {len(tr)}, prompt pT>2 |eta|<1.24 with a linked L1 track {len(mu)}')

m = pd.read_csv(f'{O}/parsed/sign_matches.csv')
m = m[(m.is_barrel == 1) & (m.c1_m == 1)].copy()
m['trk_q'] = m.trk_q.astype(int)
say(f'barrel stub tests with coord1 matched: {len(m)} ({m.coll.value_counts().to_dict()})')

# true muon's track: same event and charge, pT and direction
trk = m[['evt', 'coll', 'itrk', 'trk_q', 'trk_pt', 'trk_phi', 'trk_eta']].drop_duplicates()
j = trk.merge(mu, on='evt')
j = j[(j.trk_q == j.q) & ((j.trk_pt - j.l1pt).abs() < 0.05) & (np.hypot(j.trk_eta - j.eta, dphi(j.trk_phi, j.phi)) < 0.02)]
say(f'log tracks matched to a true muon: {j.groupby("coll").size().to_dict()}; tracks matched to 2 muons: '
    f'{int(j.duplicated(["evt", "coll", "itrk"]).sum())}; muons matched by 2 tracks: {int(j.duplicated(["evt", "coll", "itp"]).sum())}')
j = j.drop_duplicates(['evt', 'coll', 'itrk'])
t = m.merge(j[['evt', 'coll', 'itrk', 'itp', 'q', 'pt', 'eta', 'dt1', 'dt2']], on=['evt', 'coll', 'itrk'])

# wheel and global phi of the stub
s = pd.read_csv(f'{O}/sign_stubs.csv')
s = s[s['type'].isin([1])] if 'type' in s else s
s['coll'] = s['coll'].str.replace('_tps', '', regex=False)
s = s[s.coll.isin(['fix', 'c1'])][['evt', 'coll', 'tfLayer', 'coord1', 'coord2', 'etaRegion', 'offline_coord1', 'type']]
k = s.drop_duplicates(['evt', 'coll', 'tfLayer', 'coord1', 'coord2'])
amb = len(s) - len(k)
t = t.merge(k, left_on=['evt', 'coll', 'layer', 'st_c1', 'st_c2'], right_on=['evt', 'coll', 'tfLayer', 'coord1', 'coord2'], how='left')
say(f'true-muon stub tests {len(t)}, joined to a dump stub {int(t.etaRegion.notna().sum())} (ambiguous stub keys dropped from the dump: {amb})')
t = t[t.etaRegion.notna()].copy()
t['wheel'] = t.etaRegion.astype(int)
t['own'] = ((dphi(t.offline_coord1, t.dt1).abs() < 0.05) | (dphi(t.offline_coord1, t.dt2).abs() < 0.05)).astype(int)
t['diff'] = t.st_c2 - t.prop_c2
t['sign'] = np.select([(t.st_c2 == 0) | (t.prop_c2 == 0), np.sign(t.st_c2) == np.sign(t.prop_c2)], ['zero', 'agree'], 'disagree')
t.to_csv(f'{out}/true_muon_stub_tests.csv', index=False)


def table(d, by):
    g = d.groupby(by)
    r = g.size().rename('n').to_frame()
    for c in ['agree', 'disagree', 'zero']:
        r[c] = g['sign'].apply(lambda x: int((x == c).sum()))
    r['frac_agree_of_nonzero'] = (r.agree / (r.agree + r.disagree)).round(3)
    q = g['diff'].quantile([0.16, 0.5, 0.84]).unstack()
    r['diff_q16'], r['diff_median'], r['diff_q84'] = q[0.16], q[0.5], q[0.84]
    r['diff_mean'] = g['diff'].mean().round(1)
    r['st_c2_median'] = g['st_c2'].median(); r['prop_c2_median'] = g['prop_c2'].median()
    return r


pd.set_option('display.width', 250)
for sel, lab in [(t, 'all coord1-matched barrel stub tests of the true muon track'), (t[t.own == 1], 'own stub only (sim position match)')]:
    say(f'\n=== {lab}')
    for by in [['coll'], ['coll', 'wheel'], ['coll', 'trk_q'], ['coll', 'wheel', 'trk_q'], ['coll', 'layer']]:
        r = table(sel, by)
        r.to_csv(f'{out}/sign_by_{"_".join(by)}{"_own" if lab.startswith("own") else ""}.csv')
        say(r.to_string())
