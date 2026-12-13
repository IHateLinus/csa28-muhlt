#!/usr/bin/env python3
"""muhlt sa-match v8-choice (13 Dec 2026): per-muon and per-SA tables for the choice of the L1 SA list and of duplicate
removal in Path B outside-in, the OMTF surface fallback and the held-out test of the windows.

Asked by A. Yagil 13 Dec 14:36 PT ("for both of the above, show the key plot that defines the choice", "3. agree",
"4. yes for the proposed test. summarize results", "5. agree. both").

Definitions are those of sa_match.py (v6/v7), unchanged except where stated:
  truth muons    signal TrackingParticles in the ntuple with pT > 2 GeV; prompt = production radius < 1 cm.
  SA muons       prompt kind (kind == 0) with pT > 0, of one list:
                   rel      release list l1sa (probe-v9)
                   byp      GMT bypass list l1sb (probe-v9)
                   dedup    bypass + inter-TF stub dedup 0.001 rad, l1sb (probe-v10)
                   kmtfkeep OFFLINE EMULATION on the ntuple: dedup list, but for every KMTF SA removed by the dedup
                            (present in probe-v9 l1sb, absent in probe-v10 l1sb, compared by tf, hwPt, hwEta, hwPhi)
                            the KMTF SA is put back and its OMTF partner is taken out. Partner = the prompt OMTF SA of
                            the dedup list in the same event nearest in |dphi| (stubs are not stored, so the shared-stub
                            pair of the cleaner is approximated by phi; the partner dphi is written to pairs.csv).
  eswap_X, ekeep_X  OFFLINE EMULATION, edge protection of the dedup (added 13 Dec 14:50 PT, see EDGE_X below).
  truth rule R1  SA nearest in dR(SA, truth muon at the SA reference station) < 0.1, deta against the truth eta at the
                 vertex; reference station bmtf DT st1 (DT st2 without DT st1 hits), omtf min over DT st1, DT st2,
                 CSC st1, CSC st2, emtf CSC st2 (sa_match.py step 4). Found under R1 = the true track is inside the
                 windows of that SA.
  rule R2        found = the truth-matched general track is inside the windows of any SA of the list.
  windows        |dphi(SA, track on the surface)| < 0.08, |eta(SA) - eta(track at vertex)| < 0.5 bmtf, 0.1 omtf and emtf,
                 tracks pT > 2 with a position on the surface.
  surface        me2only (current): bmtf MB1, omtf ME2, emtf ME2.
                 fallback (item 3): as me2only, but an omtf SA uses the track at MB1 when the track has no ME2 position.
  loose assoc.   (item 4b only, new) SA nearest in dR among those with |deta(SA, truth vtx)| < 1.0 and |dphi(SA, truth at
                 its reference station)| < 0.3; used to measure deta and dphi to the track without the 0.1 bound of R1.
  phi-only assoc (sa_match.py step 5b) nearest in phi with |dphi(SA, truth at station)| < 0.05, |deta(SA, truth vtx)| < 0.5.
  SA cost        per SA: number of tracks inside its windows; matched under R1 if dR < 0.1 to any truth muon (pT > 2, any
                 production radius), matched under R2 if the truth-matched track of any truth muon is inside its windows.

usage: sa_choice_v8.py <sample> <outdir>
Writes <outdir>/<sample>/muons.csv, sas.csv, events.csv, pairs.csv. Reads only; deletes nothing.
"""
import sys, os, csv, glob
from collections import Counter
import numpy as np
import awkward as ak
import uproot

