#!/usr/bin/env python3
"""l1-fix-misses (muhlt, 14 Dec 2026). Per truth muon: its L1 track, the GMT stubs tested against it in released and fixed
L1, the propagated position and window, which condition fails, the premuon and the cleaning. NOT CHECKED.

Inputs (all written by this study)
  out/chosen.csv                 the muons studied (make_event_lists.py)
  out/<job>/<job>_tttrk.csv      L1 tracks (dump_misses.py); <job>_stubs.csv GMT stubs; <job>_tkmu.csv tracker muons
  out/<job>/<job>_matches.csv    every track x stub test of TPSAlgorithm::match (parse_tps_log.py); _tracks.csv; _clean.csv
  probe v13 ntuple (tp_l1trk_pt, tp_q, l1tk / l1tkfix) for the muon's L1 track and the validation.
The muon's L1 track. The L1 track whose momentum().perp() equals tp_l1trk_pt of the ntuple (|diff| < 1e-4 GeV; the ntuple
  takes the largest-pT L1 track truth-matched to the muon by TTTrackAssociationMap). Its signed RinvBits equals the curvature
  of the GMT converted track (TrackConverter.cc line 18), which gives its row in _tracks.csv and _matches.csv.
Units. coord in stub units of 2 pi / 1024 = 0.00614 rad, eta in stub units of 0.0246 (track eta / 32, TPSAlgorithm.cc 405-406).
Outputs out/per_muon.csv (one row per muon and collection), out/per_muon_stubs.csv (one row per stub test of the muon's track,
  with the stub's wheel, sector, station, type, etaQuality, offline values), out/validation.txt, out/detail.txt (readable).
usage: analyze_misses.py <outdir>
"""
import sys, os
import numpy as np, pandas as pd, uproot

out = sys.argv[1]
NT = '/ceph/users/yagil/muhlt/probe-v13-prod-v1/RelValBsToMuMu_14TeV/'
ch = pd.read_csv(os.path.join(out, 'chosen.csv'))
jobs = {'lost': 'lost', 'miss2st v2 file': 'miss', 'miss2st random': 'miss'}
T = {}
for j in ['lost', 'miss']:
    T[j] = {k: pd.read_csv(os.path.join(out, j, f'{j}_{k}.csv')) for k in ['tttrk', 'stubs', 'tkmu', 'matches', 'tracks', 'clean']}

# ---------------- validation: rerun (a) = stored; rerun (a), (b) = ntuple l1tk, l1tkfix, event by event
val = []
for j in ['lost', 'miss']:
    tk = T[j]['tkmu']
    for evt, g in tk.groupby('evt'):
        s = g[g.coll == 'stored'][['hwPt', 'hwEta', 'hwPhi', 'hwQual', 'nStations']].values
        a = g[g.coll == 'a'][['hwPt', 'hwEta', 'hwPhi', 'hwQual', 'nStations']].values
        ok_sa = s.shape == a.shape and (s == a).all()
        val.append(f'{j} evt {evt}: stored == rerun (a) {ok_sa} ({len(s)} tk muons)')
        if not ok_sa:
            val.append('  MISMATCH stored vs a')
val_nt = []
ntcache = {}
for rawid, g in ch.groupby('rawid'):
    a = uproot.open(NT + rawid + '.root')['probe/t'].arrays(
        ['evt', 'tp_pt', 'tp_eta', 'tp_phi', 'tp_vx', 'tp_vy', 'tp_l1trk_pt', 'tp_q', 'l1tk_tp', 'l1tkfix_tp', 'l1tkfix_tp_pdg', 'l1tk_pt', 'l1tk_eta', 'l1tk_phi', 'l1tkfix_pt', 'l1tkfix_eta', 'l1tkfix_phi'], library='np')
    for ie in sorted(set(g.ie)):
        ntcache[(rawid, ie)] = {k: a[k][ie] for k in a}
