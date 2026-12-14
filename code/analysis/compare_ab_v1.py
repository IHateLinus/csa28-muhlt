#!/usr/bin/env python3
"""muhlt compare-ab v1 (13 Dec 2026): release HLT muons (Path A) against general tracks inside L1 standalone windows
(Path B). Design: studies/compare-ab/2026-12-13-v1/DESIGN.md, with A. Yagil's decisions of 13 Dec 17:13 PT.

Definitions
  truth muons     every tp_* entry (signal-interaction muon TrackingParticles, pT > 0.5 GeV, written by the producer).
  denominator     tp_pt > 2, |tp_eta| < 2.4, production radius hypot(tp_vx, tp_vy) < 1 cm.
  region          truth |eta|: barrel < 0.83, overlap 0.83-1.24, endcap 1.24-2.4.
  mother group    |tp_motherId| 23, 24 or 15 -> 'WZtau'; a b or c hadron (|id| with hundreds or thousands digit 4 or 5,
                  excluding 1 to 100) -> 'bc'; everything else -> 'other' (includes 13: a muon whose generator mother is
                  a muon copy, true origin not stored in the ntuple; 990 particle gun; 0 no generator particle).
  Path A objects  every hltPhase2L3Muons entry (l3_pt, l3_eta, l3_phi), no cut.
  Path B objects  general tracks with pT > 2 and a position on the surface, inside the windows of at least one prompt
                  (kind == 0, pT > 0) L1 SA of the list, counted once per track. Windows and surfaces: copied from
                  sa_choice_v8.py (constants imported from it, the in-window block copied into in_windows()).
                    'Brel'  list l1sa (release), surfaces bmtf MB1, emtf ME2, omtf ME2 with MB1 fallback.
                    'Bfix'  list l1sb (probe-v10: fixed list with duplicate removal), same surfaces. "chosen setup".
                    'Brel_me2only' l1sa with omtf ME2 only (no fallback), side column only, to show the effect of the
                    fallback on the release list.
  found (dR)      an object within dR < 0.05 of the truth muon (truth eta, phi at the vertex; object eta, phi at the
                  vertex: l3 eta, phi, track eta, phi).
  found (link)    Path B only: tp_trk >= 0 and that track is a Path B object.
  best match      the nearest object in dR; its reco pT is used for the turn-on (found and best-match pT > threshold).
  object class    each object takes the nearest truth muon (all tp_*, any radius, any pT) within dR < 0.05. Of all objects
                  of one path taking the same truth muon, the nearest is primary and the others are 'duplicate'. Primary:
                  'matched prompt' when the truth muon has r < 1 cm and mother group != bc, else 'matched
                  nonprompt-or-bc' (subclass r>=1cm or bc). No truth muon within 0.05: 'extra'. Pileup muons are not in
                  tp_*, so objects from pileup muons are extras for both paths.

usage: compare_ab_v1.py repro <outdir>      reproduce sa_choice_v8 R1 found counts (l1sb, fallback, SingleMuPt10)
       compare_ab_v1.py build <outdir>      per_muon_<sample>.csv, per_object.csv, dr_values
       compare_ab_v1.py report <outdir>     efficiency.csv, extras.csv, one_path_only.csv, dr_table.csv, plots
Reads only. Deletes nothing.
"""
import sys, os, csv, glob
import numpy as np
import awkward as ak
import uproot

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sa_choice_v8 import dphi, WIN_DETA, WIN_DPHI, FAM, REF_OF_TF, TRK_PT_MIN, SA_TRUTH_DR  # noqa: E402

P10 = '/ceph/users/yagil/muhlt/probe-v10'
SAMPLES = os.environ.get('COMPARE_AB_SAMPLES', 'singlemupt10,singlemupt100,zmm,ttbar,bstomumu').split(',')  # minbias run 13 Dec 19:00
SNAME = {'singlemupt10': 'SingleMuPt10', 'singlemupt100': 'SingleMuPt100', 'zmm': 'ZMM', 'ttbar': 'TTbar',
         'bstomumu': 'BsToMuMu', 'minbias': 'MinBias'}