P9 = '/ceph/users/yagil/muhlt/probe-v9'
P10 = '/ceph/users/yagil/muhlt/probe-v10'
P7 = '/ceph/users/yagil/muhlt/probe-v7'
# events used to choose the windows (item 4). U1: sa-match v2 and v3 (|dphi| < 0.08, |deta| < 0.1, decided 09:52 and
# 09:58 PT), probe-v7 SingleMuPt10 f1 (100 ev) and TTbar f2, f3 (100 ev each). U2: sa-match v4 and v5 (barrel 0.5,
# decided 11:37 PT), all probe-v7 files of that time.
USED = {'u1': {'singlemupt10': ['singlemupt10-pre5-pu200-d128-f1'],
               'ttbar': ['ttbar-pre5-pu200-d128-f2', 'ttbar-pre5-pu200-d128-f3']},
        'u2': {'singlemupt10': ['singlemupt10-pre5-pu200-d128-f1', 'singlemupt10-pre5-pu200-d128-f2to5'],
               'singlemupt100': ['singlemupt100-pre5-pu200-d128-f1to3'],
               'zmm': ['zmm-pre5-pu200-d128-f1to3', 'zmm-pre5-pu200-d128-f4to5'],
               'ttbar': ['ttbar-pre5-pu200-d128-f2', 'ttbar-pre5-pu200-d128-f3'],
               'bstomumu': ['bstomumu-pre5-pu200-d128-f1']}}
TP_PT_MIN = 2.0
TRK_PT_MIN = 2.0
SA_TRUTH_DR = 0.1
WIN_DETA = {0: 0.5, 1: 0.1, 2: 0.1, 3: 0.1, 4: 0.1}
WIN_DPHI = 0.08
FAM = {0: 'bmtf', 1: 'omtf', 2: 'omtf', 3: 'emtf', 4: 'emtf'}
REF_OF_TF = {0: ['dt1'], 1: ['dt1', 'dt2', 'csc1', 'csc2'], 2: ['dt1', 'dt2', 'csc1', 'csc2'], 3: ['csc2'], 4: ['csc2']}
LOOSE_DETA, LOOSE_DPHI = 1.0, 0.3
LISTS = ['rel', 'byp', 'dedup', 'kmtfkeep']
# Edge protection scan (A. Yagil 13 Dec 14:47 PT, "extend a bit the cut beyond the edge for dups?"), OFFLINE EMULATION:
#   eswap_X  start from byp; remove the KMTF SA that the dedup removes, except those with |eta(SA)| > X; for each such
#            kept KMTF SA remove instead its OMTF partner (prompt OMTF SA of byp in the same event nearest in |dphi| of
#            the SA phi values, each at its own station).
#   ekeep_X  as eswap_X but the OMTF partner is not removed.
EDGE_X = [0.5, 0.6, 0.65, 0.7, 0.75, 0.8]
EDGE_LISTS = [f'eswap_{x:.2f}' for x in EDGE_X] + [f'ekeep_{x:.2f}' for x in EDGE_X]
LISTS = LISTS + EDGE_LISTS
SURFS = ['me2only', 'fallback']
SA_COLS = ('pt', 'eta', 'phi', 'tf', 'hwpt', 'hweta', 'hwphi', 'kind')


def dphi(a, b):
    return (a - b + np.pi) % (2 * np.pi) - np.pi


def load(base, s):
    fs = sorted(glob.glob(f'{base}/{s}-pre5-pu200-d128-*/probe*.root'))
    return ak.concatenate([uproot.open(f)['probe/t'].arrays(library='ak') for f in fs]), fs


def used_keys(s):
    out = {}
    for u, d in USED.items():
        keys = set()
        for sub in d.get(s, []):
            for f in glob.glob(f'{P7}/{sub}/probe*.root'):
                t = uproot.open(f)['probe/t'].arrays(['run', 'lumi', 'evt'], library='np')
                keys |= set(zip(t['run'].tolist(), t['lumi'].tolist(), t['evt'].tolist()))
        out[u] = keys
    return out


def sa_dict(e, pre):
    k = (np.asarray(e[f'{pre}_kind']) == 0) & (np.asarray(e[f'{pre}_pt']) > 0)
    return {c: np.asarray(e[f'{pre}_{c}'])[k] for c in SA_COLS}


def cat(d1, i1, d2, i2):
    return {c: np.concatenate([d1[c][i1], d2[c][i2]]) for c in SA_COLS}


