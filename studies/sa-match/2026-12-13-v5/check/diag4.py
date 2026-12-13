# Print the S100 barrel case(s) where the true track is outside even with no eta cut (reuses check4.py functions)
import os, math
os.environ['BARREL_WETA'] = 'inf'
src = open('/tmp/claude-31008/s/599367624097/scratchpad/check-sa-v2/check4.py').read().split("\nfor arg in sys.argv")[0]
c = {}
exec(src, c)
import uproot, numpy as np
f = c['files_of'](['singlemupt100-pre5-pu200-d128-f1to3'])[0]
arr = uproot.open(f)['probe/t'].arrays(c['BR'], library='np')
for e in range(len(arr['tp_pt'])):
    g = {k: np.asarray(arr[k][e]) for k in c['BR']}
    for j in range(len(g['l1sa_kind'])):
        if g['l1sa_kind'][j] != 0 or g['l1sa_tf'][j] != 0 or not g['l1sa_pt'][j] > 0:
            continue
        for t in range(len(g['tp_pt'])):
            k = int(g['tp_trk'][t])
            if k < 0 or not g['tp_pt'][t] > 2:
                continue
            st = c['ref_stations']('barrel', g, t)
            if not st:
                continue
            de = float(g['l1sa_eta'][j]) - float(g['tp_eta'][t])
            dp = c['dphi'](float(g['l1sa_phi'][j]), float(g['tp_%s_phi' % st[0]][t]))
            if abs(dp) > 0.05 and math.hypot(de, dp) > 0.1:
                continue
            sp = g['trk_mb1_phi'][k]
            dps = c['dphi'](float(g['l1sa_phi'][j]), float(sp)) if sp != -999 else None
            if dps is None or abs(dps) >= 0.08:
                print('event', e, 'SA', j, 'l1sa_pt %.1f eta %.3f phi %.4f' % (g['l1sa_pt'][j], g['l1sa_eta'][j], g['l1sa_phi'][j]),
                      '| tp', t, 'pt %.1f eta %.3f q? st %s st_phi %.4f' % (g['tp_pt'][t], g['tp_eta'][t], st[0], g['tp_%s_phi' % st[0]][t]),
                      '| d_truthrule %.4f dphi_st %.4f' % (math.hypot(de, dp), dp),
                      '| trk', k, 'pt %.1f mb1_phi %s dphi_mb1 %s' % (g['trk_pt'][k], sp, dps))