DR_FOUND = 0.05
TP_PT_MIN, TP_ETA_MAX, TP_R_MAX = 2.0, 2.4, 1.0
REG = [('barrel', 0.0, 0.83), ('overlap', 0.83, 1.24), ('endcap', 1.24, 2.4)]
BLISTS = {'Brel': ('l1sa', 'fallback'), 'Bfix': ('l1sb', 'fallback'), 'Brel_me2only': ('l1sa', 'me2only')}
SA_COLS = ('pt', 'eta', 'phi', 'tf', 'kind')
BR = (['run', 'lumi', 'evt', 'l3_pt', 'l3_eta', 'l3_phi', 'trk_pt', 'trk_eta', 'trk_phi', 'trk_mb1_phi', 'trk_me2_phi',
       'trk_tp', 'tp_pt', 'tp_eta', 'tp_phi', 'tp_vx', 'tp_vy', 'tp_motherId', 'tp_trk']
      + [f'tp_{s}_{c}' for s in ('dt1', 'dt2', 'csc1', 'csc2') for c in ('eta', 'phi')]
      + [f'{p}_{c}' for p in ('l1sa', 'l1sb') for c in SA_COLS])


def region(aeta):
    for name, lo, hi in REG:
        if lo <= aeta < hi:
            return name
    return 'out'


