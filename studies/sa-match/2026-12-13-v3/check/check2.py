#!/usr/bin/env python3
# Independent recomputation for the muhlt SA-matching check. Written from scratch, 13 Dec 2026.
import sys, math
import numpy as np
import uproot

BASE = '/ceph/users/yagil/muhlt/probe-v7/'
SAMPLES = {
    'S': [BASE + 'singlemupt10-pre5-pu200-d128-f1/probe_numEvent100.root'],
    'T': [BASE + 'ttbar-pre5-pu200-d128-f2/probe_numEvent100.root',
          BASE + 'ttbar-pre5-pu200-d128-f3/probe_numEvent100.root'],
}
BR = ['tp_pt', 'tp_eta', 'tp_phi', 'tp_trk', 'tp_vx', 'tp_vy',
      'tp_dt1_eta', 'tp_dt1_phi', 'tp_dt2_eta', 'tp_dt2_phi',
      'tp_csc1_eta', 'tp_csc1_phi', 'tp_csc2_eta', 'tp_csc2_phi',
      'trk_eta', 'trk_mb1_phi', 'trk_me1_phi', 'trk_me2_phi',
      'l1sa_kind', 'l1sa_tf', 'l1sa_pt', 'l1sa_eta', 'l1sa_phi',
      'l1sa_hwpt', 'l1sa_hweta', 'l1sa_hwphi',
      'rsa_hwpt', 'rsa_hweta', 'rsa_hwphi']
TWOPI = 2 * math.pi
REGIONS = ['A', 'B', 'C', 'D']
PTBINS = [(2, 5), (5, 10), (10, 20), (20, 50), (50, math.inf)]


def dphi(a, b):
    x = (a - b + math.pi) % TWOPI - math.pi   # in [-pi, pi)
    if x >= math.pi:
        x -= TWOPI
    return x


def tf_group(tf):
    if tf == 0:
        return 'barrel'
    if tf == 1 or tf == 2:
        return 'overlap'
    if tf == 3 or tf == 4:
        return 'endcap'
    return None


STATIONS = {'barrel': ['dt1'], 'endcap': ['csc2'], 'overlap': ['dt1', 'dt2', 'csc1', 'csc2']}
SURF = {'barrel': 'mb1', 'overlap': 'me2', 'endcap': 'me2'}


def region(aeta):
    if aeta < 0.83:
        return 'A'
    if aeta < 1.24:
        return 'B'
    if aeta < 2.4:
        return 'C'
    return 'D'


def ptbin(pt):
    for lo, hi in PTBINS:
        if lo < pt <= hi:
            return (lo, hi)
    return None


def run(name, files):
    odd = {}
    def note(k, n=1):
        odd[k] = odd.get(k, 0) + n
    stored = 0; rmatched = 0; stored_nodistinct = 0
    stored_ptpos = 0; rmatched_ptpos = 0
    rows = []  # per truth muon: region, pt, best d, best j group, deta, dphis
    nev = 0
    for f in files:
        arr = uproot.open(f)['probe/t'].arrays(BR, library='np')
        n = len(arr['tp_pt'])
        nev += n
        for e in range(n):
            g = {k: np.asarray(arr[k][e]) for k in BR}
            kind, tf = g['l1sa_kind'], g['l1sa_tf']
            for v in set(kind.tolist()):
                if v not in (0, 1): note('l1sa_kind value %d' % v)
            for v in set(tf.tolist()):
                if v not in (0, 1, 2, 3, 4): note('l1sa_tf value %d' % v)
            # ---- rerun check
            rset = set(zip(g['rsa_hwpt'].tolist(), g['rsa_hweta'].tolist(), g['rsa_hwphi'].tolist()))
            sel = [i for i in range(len(kind)) if kind[i] == 0 and tf[i] == 0]
            trip = [(int(g['l1sa_hwpt'][i]), int(g['l1sa_hweta'][i]), int(g['l1sa_hwphi'][i])) for i in sel]
            sset = set(trip)
            stored_nodistinct += len(trip)
            if len(trip) != len(sset): note('events with duplicate stored barrel triplets')
            stored += len(sset); rmatched += len(sset & rset)
            sp = set((int(g['l1sa_hwpt'][i]), int(g['l1sa_hweta'][i]), int(g['l1sa_hwphi'][i])) for i in sel if g['l1sa_pt'][i] > 0)
            stored_ptpos += len(sp); rmatched_ptpos += len(sp & rset)
            # ---- SA list
            sas = [j for j in range(len(kind)) if kind[j] == 0 and g['l1sa_pt'][j] > 0]
            note('prompt SA with pt<=0 (dropped)', sum(1 for j in range(len(kind)) if kind[j] == 0 and not g['l1sa_pt'][j] > 0))
            ntrk = len(g['trk_eta'])
            used = {}
            for t in range(len(g['tp_pt'])):
                pt = float(g['tp_pt'][t])
                if not pt > 2.0:
                    continue
                teta = float(g['tp_eta'][t])
                for st in ('dt1', 'dt2', 'csc1', 'csc2'):
                    he = g['tp_%s_eta' % st][t]; hp = g['tp_%s_phi' % st][t]
                    if (he == -999) != (hp == -999):
                        note('tp %s eta/phi -999 mismatch' % st)
                best = (math.inf, None)
                for j in sas:
                    grp = tf_group(int(tf[j]))
                    if grp is None:
                        continue
                    dmin = math.inf
                    if grp == 'barrel':
                        # v2: DT st1 if the truth muon has DT st1 hits, otherwise DT st2
                        stl = ['dt1'] if g['tp_dt1_eta'][t] != -999 else ['dt2']
                    else:
                        stl = STATIONS[grp]
                    for st in stl:
                        if g['tp_%s_eta' % st][t] == -999:
                            continue
                        de = float(g['l1sa_eta'][j]) - teta
                        dp = dphi(float(g['l1sa_phi'][j]), float(g['tp_%s_phi' % st][t]))
                        dmin = min(dmin, math.sqrt(de * de + dp * dp))
                    if dmin < best[0]:
                        best = (dmin, j)
                d, j = best
                rec = {'prompt': math.hypot(float(g['tp_vx'][t]), float(g['tp_vy'][t])) < 1.0, 'reg': region(abs(teta)), 'pt': pt, 'd': d, 'grp': None, 'deta': None, 'dphis': None}
                if j is not None:
                    rec['grp'] = tf_group(int(tf[j]))
                    if d < 0.1:
                        used[j] = used.get(j, 0) + 1
                    k = int(g['tp_trk'][t])
                    if k >= ntrk:
                        note('tp_trk out of range')
                    elif k >= 0 and d < 0.1:
                        sphi = float(g['trk_%s_phi' % SURF[rec['grp']]][k])
                        if sphi == -999:
                            note('matched (d<0.1) with trk, surface phi -999 [%s]' % rec['grp'])
                        else:
                            rec['deta'] = float(g['l1sa_eta'][j]) - float(g['trk_eta'][k])
                            rec['dphis'] = dphi(float(g['l1sa_phi'][j]), sphi)
                if d == math.inf:
                    note('truth muons with d=inf to every SA (or no SA)')
                rows.append(rec)
            for j, c in used.items():
                if c > 1:
                    note('SA serving >1 truth muon (d<0.1)')
    return nev, stored, rmatched, stored_nodistinct, stored_ptpos, rmatched_ptpos, rows, odd


