#!/usr/bin/env python3
"""Validation (14 Dec 2026). The two BsToMuMu RAW files of the stub test v2 are also in probe v13.
Compare probe v13 l1tk (released) with the v2 dump 'stored' and 'a', and l1tkfix with the v2 dump 'b', event by event,
object by object in stored order: pt, eta, phi, charge, number of stations. The v2 dump pt(), eta(), phi() are the P4
values, which differ from phPt, phEta, phPhi (stored in probe v13) by up to about 1e-3, so the v2 side is taken as
hwPt * 0.03125, hwEta * pi/4096, hwPhi * pi/4096 (these reproduce phPt, phEta, phPhi). Only the first 100 events of each
file (ie < 100) are compared, because v2 ran on 100 events.
usage: validate.py <outdir>   Reads out/l1.csv.gz, out/files_used.txt and the v2 csv. Prints the result.
"""
import sys, os
import numpy as np, pandas as pd

V2 = '/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-14-l1-barrel-stub-test-v2/out'
TAGS = {'00916ac8-620f-4370-8ab7-ce7fa6aae2a3': 'BsToMuMu-f1-100', '01be2cce-a64f-4fb8-b8a8-2afccad24c73': 'BsToMuMu-f2-100'}


def main():
    out = sys.argv[1]
    files = [ln.split() for ln in open(f'{out}/files_used.txt') if ln.strip()]
    L = pd.read_csv(f'{out}/l1.csv.gz')
    allok = True
    for ifile, (s, fn) in enumerate(files):
        base = os.path.basename(fn).replace('.root', '')
        if base not in TAGS:
            continue
        tag = TAGS[base]
        d = pd.read_csv(f'{V2}/{tag}/{tag}_tkmu.csv')
        for c13, c2s in (('rel', ('stored', 'a')), ('fix', ('b',))):
            m = L[(L.file == ifile) & (L.coll == c13) & (L.ie < 100)]
            for c2 in c2s:
                r = d[d.coll == c2].copy()
                r['pt'] = r.hwPt * 0.03125
                r['eta'] = r.hwEta * np.pi / 4096
                r['phi'] = r.hwPhi * np.pi / 4096
                nbad, nev = 0, 0
                for ev in sorted(set(m.evt) | set(r.evt)):
                    x = m[m.evt == ev].sort_values('idx')
                    y = r[r.evt == ev].sort_values('idx')
                    nev += 1
                    ok = len(x) == len(y) and np.allclose(x.l1_pt.values, y.pt.values, atol=1e-4) and \
                        np.allclose(x.l1_eta.values, y.eta.values, atol=1e-4) and \
                        np.allclose(x.l1_phi.values, y.phi.values, atol=1e-4) and \
                        (x.l1_q.values == y.charge.values).all() and (x.l1_nst.values == y.nStations.values).all()
                    nbad += 0 if ok else 1
                print(f'{tag} probe-v13 {c13} ({len(m)} objects) vs v2 {c2} ({len(r)} objects): events {nev}, differing {nbad}')
                allok = allok and nbad == 0
    print('ALL OK' if allok else 'DIFFERENCES FOUND')


if __name__ == '__main__':
    main()
