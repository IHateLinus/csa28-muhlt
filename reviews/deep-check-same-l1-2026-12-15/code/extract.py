"""Deep check, stage 1 (blind): per-file extraction of flat tables from probe v14 ntuples. Independent code.
usage: extract.py <label> <path> <outdir>
Writes <outdir>/<label>__<id>.npz with event, truth, method-A objects (l3_*), L1 tracker muons, tracks pt>2 and their DT/CSC segments."""
import sys, os, numpy as np, uproot, awkward as ak
lab, path, out = sys.argv[1:4]
t = uproot.open(path)['probe/t']
a = t.arrays([b for b in t.keys() if b.split('_')[0] in ('evt','run','lumi','tp','pumu','l3','l1tk','l1tkfix','trk','io')
              and not b.startswith(('trk_mb','trk_me','trk_ots','tp_dt','tp_csc','tp_ots','io_ch_nrh'))])
n = len(a)
fl = lambda x: ak.to_numpy(ak.flatten(x))
evi = lambda x: ak.to_numpy(ak.flatten(ak.broadcast_arrays(np.arange(n), x)[0]))
o = dict(label=lab, evt=ak.to_numpy(a.evt).astype(np.int64), run=ak.to_numpy(a.run), lumi=ak.to_numpy(a.lumi))
for pre, br in (('tp', 'pt eta phi q vx vy vz trk motherId nst_dt nst_csc nl1trk l1trk_pt'), ('pumu', 'pt eta phi q r z bx evt mother'),
                ('l3', 'pt eta phi q type'), ('l1tk', 'pt eta phi q qual nst tp tp_pdg z0'), ('l1tkfix', 'pt eta phi qual nst')):
    o[pre + '_ev'] = evi(a[pre + '_pt'])
    for b in br.split():
        o[f'{pre}_{b}'] = fl(a[f'{pre}_{b}'])
# tracks: keep pt > 2, remember index in event
ntrk = ak.to_numpy(ak.num(a.trk_pt)); toff = np.concatenate([[0], np.cumsum(ntrk)])[:-1]
tpt = fl(a.trk_pt); keep = tpt > 2.0
gidx = np.full(len(tpt), -1); gidx[keep] = np.arange(keep.sum())
o['trk_ev'] = evi(a.trk_pt)[keep]; o['trk_i'] = (np.arange(len(tpt)) - np.repeat(toff, ntrk))[keep]
for b in 'pt eta phi q dxy dz nhits tp any_pdg any_bx any_evt any_pt any_r any_qual any_mudec_r'.split():
    o['trk_' + b] = fl(a['trk_' + b])[keep]
# segments: each io_seg row -> chamber row -> track
seg_ch = a.io_seg_ch
ch = lambda b: fl(a['io_ch_' + b][seg_ch])
sev = evi(a.io_seg_dx); strk_local = ch('trk'); sg = gidx[toff[sev] + strk_local]
det = ch('det'); dx = fl(a.io_seg_dx)
ks = (sg >= 0) & ((det == 1) | (det == 2)) & (np.abs(dx) < 50)
o['seg_trk'] = sg[ks]; o['seg_det'] = det[ks]; o['seg_st'] = ch('st')[ks]; o['seg_ring'] = ch('ring')[ks]; o['seg_chid'] = ch('id')[ks]
for b in 'dx dy pullx pully hasphi haszed tp mask nhit nown dxdz dydz dxdzerr dydzerr'.split():
    o['seg_' + b] = fl(a['io_seg_' + b])[ks]
for b in 'dxdz dydz dxdzerr dydzerr'.split():
    o['seg_ch_' + b] = ch(b)[ks]
o['n_seg_all'] = len(dx); o['n_seg_dropped_trk_pt_le2'] = int((sg < 0).sum())
np.savez_compressed(os.path.join(out, lab + '__' + os.path.basename(path).replace('.root', '.npz')), **o)
print('ok', lab, path, n, int(keep.sum()), int(ks.sum()))