def qline(x):
    x = np.abs(np.asarray(x, dtype=float))
    if len(x) == 0:
        return 'N=0'
    q = np.quantile(x, [0.68, 0.95, 0.99])
    return 'N=%d q68=%.5f q95=%.5f q99=%.5f max=%.5f' % (len(x), q[0], q[1], q[2], x.max())


for name in sys.argv[1:] or ['S', 'T']:
    nev, st, rm, stnd, stp, rmp, rows, odd = run(name, SAMPLES[name])
    print('=' * 70)
    print('Sample %s  files=%s  events=%d  truth muons pt>2: %d' % (name, SAMPLES[name], nev, len(rows)))
    print('[1] rerun: matched/stored distinct = %d/%d = %.4f  (stored incl. duplicates %d; with l1sa_pt>0 only: %d/%d)'
          % (rm, st, rm / st if st else float('nan'), stnd, rmp, stp))
    for thr in (0.1, 0.2):
        print('[%s] match threshold %.1f' % ('2' if thr == 0.1 else '4', thr))
        for r in REGIONS:
            sub = [x for x in rows if x['reg'] == r]
            subp = [x for x in sub if x['prompt']]
            m = sum(1 for x in sub if x['d'] < thr)
            mp = sum(1 for x in subp if x['d'] < thr)
            print('  region %s: all %d/%d = %s   prompt(r<1cm) %d/%d = %s' % (r, m, len(sub), '%.4f' % (m / len(sub)) if sub else 'n/a',
                  mp, len(subp), '%.4f' % (mp / len(subp)) if subp else 'n/a'))
            if thr == 0.1:
                for b in PTBINS:
                    s2 = [x for x in sub if ptbin(x['pt']) == b]
                    s2p = [x for x in s2 if x['prompt']]
                    m2 = sum(1 for x in s2 if x['d'] < thr)
                    m2p = sum(1 for x in s2p if x['d'] < thr)
                    print('     pt (%g,%g]: all %d/%d   prompt %d/%d' % (b[0], b[1], m2, len(s2), m2p, len(s2p)))
    print('[3] residuals vs general track (matched d<0.1, tp_trk>=0, surface phi != -999)')
    for grp in ('barrel', 'overlap', 'endcap'):
        sub = [x for x in rows if x['d'] < 0.1 and x['grp'] == grp and x['deta'] is not None]
        nmatched = sum(1 for x in rows if x['d'] < 0.1 and x['grp'] == grp)
        print('  %-8s matched=%d used=%d' % (grp, nmatched, len(sub)))
        print('     |deta|  ' + qline([x['deta'] for x in sub]))
        print('     |dphi_s|' + qline([x['dphis'] for x in sub]))
    print('[odd] ' + ('; '.join('%s: %d' % kv for kv in sorted(odd.items())) or 'none'))
