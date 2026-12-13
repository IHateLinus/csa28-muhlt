#!/usr/bin/env python3
# Third independent recomputation (window studies), written from scratch, 13 Dec 2026.
# Usage: check3.py NAME=dir1,dir2 [NAME=...]   (dirs under probe-v7; the probe_numEvent*.root in each is read)
import sys, math, glob, collections
import numpy as np
import uproot

BASE = '/ceph/users/yagil/muhlt/probe-v7/'
BR = ['tp_pt', 'tp_eta', 'tp_phi', 'tp_trk', 'tp_vx', 'tp_vy',
      'tp_dt1_eta', 'tp_dt1_phi', 'tp_dt2_eta', 'tp_dt2_phi',
      'tp_csc1_eta', 'tp_csc1_phi', 'tp_csc2_eta', 'tp_csc2_phi',
      'trk_pt', 'trk_eta', 'trk_mb1_phi', 'trk_me2_phi',
      'l1sa_kind', 'l1sa_tf', 'l1sa_pt', 'l1sa_eta', 'l1sa_phi']
TWOPI = 2 * math.pi
PTBINS = [(2, 5), (5, 10), (10, 20), (20, 50), (50, math.inf)]
GROUPS = ['barrel', 'overlap', 'endcap']
SURF = {'barrel': 'mb1', 'overlap': 'me2', 'endcap': 'me2'}
import os
WETA = {'barrel': float(os.environ['BARREL_WETA']), 'overlap': 0.1, 'endcap': 0.1}  # run 4: barrel W_eta from env (inf allowed)
print('W_eta =', WETA)
WPHI = 0.08


def dphi(a, b):
    x = (a - b + math.pi) % TWOPI - math.pi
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


def ref_stations(grp, g, t):
    """Reference stations of an SA group where truth muon t has hits."""
    if grp == 'barrel':
        if g['tp_dt1_eta'][t] != -999:
            return ['dt1']
        if g['tp_dt2_eta'][t] != -999:
            return ['dt2']
        return []
    if grp == 'endcap':
        cand = ['csc2']
    else:
        cand = ['dt1', 'dt2', 'csc1', 'csc2']
    return [s for s in cand if g['tp_%s_eta' % s][t] != -999]


def ptbin(pt):
    for lo, hi in PTBINS:
        if lo < pt <= hi:
            return (lo, hi)
    return None


def window(g, j, grp):
    """List of (k, dist) of tracks inside SA j's windows."""
    sphi = g['trk_%s_phi' % SURF[grp]]
    se, sp = float(g['l1sa_eta'][j]), float(g['l1sa_phi'][j])
    out = []
    for k in range(len(g['trk_eta'])):
        if not g['trk_pt'][k] > 2 or sphi[k] == -999:
            continue
        de = se - float(g['trk_eta'][k])
        dp = dphi(sp, float(sphi[k]))
        if abs(de) < WETA[grp] and abs(dp) < WPHI:
            out.append((k, math.sqrt(de * de + dp * dp)))
    return out


def files_of(dirs):
    fs = []
    for d in dirs:
        got = sorted(glob.glob(BASE + d + '/probe_numEvent*.root'))
        assert len(got) == 1, (d, got)
        fs += got
    return fs


