# Diagnostics on top of check.py (reuses its functions)
import sys, math, collections
import numpy as np
import uproot
import awkward as ak
src = open('/tmp/claude-31008/s/599367624097/scratchpad/check-sa-v2/check.py').read().split("\nfor name in sys.argv")[0]
c = {}
exec(src, c)
for name in ('S', 'T'):
    nev, st, rm, stnd, stp, rmp, rows, odd = c['run'](name, c['SAMPLES'][name])
    m = [x for x in rows if x['d'] < 0.1]
    print(name, 'matched d<0.1 but no residual:', dict(collections.Counter(x['grp'] for x in m if x['deta'] is None)))
    print(name, 'region x matched-SA group:', sorted(collections.Counter((x['reg'], x['grp']) for x in m).items()))
    print(name, 'd=inf by region:', sorted(collections.Counter(x['reg'] for x in rows if x['d'] == math.inf).items()))
    print(name, 'finite d>=0.1 by region:', sorted(collections.Counter(x['reg'] for x in rows if 0.1 <= x['d'] < math.inf).items()))
    for f in c['SAMPLES'][name]:
        a = uproot.open(f)['probe/t'].arrays(['tp_pt', 'tp_eta', 'tp_dt1_eta', 'tp_dt2_eta', 'tp_csc1_eta', 'tp_csc2_eta',
                                              'tp_trk', 'l1sa_kind', 'l1sa_tf', 'trk_mb1_phi', 'trk_me2_phi'], library='ak')
        sel = a.tp_pt > 2
        nohit = sel & (a.tp_dt1_eta == -999) & (a.tp_dt2_eta == -999) & (a.tp_csc1_eta == -999) & (a.tp_csc2_eta == -999)
        print('  ', f.split('/')[-2], 'truth pt>2:', ak.sum(sel), 'no hits in all 4 stations:', ak.sum(nohit),
              'of which |eta|>=2.4:', ak.sum(nohit & (abs(a.tp_eta) >= 2.4)),
              'tp_trk<0:', ak.sum(sel & (a.tp_trk < 0)),
              'prompt SA per tf:', dict(sorted(collections.Counter(ak.flatten(a.l1sa_tf[a.l1sa_kind == 0]).tolist()).items())),
              'displaced SA:', ak.sum(a.l1sa_kind == 1),
              'trk mb1 -999: %d/%d' % (ak.sum(ak.flatten(a.trk_mb1_phi) == -999), len(ak.flatten(a.trk_mb1_phi))),
              'trk me2 -999: %d/%d' % (ak.sum(ak.flatten(a.trk_me2_phi) == -999), len(ak.flatten(a.trk_me2_phi))))
