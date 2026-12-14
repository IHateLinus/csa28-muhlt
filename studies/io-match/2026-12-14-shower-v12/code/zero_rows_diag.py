# probe-v12 pilot diagnostic (14 Dec 2026), NOT CHECKED: why many ME1 rows of signal-muon tracks have io_ch_nrh10 == 0.
# Breaks the ME1 rows (track inside the chamber) down by ring and checks, per track, the best ME1 row.
# Also: does the row's chamber have a muon-owned matched segment (io_seg_tp >= 0)?
# usage: python3 zero_rows_diag.py <v12 BsToMuMu root> <v12 MinBias root>
import sys
import uproot, awkward as ak, numpy as np

for f, name in ((sys.argv[1], 'BsToMuMu'), (sys.argv[2], 'MinBias')):
    a = uproot.open(f)['probe/t'].arrays(['io_ch_trk', 'io_ch_det', 'io_ch_st', 'io_ch_ring', 'io_ch_nrh', 'io_ch_nrh10',
                                         'io_ch_edgex', 'io_ch_edgey', 'io_seg_ch', 'io_seg_tp', 'trk_pt', 'trk_tp'])
    print(f'== {name}')
    # all CSC rows: fraction with nrh > 0 by station and ring
    det = ak.to_numpy(ak.flatten(a['io_ch_det'])); st = ak.to_numpy(ak.flatten(a['io_ch_st'])); ring = ak.to_numpy(ak.flatten(a['io_ch_ring']))
    nrh = ak.to_numpy(ak.flatten(a['io_ch_nrh'])); n10 = ak.to_numpy(ak.flatten(a['io_ch_nrh10']))
    ins = ak.to_numpy(ak.flatten((a['io_ch_edgex'] < 0) & (a['io_ch_edgey'] < 0)))
    pt = ak.to_numpy(ak.flatten(a['trk_pt'][a['io_ch_trk']])); tp = ak.to_numpy(ak.flatten(a['trk_tp'][a['io_ch_trk']]))
    evt = np.repeat(np.arange(len(a)), ak.to_numpy(ak.num(a['io_ch_det'])))
    trk = ak.to_numpy(ak.flatten(a['io_ch_trk']))
    # muon-owned segment in the row
    nch = ak.to_numpy(ak.num(a['io_ch_det'])); off = np.repeat(np.concatenate([[0], np.cumsum(nch)[:-1]]), ak.to_numpy(ak.num(a['io_seg_ch'])))
    segrow = ak.to_numpy(ak.flatten(a['io_seg_ch'])) + off
    owned = np.zeros(len(det), bool); owned[segrow[ak.to_numpy(ak.flatten(a['io_seg_tp'])) >= 0]] = True
    anyseg = np.zeros(len(det), bool); anyseg[segrow] = True
    for s in (1, 2, 3, 4):
        for r in sorted(set(ring[(det == 2) & (st == s)])):
            m = (det == 2) & (st == s) & (ring == r) & ins
            print(f'  ME{s}/{r} inside rows {m.sum()}: nrh>0 in {(nrh[m] > 0).sum()}, any matched segment in {anyseg[m].sum()}')
    sel = (det == 2) & (st == 1) & ins & (pt > 2) & (pt < 5) & ((tp >= 0) if name == 'BsToMuMu' else True)
    print(f'  ME1 inside, 2<pT<5{", trk_tp>=0" if name == "BsToMuMu" else ""}: rows {sel.sum()}, nrh10==0 {(n10[sel] == 0).sum()}, '
          f'of these nrh==0 {((n10 == 0) & (nrh == 0) & sel).sum()}, with a muon-owned segment {((n10 == 0) & owned & sel).sum()}, '
          f'with any matched segment {((n10 == 0) & anyseg & sel).sum()}')
    for r in sorted(set(ring[sel])):
        m = sel & (ring == r)
        print(f'    ring {r}: rows {m.sum()}, nrh10==0 {(n10[m] == 0).sum()}, nrh==0 {(nrh[m] == 0).sum()}')
    # per track: best ME1 inside row
    keys = {}
    for i in np.where(sel)[0]:
        k = (evt[i], trk[i]); keys[k] = max(keys.get(k, -1), n10[i])
    v = np.array(list(keys.values()))
    print(f'  per track (best ME1 inside row): tracks {len(v)}, best nrh10 == 0 in {(v == 0).sum()}, median {np.median(v) if len(v) else -1}')
    if name == 'BsToMuMu':
        # rows of signal-muon tracks with nrh10 == 0: any muon-owned segment elsewhere on the same track?
        z = np.where(sel & (n10 == 0))[0]
        tr_has_owned = set(zip(evt[owned], trk[owned]))
        print(f'  zero rows whose track has a muon-owned segment in some chamber: {sum((evt[i], trk[i]) in tr_has_owned for i in z)} of {len(z)}')
        print('  first zero rows: evt trk ring pt nrh edgex edgey (all rows of that track: det st ring nrh10 inside)')
        ex = ak.to_numpy(ak.flatten(a['io_ch_edgex'])); ey = ak.to_numpy(ak.flatten(a['io_ch_edgey']))
        for i in z[:8]:
            others = np.where((evt == evt[i]) & (trk == trk[i]))[0]
            print('   ', evt[i], trk[i], ring[i], round(pt[i], 2), nrh[i], round(ex[i], 1), round(ey[i], 1), '|',
                  [(int(det[j]), int(st[j]), int(ring[j]), int(n10[j]), bool(ins[j])) for j in others if det[j] == 2 or det[j] == 1])