def mother_group(mid):
    m = abs(int(mid))
    if m == 23 or m == 24 or m == 15:
        return 'WZtau'
    if m > 100 and ((m // 100) % 10 in (4, 5) or (m // 1000) % 10 in (4, 5)):
        return 'bc'
    return 'other'


def load(s):
    fs = sorted(glob.glob(f'{P10}/{s}-pre5-pu200-d128-*/probe.root'))
    return ak.concatenate([uproot.open(f)['probe/t'].arrays(BR, library='ak') for f in fs]), fs


def sa_dict(e, pre):
    # copied from sa_choice_v8.sa_dict: prompt kind, pT > 0
    k = (np.asarray(e[f'{pre}_kind']) == 0) & (np.asarray(e[f'{pre}_pt']) > 0)
    return {c: np.asarray(e[f'{pre}_{c}'])[k] for c in SA_COLS}


def in_windows(sa, tpt, teta, tmb1, tme2, surf):
    """Copied from sa_choice_v8.py main(), block 'for sf in ...: inw = ...' (windows and surfaces unchanged)."""
    nsa = len(sa['pt'])
    inw = np.zeros((nsa, len(tpt)), dtype=bool)
    for j in range(nsa):
        tf = int(sa['tf'][j])
        if FAM[tf] == 'bmtf':
            sp = tmb1
        elif FAM[tf] == 'emtf':
            sp = tme2
        elif surf == 'me2only':
            sp = tme2
        else:
            sp = np.where(tme2 > -900, tme2, tmb1)
        ok = (tpt > TRK_PT_MIN) & (sp > -900)
        inw[j] = ok & (np.abs(sa['eta'][j] - teta) < WIN_DETA[tf]) & (np.abs(dphi(sa['phi'][j], sp)) < WIN_DPHI)
    return inw


def truth_dr(sa, j, ref):
    """Copied from sa_choice_v8.py main().truth_dr (R1 truth rule, used only for the reproduction check)."""
    stations = REF_OF_TF[int(sa['tf'][j])]
    if stations == ['dt1'] and ref['dt1'][0] < -900:
        stations = ['dt2']
    best = np.inf
    for st in stations:
        if ref[st][0] > -900:
            best = min(best, float(np.hypot(sa['eta'][j] - ref['vtx'][0], dphi(sa['phi'][j], ref[st][1]))))
    return best


def repro(outdir):
    a, fs = load('singlemupt10')
    res = {}
    for ie in range(len(a)):
        e = a[ie]
        sa = sa_dict(e, 'l1sb')
        tpt = np.asarray(e.trk_pt); teta = np.asarray(e.trk_eta)
        inw = in_windows(sa, tpt, teta, np.asarray(e.trk_mb1_phi), np.asarray(e.trk_me2_phi), 'fallback')
        for t in range(len(e.tp_pt)):
            pt, eta = float(e.tp_pt[t]), float(e.tp_eta[t])
            r = float(np.hypot(e.tp_vx[t], e.tp_vy[t]))
            if not (pt > TP_PT_MIN and abs(eta) < TP_ETA_MAX and r < TP_R_MAX):
                continue
            jt = int(e.tp_trk[t])
            ref = {'vtx': (eta, float(e.tp_phi[t]))}
            for st in ('dt1', 'dt2', 'csc1', 'csc2'):
                ref[st] = (float(e[f'tp_{st}_eta'][t]), float(e[f'tp_{st}_phi'][t]))
            d = [truth_dr(sa, j, ref) for j in range(len(sa['pt']))]
            jb = int(np.argmin(d)) if d and min(d) < SA_TRUTH_DR else -1
            found = int(jb >= 0 and jt >= 0 and bool(inw[jb, jt]))
            for den in ('all', 'with_trk'):
                if den == 'with_trk' and jt < 0:
                    continue
                k = (region(abs(eta)), den)
                n0, f0 = res.get(k, (0, 0))
                res[k] = (n0 + 1, f0 + found)
    out = [f'Reproduction of sa_choice_v8 R1, l1sb probe-v10, fallback surfaces, SingleMuPt10 ({len(a)} events, {fs})',
           'Expected (studies/sa-match/2026-12-13-v8-choice/item3_omtf_fallback.csv, list dedup, rule r1, found_fallback): '
           'overlap 130/134, endcap 391/443 (denominator there: with a truth-matched general track)']
    for k in sorted(res):
        out.append(f'  region {k[0]}, denominator {k[1]}: found {res[k][1]} of {res[k][0]}')
    txt = '\n'.join(out)
    print(txt)
    os.makedirs(outdir, exist_ok=True)
    open(os.path.join(outdir, 'repro_check.txt'), 'w').write(txt + '\n')


def drmat(eta1, phi1, eta2, phi2):
    if len(eta1) == 0 or len(eta2) == 0:
        return np.full((len(eta1), len(eta2)), np.inf)
    return np.hypot(eta1[:, None] - eta2[None, :], dphi(phi1[:, None], phi2[None, :]))


def build(outdir):
    os.makedirs(outdir, exist_ok=True)
    orows = []
    for s in SAMPLES:
        a, fs = load(s)
        print(f'{s}: {len(a)} events from {fs}', flush=True)
        mrows = []
        for ie in range(len(a)):
            e = a[ie]
            tpt = np.asarray(e.trk_pt); teta = np.asarray(e.trk_eta); tphi = np.asarray(e.trk_phi)
            tmb1 = np.asarray(e.trk_mb1_phi); tme2 = np.asarray(e.trk_me2_phi)
            # objects per path: pt, eta, phi, track index (B) or -1 (A)
            obj = {'A': (np.asarray(e.l3_pt, dtype=float), np.asarray(e.l3_eta, dtype=float),
                         np.asarray(e.l3_phi, dtype=float), np.full(len(e.l3_pt), -1))}
            bset = {}
            for p, (pre, surf) in BLISTS.items():
                sa = sa_dict(e, pre)
                inw = in_windows(sa, tpt, teta, tmb1, tme2, surf)
                idx = np.nonzero(inw.any(axis=0))[0] if len(sa['pt']) else np.array([], dtype=int)
                bset[p] = set(idx.tolist())
                obj[p] = (tpt[idx].astype(float), teta[idx].astype(float), tphi[idx].astype(float), idx)
            # truth
            Tpt = np.asarray(e.tp_pt, dtype=float); Teta = np.asarray(e.tp_eta, dtype=float)
            Tphi = np.asarray(e.tp_phi, dtype=float)
            Tr = np.hypot(np.asarray(e.tp_vx), np.asarray(e.tp_vy))
            Tmg = [mother_group(m) for m in e.tp_motherId]
            Ttrk = np.asarray(e.tp_trk)
            den = (Tpt > TP_PT_MIN) & (np.abs(Teta) < TP_ETA_MAX) & (Tr < TP_R_MAX)
            D = {p: drmat(Teta, Tphi, obj[p][1], obj[p][2]) for p in obj}
            for t in np.nonzero(den)[0]:
                jt = int(Ttrk[t])
                row = dict(sample=SNAME[s], event=ie, run=int(e.run), lumi=int(e.lumi), evt=int(e.evt), index=int(t),
                           pt=Tpt[t], eta=Teta[t], phi=Tphi[t], r=float(Tr[t]), region=region(abs(Teta[t])),
                           mother_id=int(e.tp_motherId[t]), mother_group=Tmg[t], has_trk=int(jt >= 0),
                           trk_pt=float(tpt[jt]) if jt >= 0 else np.nan,
                           ceiling=int(jt >= 0 and tpt[jt] > TRK_PT_MIN))
                for p in obj:
                    d = D[p][t]
                    jb = int(np.argmin(d)) if len(d) else -1
                    row[f'mindr_{p}'] = float(d[jb]) if jb >= 0 else np.nan
                    row[f'n_{p}'] = int(np.sum(d < DR_FOUND))
                    row[f'found_{p}'] = int(jb >= 0 and d[jb] < DR_FOUND)
                    row[f'recopt_{p}'] = float(obj[p][0][jb]) if (jb >= 0 and d[jb] < DR_FOUND) else np.nan
                    if p != 'A':
                        row[f'foundlink_{p}'] = int(jt >= 0 and jt in bset[p])
                        row[f'recoptlink_{p}'] = float(tpt[jt]) if (jt >= 0 and jt in bset[p]) else np.nan
                mrows.append(row)
            # per object classes
            for p in obj:
                d = D[p]  # truth x object
                nobj = len(obj[p][0])
                if nobj == 0:
                    continue
                if len(Tpt):
                    near = np.argmin(d, axis=0); dn = d[near, np.arange(nobj)]
                else:
                    near = np.full(nobj, -1); dn = np.full(nobj, np.inf)
                assigned = np.where(dn < DR_FOUND, near, -1)
                for k in range(nobj):
                    t = int(assigned[k])
                    if t < 0:
                        cls, sub = 'extra', 'extra'
                    else:
                        same = np.nonzero(assigned == t)[0]
                        prim = same[np.argmin(dn[same])]
                        if prim != k:
                            cls, sub = 'duplicate', 'duplicate'
                        elif Tr[t] < TP_R_MAX and Tmg[t] != 'bc':
                            cls = 'matched prompt'
                            sub = 'prompt in denominator' if den[t] else 'prompt outside denominator (pT<2 or |eta|>2.4)'
                        else:
                            cls = 'matched nonprompt-or-bc'
                            sub = 'r>=1cm' if Tr[t] >= TP_R_MAX else 'bc mother, r<1cm'
                    orows.append(dict(sample=SNAME[s], event=ie, path=p, pt=obj[p][0][k], eta=obj[p][1][k],
                                      phi=obj[p][2][k], trk_index=int(obj[p][3][k]), cls=cls, subclass=sub,
                                      tp_index=t, dr_tp=float(dn[k]) if np.isfinite(dn[k]) else np.nan,
                                      tp_pt=float(Tpt[t]) if t >= 0 else np.nan,
                                      tp_r=float(Tr[t]) if t >= 0 else np.nan,
                                      tp_mother_group=Tmg[t] if t >= 0 else ''))
        with open(os.path.join(outdir, f'per_muon_{s}.csv'), 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(mrows[0].keys())); w.writeheader(); w.writerows(mrows)
        print(f'{s}: {len(mrows)} denominator truth muons', flush=True)
    with open(os.path.join(outdir, 'per_object.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(orows[0].keys())); w.writeheader(); w.writerows(orows)
    with open(os.path.join(outdir, 'events.csv'), 'w', newline='') as f:
        f.write('sample,n_events\n')
        for s in SAMPLES:
            f.write(f'{SNAME[s]},{sum(uproot.open(x)["probe/t"].num_entries for x in sorted(glob.glob(f"{P10}/{s}-pre5-pu200-d128-*/probe.root")))}\n')
    print(f'per_object.csv: {len(orows)} rows', flush=True)


if __name__ == '__main__':
    mode, od = sys.argv[1], sys.argv[2]
    if mode == 'repro':
        repro(od)
    elif mode == 'build':
        build(od)
    elif mode == 'report':
        from compare_ab_v1_report import report
        report(od)
    else:
        raise SystemExit(f'unknown mode {mode}')
