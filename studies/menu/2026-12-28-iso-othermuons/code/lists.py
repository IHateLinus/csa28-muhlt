# Job lists at one moment: ours full_obj and full_tr, release full_tr, jobs present in all three. usage: lists.py -> lists/jobs.txt "sample number objOurs", lists/tr-<menu>-<part>.txt for extract.py
# Existing npz files of the master's pre7-rates-2026-12-28/evt are linked, not remade.
import os, re, glob, time, collections
W = '/ceph/users/yagil/muhlt/muon-iso-2026-12-28'; B = '/ceph/cms/store/user/avi/csa28/pre7-full-v1'; X = '/ceph/users/yagil/hltmenu/pre7-rates-2026-12-28/evt'
TAG = {'minbias': 'minbias', 'qcd20To30': 'qcd20', 'qcd30To50': 'qcd30', 'qcd50To80': 'qcd50', 'qcd80To120': 'qcd80', 'qcd120To170': 'qcd120', 'qcd170To300': 'qcd170', 'qcd300To470': 'qcd300', 'qcd470To600': 'qcd470', 'qcd600ToInf': 'qcd600', 'ttbar': 'tt', 'etabjpsi': 'etab'}
F = collections.defaultdict(dict)
for f in glob.glob(B + '/*/pre7full_v1_full_*/*/*/full_*.root'):
    m = re.search(r'pre7full_v1_full_(rel|ours)_([^/]+)/[^/]+/\d+/full_(tr|obj)_(\d+)\.root', f)
    if not m or m[2] not in TAG or time.time() - os.path.getmtime(f) < 180: continue
    F[m[1], m[3]][TAG[m[2]], int(m[4])] = f
J = sorted(F['ours', 'obj'].keys() & F['ours', 'tr'].keys() & F['rel', 'tr'].keys()); os.makedirs(W + '/lists', exist_ok=True)
open(W + '/lists/jobs.txt', 'w').writelines('%s %d %s\n' % (s, n, F['ours', 'obj'][s, n]) for s, n in J)
todo = {m: [] for m in ('rel', 'ours')}
for m in todo:
    for s, n in J:
        o = '%s/evt/%s/%s/full_tr_%d.npz' % (W, m, s, n); os.makedirs(os.path.dirname(o), exist_ok=True); x = '%s/%s/%s/full_tr_%d.npz' % (X, m, s, n)
        if os.path.exists(o): continue
        if os.path.exists(x): os.symlink(x, o)
        else: todo[m].append((s, F[m, 'tr'][s, n]))
    for p in range(4): open('%s/lists/tr-%s-%d.txt' % (W, m, p), 'w').writelines('%s %s\n' % x for x in todo[m][p::4])
print(time.strftime('%F %T'), collections.Counter(s for s, n in J), 'to extract', {m: len(v) for m, v in todo.items()})