for (rawid, ie), d in ntcache.items():
    j = 'lost' if ((ch.rawid == rawid) & (ch.ie == ie) & (ch.why_chosen == 'lost')).any() else 'miss'
    tk = T[j]['tkmu']
    for coll, br in [('a', 'l1tk'), ('b', 'l1tkfix')]:
        g = tk[(tk.evt == d['evt']) & (tk.coll == coll)]
        # ntuple stores phPt() = hwPt * LSBpt (0.03125)
        x = np.sort(np.round(g.hwPt.values * 0.03125, 3))
        y = np.sort(np.round(np.asarray(d[br + '_pt'], dtype=float), 3))
        ok = len(x) == len(y) and np.allclose(x, y, atol=2e-3)
        val_nt.append(f'{rawid} evt {d["evt"]} rerun ({coll}) pt list == ntuple {br}: {ok} ({len(x)} vs {len(y)})')
with open(os.path.join(out, 'validation.txt'), 'w') as f:
    f.write('\n'.join(val + val_nt) + '\n')
print('\n'.join(val + val_nt))


def signed15(x):
    x = int(x)
    return x - 32768 if x >= 16384 else x


rows, srows, lines, comp = [], [], [], []
for _, m in ch.iterrows():
    j = jobs[m.why_chosen]
    d = ntcache[(m.rawid, m.ie)]
    l1pt = float(d['tp_l1trk_pt'][m.itp])
    tt = T[j]['tttrk']; tt = tt[tt.evt == m.evt]
    cand = tt[(tt.pt - l1pt).abs() < 1e-4]
    if len(cand) > 1:
        # FIXME-free tie break, stated in the output: two L1 tracks with the same pt; take the one nearest the truth direction
        dr = np.hypot(cand.eta - m.eta, np.angle(np.exp(1j * (cand.phi - m.phi))))
        lines.append(f'  NOTE {len(cand)} L1 tracks with pt {l1pt:.4f}; taking the one nearest the truth direction (dR '
                     + ', '.join(f'{x:.3f}' for x in dr) + ')')
        cand = cand.iloc[[int(np.argmin(dr.values))]]
    head = (f'=== {m.why_chosen}{" (also miss2st)" if m.also_miss2st else ""}  evt {m.evt} ({m.rawid[:8]} entry {m.ie}) tp {m.itp}: '
            f'pt {m.pt:.3f} eta {m.eta:+.3f} phi {m.phi:+.3f} q {m.q:+d}  rprod {m.rprod:.3f} cm  sim DT st {m.nst_dt} CSC st '
            f'{m.nst_csc}  own DT seg st {m.dtseg_st if m.dtseg_st == m.dtseg_st else "none"}  nl1trk {m.nl1trk}')
    lines.append(head)
    if len(cand) != 1:
        lines.append(f'  L1 track: {len(cand)} candidates with pt {l1pt:.4f} (tp_l1trk_pt). FIXME no unique L1 track')
        for coll in ['rel', 'fix']:
            rows.append(dict(why=m.why_chosen, evt=m.evt, itp=m.itp, coll=coll, l1trk='none' if l1pt < 0 else 'ambiguous'))
        continue
    t = cand.iloc[0]
    curv = signed15(t.RinvBits)
    lines.append(f'  L1 track idx {t.idx}: pt {t.pt:.3f} eta {t.eta:+.3f} phi {t.phi:+.3f} nstubs {t.nstubs} z0 {t.z0:+.2f} '
                 f'phiSector {t.phiSector} curvature {curv}  GMT input (pt >= 2, >= 4 stubs) {t.gmt_input}')
    st = T[j]['stubs']
    for coll, scoll, tcoll in [('rel', 'a_tps', 'a'), ('fix', 'b_tps', 'b')]:
        tr = T[j]['tracks']; tr = tr[(tr.evt == m.evt) & (tr.coll == coll) & (tr.curv == curv)
                                      & ((tr.hweta * 2 * np.pi / 8192 - t.eta).abs() < 0.02)]  # LSBeta, Constants.h line 94
        r = dict(why=m.why_chosen, also_miss2st=m.also_miss2st, rawid=m.rawid, evt=m.evt, itp=m.itp, pt=m.pt, eta=m.eta,
                 phi=m.phi, q=m.q, nst_dt=m.nst_dt, nst_csc=m.nst_csc, dtseg_st=m.dtseg_st, coll=coll, l1trk_idx=t.idx,
                 l1trk_pt=t.pt, l1trk_eta=t.eta, l1trk_phi=t.phi, gmt_input=t.gmt_input, n_conv=len(tr))
        tkm = T[j]['tkmu']; tkm = tkm[(tkm.evt == m.evt) & (tkm.coll == tcoll) & (tkm.trk_idx == t.idx)]
        r['final_tkmu'] = len(tkm)
        r['final_nst'] = tkm.nStations.iloc[0] if len(tkm) else ''
        if len(tr) != 1:
            lines.append(f'  [{coll}] converted track rows found: {len(tr)} (no stubs in its nonant, or not a GMT input)')
            rows.append(r); continue
        tr = tr.iloc[0]
        r.update(itrk=tr.itrk, hwpt=tr.hwpt, hweta=tr.hweta, hwphi=tr.hwphi, ntested=tr.ntested, premu_valid=tr.premu_valid,
                 premu_quality=tr.premu_quality)
        mt = T[j]['matches']; mt = mt[(mt.evt == m.evt) & (mt.coll == coll) & (mt.itrk == tr.itrk)]
        sg = st[(st.evt == m.evt) & (st['coll'] == scoll)]
        lines.append(f'  [{coll}] converted track #{tr.itrk}: hw pt {tr.hwpt} eta {tr.hweta} (stub units {int(tr.hweta / 32)}) '
                     f'phi {tr.hwphi}; {tr.ntested} stubs tested; premuon valid {tr.premu_valid} quality {tr.premu_quality}; '
                     f'final tk muon on this track {len(tkm)}' + (f' (nStations {r["final_nst"]})' if len(tkm) else ''))
        nmatch = 0
        for _, x in mt.iterrows():
            s = sg[(sg.tfLayer == x.layer) & (sg.coord1 == x.st_c1) & (sg.coord2 == x.st_c2) & (sg.eta1 == x.st_eta1) & (sg.eta2 == x.st_eta2)]
            sd = s.iloc[0] if len(s) else None
            near = x.c1_d < 31
            valid = x.gq > 0
            nmatch += int(valid)
            sr = dict(why=m.why_chosen, evt=m.evt, itp=m.itp, coll=coll, layer=x.layer, is_barrel=x.is_barrel,
                      prop_c1=x.prop_c1, sig_c1=x.sig_c1, prop_c2=x.prop_c2, sig_c2=x.sig_c2, prop_eta=x.prop_eta,
                      sig_eta1=x.sig_eta1, sig_eta2=x.sig_eta2, st_c1=x.st_c1, st_c2=x.st_c2, st_eta1=x.st_eta1,
                      st_eta2=x.st_eta2, c1_m=x.c1_m, c1_d=x.c1_d, c1_r=x.c1_r, c2_m=x.c2_m, c2_d=x.c2_d, c2_r=x.c2_r, e1_m=x.e1_m, e1_d=x.e1_d,
                      e1_r=x.e1_r, e2_m=x.e2_m, e2_d=x.e2_d, e2_r=x.e2_r, gq=x.gq, n_stub_rows=len(s))
            if sd is not None:
                sr.update(type=sd.type, wheel=sd.etaRegion, sector=sd.phiRegion, station=sd.depth, quality=sd.quality,
                          etaQuality=sd.etaQuality, off_phi=sd.offline_coord1, off_eta1=sd.offline_eta1, off_eta2=sd.offline_eta2,
                          address=sd.address)
            srows.append(sr)
            if near or valid:
                kind = ('DT' if sd is not None and sd.type == 1 else 'EC') if sd is not None else '?'
                where = (f'{kind} wh {sd.etaRegion} sec {sd.phiRegion} st {sd.depth} etaQ {sd.etaQuality}' if sd is not None else 'stub ?')
                lines.append(f'    L{x.layer} barrelprop {x.is_barrel} {where}: c1 stub {x.st_c1} prop {x.prop_c1} d {x.c1_d}/{x.c1_r} m{x.c1_m}'
                             f' | c2 stub {x.st_c2} prop {x.prop_c2} d {x.c2_d}/{x.c2_r} m{x.c2_m}'
                             f' | eta1 stub {x.st_eta1} d {x.e1_d}/{x.e1_r} m{x.e1_m} | eta2 stub {x.st_eta2} d {x.e2_d}/{x.e2_r} m{x.e2_m}'
                             f' | prop eta {x.prop_eta} | q {x.gq}')
        r['n_valid_matches'] = nmatch
        # cleaning
        cl = T[j]['clean']; cl = cl[(cl.evt == m.evt) & (cl.coll == coll) & (cl.hwpt == tr.hwpt) & (cl.hweta == tr.hweta) & (cl.hwphi == tr.hwphi)]
        if len(cl):
            c = cl.iloc[0]
            r['clean'] = c.decision
            ids = [c.id0, c.id1, c.id2, c.id3, c.id4]
            r['premu_ids'] = ' '.join(str(i) for i in ids)
            lines.append(f'    premuon stub IDs {ids} quality {c.quality}: {c.decision} in cleanAll')
            if c.decision == 'discarded':
                allc = T[j]['clean']; allc = allc[(allc.evt == m.evt) & (allc.coll == coll)]
                for _, o in allc.iterrows():
                    oid = [o.id0, o.id1, o.id2, o.id3, o.id4]
                    shared = [k for k in range(5) if ids[k] != 4095 and ids[k] == oid[k]]
                    if shared and not (o.hwpt == c.hwpt and o.hweta == c.hweta and o.hwphi == c.hwphi):
                        # is the other premuon's track near a truth muon of the event (ntuple tp_, pT > 0.5)?
                        tpe, tpp, tpt = np.asarray(d['tp_eta']), np.asarray(d['tp_phi']), np.asarray(d['tp_pt'])
                        drs = np.hypot(tpe - o.eta, np.angle(np.exp(1j * (tpp - o.phi)))) if len(tpe) else np.array([9.])
                        k = int(np.argmin(drs))
                        tru = (f'nearest truth muon tp {k} pt {tpt[k]:.2f} dR {drs[k]:.3f}' if len(tpe) else 'no truth muon')
                        same = (k == m.itp and drs[k] < 0.05)
                        lines.append(f'      shares layers {shared} with premuon pt {o.pt} eta {o.eta} phi {o.phi} quality {o.quality} '
                                     f'({o.decision}); {tru}' + (' = THIS muon' if same else ''))
                        comp.append(dict(why=m.why_chosen, evt=m.evt, itp=m.itp, coll=coll, own_quality=c.quality, other_pt=o.pt,
                                         other_eta=o.eta, other_phi=o.phi, other_quality=o.quality, other_decision=o.decision,
                                         shared_layers=' '.join(map(str, shared)), other_near_tp=k if len(tpe) else -1,
                                         other_near_tp_pt=tpt[k] if len(tpe) else '', other_near_tp_dr=drs[k],
                                         other_is_this_muon=int(same)))
        rows.append(r)
    lines.append('')
pd.DataFrame(rows).to_csv(os.path.join(out, 'per_muon.csv'), index=False)
pd.DataFrame(srows).to_csv(os.path.join(out, 'per_muon_stubs.csv'), index=False)
pd.DataFrame(comp).to_csv(os.path.join(out, 'cleaning_competitors.csv'), index=False)
open(os.path.join(out, 'detail.txt'), 'w').write('\n'.join(lines) + '\n')
print('\n'.join(lines))