def run(files):
    A = []   # (grp, pt, true_ok, true_inside, ninside, true_nearest)
    B = []   # (grp, pt, eligible, true_inside)
    odd = collections.Counter()
    nev = 0; ntruth = 0
    for f in files:
        arr = uproot.open(f)['probe/t'].arrays(BR, library='np')
        n = len(arr['tp_pt']); nev += n
        for e in range(n):
            g = {k: np.asarray(arr[k][e]) for k in BR}
            kind, tf = g['l1sa_kind'], g['l1sa_tf']
            sas = [j for j in range(len(kind)) if kind[j] == 0 and g['l1sa_pt'][j] > 0 and tf_group(int(tf[j])) is not None]
            for t in range(len(g['tp_pt'])):
                pt = float(g['tp_pt'][t])
                if not pt > 2.0:
                    continue
                if not math.hypot(float(g['tp_vx'][t]), float(g['tp_vy'][t])) < 1.0:
                    continue
                ntruth += 1
                teta = float(g['tp_eta'][t])
                k_true = int(g['tp_trk'][t])
                # ---- truth rule (as in run 2)
                best = (math.inf, None)
                for j in sas:
                    grp = tf_group(int(tf[j]))
                    for st in ref_stations(grp, g, t):
                        de = float(g['l1sa_eta'][j]) - teta
                        dp = dphi(float(g['l1sa_phi'][j]), float(g['tp_%s_phi' % st][t]))
                        d = math.sqrt(de * de + dp * dp)
                        if d < best[0]:
                            best = (d, j)
                d, j = best
                if j is not None and d < 0.1 and k_true >= 0:
                    grp = tf_group(int(tf[j]))
                    ins = window(g, j, grp)
                    ks = [k for k, _ in ins]
                    true_ok = bool(g['trk_pt'][k_true] > 2 and g['trk_%s_phi' % SURF[grp]][k_true] != -999)
                    if not true_ok:
                        odd['(a) true track fails trk_pt>2 or surface phi -999 [%s]' % grp] += 1
                    tin = k_true in ks
                    tnear = None
                    if tin:
                        dmin = min(x for _, x in ins)
                        dtrue = dict(ins)[k_true]
                        tnear = dtrue <= dmin
                        if sum(1 for _, x in ins if x == dmin) > 1:
                            odd['(a) tie for nearest'] += 1
                    A.append((grp, pt, true_ok, tin, len(ins), tnear))
                # ---- (b) phi-only association
                bb = (math.inf, None)
                for j2 in sas:
                    if not abs(float(g['l1sa_eta'][j2]) - teta) < 0.5:
                        continue
                    grp2 = tf_group(int(tf[j2]))
                    for st in ref_stations(grp2, g, t):
                        adp = abs(dphi(float(g['l1sa_phi'][j2]), float(g['tp_%s_phi' % st][t])))
                        if adp < bb[0]:
                            bb = (adp, j2)
                if bb[1] is not None and bb[0] < 0.05:
                    j2 = bb[1]; grp2 = tf_group(int(tf[j2]))
                    elig = k_true >= 0 and g['trk_pt'][k_true] > 2 and g['trk_%s_phi' % SURF[grp2]][k_true] != -999
                    tin = None
                    if elig:
                        tin = k_true in [k for k, _ in window(g, j2, grp2)]
                    B.append((grp2, pt, elig, tin))
    return nev, ntruth, A, B, odd


def report(name, files):
    nev, ntruth, A, B, odd = run(files)
    print('=' * 78)
    print('Sample %s  files=%s' % (name, files))
    print('events=%d  prompt truth muons pT>2: %d' % (nev, ntruth))
    bins = [('all', None)] + [('(%g,%g]' % b, b) for b in PTBINS]
    print('(a) truth-matched SA (d<0.1), tp_trk>=0. N = all such; true inside requires the true track to pass trk_pt>2 and surface phi != -999')
    print('    %-8s %-9s %12s %10s %8s %6s %10s %12s' % ('group', 'pT', 'trueIn k/N', 'frac', 'meanIn', 'maxIn', 'n(>1 in)', 'nearest k/kIn'))
    for grp in GROUPS:
        for lab, b in bins:
            s = [x for x in A if x[0] == grp and (b is None or ptbin(x[1]) == b)]
            if not s:
                print('    %-8s %-9s %12s' % (grp, lab, '0/0'))
                continue
            k = sum(1 for x in s if x[3]); nin = [x[4] for x in s]
            near = sum(1 for x in s if x[3] and x[5])
            print('    %-8s %-9s %12s %10.4f %8.3f %6d %10d %12s' % (grp, lab, '%d/%d' % (k, len(s)), k / len(s),
                  np.mean(nin), max(nin), sum(1 for v in nin if v > 1), '%d/%d' % (near, k)))
    print('(b) phi-only association. N = associated with tp_trk>=0, trk_pt>2, surface phi != -999 (assoc = all associated)')
    print('    %-8s %-9s %12s %10s %8s' % ('group', 'pT', 'trueIn k/N', 'frac', 'assoc'))
    for grp in GROUPS:
        for lab, b in bins:
            s = [x for x in B if x[0] == grp and (b is None or ptbin(x[1]) == b)]
            se = [x for x in s if x[2]]
            k = sum(1 for x in se if x[3])
            print('    %-8s %-9s %12s %10s %8d' % (grp, lab, '%d/%d' % (k, len(se)), '%.4f' % (k / len(se)) if se else 'n/a', len(s)))
    print('[odd] ' + ('; '.join('%s: %d' % kv for kv in sorted(odd.items())) or 'none'))
    sys.stdout.flush()


for arg in sys.argv[1:]:
    name, dirs = arg.split('=')
    report(name, files_of(dirs.split(',')))