def main(s, outdir):
    od = os.path.join(outdir, s)
    os.makedirs(od, exist_ok=True)
    a9, f9 = load(P9, s)
    a10, f10 = load(P10, s)
    assert np.array_equal(ak.to_numpy(a9.evt), ak.to_numpy(a10.evt)) and np.array_equal(ak.to_numpy(a9.run), ak.to_numpy(a10.run))
    assert ak.all(ak.num(a9.tp_pt) == ak.num(a10.tp_pt)) and ak.all(ak.num(a9.trk_pt) == ak.num(a10.trk_pt))
    uk = used_keys(s)
    print(f'{s}: {len(a9)} events, probe-v9 files {f9}, probe-v10 files {f10}; used-event keys u1 {len(uk["u1"])}, u2 {len(uk["u2"])}')
    mrows, srows, erows, prows = [], [], [], []
    for ie in range(len(a9)):
        e, e10 = a9[ie], a10[ie]
        key = (int(e.run), int(e.lumi), int(e.evt))
        erows.append(dict(sample=s, ievt=ie, run=key[0], lumi=key[1], evt=key[2], used_u1=int(key in uk['u1']),
                          used_u2=int(key in uk['u2']), parity=key[2] % 2))
        # SA lists
        L = {'rel': sa_dict(e, 'l1sa'), 'byp': sa_dict(e, 'l1sb'), 'dedup': sa_dict(e10, 'l1sb')}
        b, d = L['byp'], L['dedup']
        kb = [(int(b['tf'][i]), int(b['hwpt'][i]), int(b['hweta'][i]), int(b['hwphi'][i])) for i in range(len(b['pt']))]
        kd = [(int(d['tf'][i]), int(d['hwpt'][i]), int(d['hweta'][i]), int(d['hwphi'][i])) for i in range(len(d['pt']))]
        rem = Counter(kb) - Counter(kd)
        assert not (Counter(kd) - Counter(kb)), 'dedup list has SA not in the bypass list'
        assert all(x[0] == 0 for x in rem.elements()), f'dedup removed a non-KMTF SA {rem}'
        rem_idx, used_rem = [], Counter()
        for i, x in enumerate(kb):
            if used_rem[x] < rem[x]:
                rem_idx.append(i); used_rem[x] += 1
        om = [j for j in range(len(d['pt'])) if int(d['tf'][j]) in (1, 2)]
        partners = set()
        for i in rem_idx:
            if om:
                dd = [abs(dphi(b['phi'][i], d['phi'][j])) for j in om]
                jp = om[int(np.argmin(dd))]
                partners.add(jp)
                prows.append(dict(sample=s, ievt=ie, kmtf_eta=b['eta'][i], kmtf_phi=b['phi'][i], kmtf_pt=b['pt'][i],
                                  omtf_idx=jp, omtf_eta=d['eta'][jp], omtf_phi=d['phi'][jp], omtf_pt=d['pt'][jp],
                                  dphi=float(min(dd)), n_omtf_within_0p1=int(sum(np.array(dd) < 0.1))))
            else:
                prows.append(dict(sample=s, ievt=ie, kmtf_eta=b['eta'][i], kmtf_phi=b['phi'][i], kmtf_pt=b['pt'][i],
                                  omtf_idx=-1, omtf_eta=np.nan, omtf_phi=np.nan, omtf_pt=np.nan, dphi=np.nan, n_omtf_within_0p1=0))
        keep = np.array([j not in partners for j in range(len(d['pt']))], dtype=bool)
        L['kmtfkeep'] = cat(d, keep, b, np.array(rem_idx, dtype=int))
        omb = [j for j in range(len(b['pt'])) if int(b['tf'][j]) in (1, 2)]
        for x in EDGE_X:
            keep_rem = [i for i in rem_idx if abs(b['eta'][i]) > x]
            drop = set(i for i in rem_idx if abs(b['eta'][i]) <= x)
            L[f'ekeep_{x:.2f}'] = cat(b, np.array([j not in drop for j in range(len(b['pt']))], dtype=bool), b, np.array([], dtype=int))
            part = set()
            for i in keep_rem:
                if omb:
                    part.add(omb[int(np.argmin([abs(dphi(b['phi'][i], b['phi'][j])) for j in omb]))])
            L[f'eswap_{x:.2f}'] = cat(b, np.array([(j not in drop) and (j not in part) for j in range(len(b['pt']))], dtype=bool),
                                      b, np.array([], dtype=int))
        # tracks
        tpt = np.asarray(e.trk_pt); teta = np.asarray(e.trk_eta)
        tmb1 = np.asarray(e.trk_mb1_phi); tme2 = np.asarray(e.trk_me2_phi)
        # truth
        ntp = len(e.tp_pt)
        tps = []
        for t in range(ntp):
            pt = float(e.tp_pt[t])
            if pt <= TP_PT_MIN:
                continue
            ref = {'vtx': (float(e.tp_eta[t]), float(e.tp_phi[t]))}
            for st in ('dt1', 'dt2', 'csc1', 'csc2'):
                ref[st] = (float(e[f'tp_{st}_eta'][t]), float(e[f'tp_{st}_phi'][t]))
            tps.append((t, pt, ref, int(e.tp_trk[t]), float(np.hypot(e.tp_vx[t], e.tp_vy[t]))))

        def truth_dr(sa, j, ref):
            stations = REF_OF_TF[int(sa['tf'][j])]
            if stations == ['dt1'] and ref['dt1'][0] < -900:
                stations = ['dt2']
            best = (np.inf, np.nan, np.nan)
            for st in stations:
                if ref[st][0] > -900:
                    de = sa['eta'][j] - ref['vtx'][0]; dp = float(dphi(sa['phi'][j], ref[st][1]))
                    r = float(np.hypot(de, dp))
                    if r < best[0]:
                        best = (r, de, dp)
            return best

        for ln in LISTS:
            sa = L[ln]
            nsa = len(sa['pt'])
            # truth distances, independent of surface
            TD = {}
            for (t, pt, ref, jt, r) in tps:
                TD[t] = [truth_dr(sa, j, ref) for j in range(nsa)]
            for sf in (SURFS if ln not in EDGE_LISTS else ['me2only']):
                inw = np.zeros((nsa, len(tpt)), dtype=bool)
                sphi = np.full((nsa, len(tpt)), -999.)
                for j in range(nsa):
                    tf = int(sa['tf'][j])
                    if FAM[tf] == 'bmtf':
                        sp = tmb1
                    elif FAM[tf] == 'emtf':
                        sp = tme2
                    elif sf == 'me2only':
                        sp = tme2
                    else:
                        sp = np.where(tme2 > -900, tme2, tmb1)
                    sphi[j] = sp
                    ok = (tpt > TRK_PT_MIN) & (sp > -900)
                    inw[j] = ok & (np.abs(sa['eta'][j] - teta) < WIN_DETA[tf]) & (np.abs(dphi(sa['phi'][j], sp)) < WIN_DPHI)
                # per SA cost
                r1m = np.zeros(nsa, bool); r2m = np.zeros(nsa, bool)
                for (t, pt, ref, jt, r) in tps:
                    for j in range(nsa):
                        if TD[t][j][0] < SA_TRUTH_DR:
                            r1m[j] = True
                        if jt >= 0 and inw[j, jt]:
                            r2m[j] = True
                for j in range(nsa):
                    srows.append(dict(sample=s, ievt=ie, list=ln, surf=sf, sa=j, tf=int(sa['tf'][j]), fam=FAM[int(sa['tf'][j])],
                                      pt=float(sa['pt'][j]), eta=float(sa['eta'][j]), phi=float(sa['phi'][j]),
                                      ntrk_in=int(inw[j].sum()), r1_matched=int(r1m[j]), r2_matched=int(r2m[j])))
                # per truth muon
                for (t, pt, ref, jt, r) in tps:
                    row = dict(sample=s, ievt=ie, run=key[0], lumi=key[1], evt=key[2], used_u1=int(key in uk['u1']),
                               used_u2=int(key in uk['u2']), parity=key[2] % 2, tp=t, tp_pt=pt, tp_eta=ref['vtx'][0],
                               tp_phi=ref['vtx'][1], tp_r=r, prompt=int(r < 1.0), has_trk=int(jt >= 0),
                               trk_pt=float(tpt[jt]) if jt >= 0 else np.nan, trk_has_mb1=int(jt >= 0 and tmb1[jt] > -900),
                               trk_has_me2=int(jt >= 0 and tme2[jt] > -900), list=ln, surf=sf)
                    td = TD[t]
                    pas = [j for j in range(nsa) if td[j][0] < SA_TRUTH_DR]
                    jb = min(pas, key=lambda j: td[j][0]) if pas else -1
                    row['r1_n'] = len(pas)
                    row['r1_ntf'] = len({FAM[int(sa['tf'][j])] for j in pas})
                    row['r1_fams'] = '+'.join(sorted({FAM[int(sa['tf'][j])] for j in pas}))
                    row['r1_tf'] = int(sa['tf'][jb]) if jb >= 0 else -1
                    row['r1_sa_eta'] = float(sa['eta'][jb]) if jb >= 0 else np.nan
                    row['r1_found'] = int(jb >= 0 and jt >= 0 and bool(inw[jb, jt]))
                    row['r1_ntrk'] = int(inw[jb].sum()) if jb >= 0 else -1
                    ok_d = jb >= 0 and jt >= 0 and sphi[jb, jt] > -900
                    row['r1_deta_trk'] = float(sa['eta'][jb] - teta[jt]) if (jb >= 0 and jt >= 0) else np.nan
                    row['r1_dphi_trk'] = float(dphi(sa['phi'][jb], sphi[jb, jt])) if ok_d else np.nan
                    ins = [j for j in range(nsa) if jt >= 0 and inw[j, jt]]
                    row['r2_found'] = int(len(ins) > 0)
                    row['r2_nsa'] = len(ins)
                    row['r2_ntf'] = len({FAM[int(sa['tf'][j])] for j in ins})
                    row['r2_fams'] = '+'.join(sorted({FAM[int(sa['tf'][j])] for j in ins}))
                    # loose association (item 4b)
                    la = [j for j in range(nsa) if abs(sa['eta'][j] - ref['vtx'][0]) < LOOSE_DETA
                          and not np.isnan(td[j][2]) and abs(td[j][2]) < LOOSE_DPHI]
                    jl = min(la, key=lambda j: td[j][0]) if la else -1
                    row['la_tf'] = int(sa['tf'][jl]) if jl >= 0 else -1
                    row['la_deta_trk'] = float(sa['eta'][jl] - teta[jt]) if (jl >= 0 and jt >= 0) else np.nan
                    row['la_dphi_trk'] = float(dphi(sa['phi'][jl], sphi[jl, jt])) if (jl >= 0 and jt >= 0 and sphi[jl, jt] > -900) else np.nan
                    row['la_found'] = int(jl >= 0 and jt >= 0 and bool(inw[jl, jt]))
                    # phi-only association (sa_match.py step 5b)
                    pb, bp = -1, 0.05
                    for j in range(nsa):
                        if abs(sa['eta'][j] - ref['vtx'][0]) >= 0.5:
                            continue
                        stations = REF_OF_TF[int(sa['tf'][j])]
                        if stations == ['dt1'] and ref['dt1'][0] < -900:
                            stations = ['dt2']
                        for st in stations:
                            if ref[st][0] > -900 and abs(dphi(sa['phi'][j], ref[st][1])) < bp:
                                pb, bp = j, abs(dphi(sa['phi'][j], ref[st][1]))
                    row['pa_tf'] = int(sa['tf'][pb]) if pb >= 0 else -1
                    row['pa_deta_trk'] = float(sa['eta'][pb] - teta[jt]) if (pb >= 0 and jt >= 0) else np.nan
                    row['pa_dphi_trk'] = float(dphi(sa['phi'][pb], sphi[pb, jt])) if (pb >= 0 and jt >= 0 and sphi[pb, jt] > -900) else np.nan
                    row['pa_found'] = int(pb >= 0 and jt >= 0 and bool(inw[pb, jt]))
                    mrows.append(row)
    for name, rows in (('muons', mrows), ('sas', srows), ('events', erows), ('pairs', prows)):
        if not rows:
            open(os.path.join(od, f'{name}.csv'), 'w').write('')
            continue
        with open(os.path.join(od, f'{name}.csv'), 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader(); w.writerows(rows)
    print(f'{s}: wrote {len(mrows)} muon rows, {len(srows)} SA rows, {len(erows)} events '
          f'(u1 {sum(r["used_u1"] for r in erows)}, u2 {sum(r["used_u2"] for r in erows)}), {len(prows)} dedup pairs')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
