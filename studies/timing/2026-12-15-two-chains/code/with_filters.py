"""Time of today's menu path WITH its filters, from the no-filter job. usage: python3 with_filters.py <tag> [<tag> ...]
A module of the path counts in an event if it stands at or before the module where the path stopped (index from the
trigger result of HLT_IsoMu24_FromL1TkMuon in the output file of the same job). Times are the per-event CPU times of the
log (0.1 ms steps). The first event is left out. Also splits by events with and without an L3 muon.
Needs check_outputs.py run first (out/per_event_objects.csv holds the stop index per event).
"""
import csv, re, sys
from collections import Counter, defaultdict
from analyze import C, H, FRAMEWORK, group, load

tags = sys.argv[1:]
obj = {(int(r['run']), int(r['lumi']), int(r['event'])): r for r in csv.DictReader(open(f'{H}/out/per_event_objects.csv'))}
order, on = [], False  # module order of the menu path, from the framework report
for line in open(f'{C}/today-{tags[0]}.log', errors='replace'):
    if line.startswith('TrigReport') and 'Modules in' in line: on = 'Modules in Path: HLT_IsoMu24_FromL1TkMuon ' in line; continue
    a = re.match(r'TrigReport\s+\d+\s+(\d+)\s+\d+\s+\d+\s+\d+\s+\d+\s+(\S+)', line)
    if on and a: order.append((int(a[1]), a[2]))
pos = {}
for i, m in order: pos.setdefault(m, i)
name = dict(order)
w = csv.writer(open(f'{H}/out/with_filters.csv', 'w')); w.writerow(['selection', 'n_events', 'group'] + [f'cpu_ms_{t}' for t in tags])
data = {t: load('today', t) for t in tags}
ids = data[tags[0]]['ids']; use = range(1, len(ids)); stop = {i: int(obj[ids[i]]['rerun_stop_index']) for i in use}; acc = {i: int(obj[ids[i]]['rerun_accept']) for i in use}
print('module where the path stopped (events without the first one):', {name[k]: v for k, v in Counter(stop[i] for i in use if not acc[i]).items()}, 'accepted', sum(acc.values()))
L1 = pos['hltSingleTkMuon22L1TkMuonFilter']; L3 = pos['hltL3fL1TkSingleMu22L3Filtered24Q']
passL1 = [i for i in use if acc[i] or stop[i] > L1]; passL3 = [i for i in use if acc[i] or stop[i] > L3]
nl3 = {i: int(obj[ids[i]]['n_rerun']) for i in use}; nl1 = {i: int(obj[ids[i]]['l1tk']) for i in use}


def table(title, events, filtered):
    out = defaultdict(lambda: [0.] * len(tags))
    for k, t in enumerate(tags):
        for i in events:
            for m, (x, _) in data[t]['ev'][i].items():
                if m in FRAMEWORK: continue
                if filtered and not acc[i] and not (m in pos and pos[m] <= stop[i]): continue
                out[group('today', m)][k] += x
    print(f'\n{title}: {len(events)} events, CPU ms per event')
    for g in sorted(out):
        v = [x / max(1, len(events)) for x in out[g]]; w.writerow([title, len(events), g] + [f'{x:.3f}' for x in v]); print(f'  {g:50s}', '  '.join(f'{x:8.2f}' for x in v))


table('path with filters, all events', list(use), True)
table('path with filters, events passing the L1 filter', passL1, True)
table('path with filters, events passing the L3 pT 24 filter', passL3, True)
table('no filters, events passing the L1 filter', passL1, False)
table('no filters, events with an L3 muon', [i for i in use if nl3[i] > 0], False)
table('no filters, events without an L3 muon', [i for i in use if nl3[i] == 0], False)
table('no filters, events with no L1 tracker muon', [i for i in use if nl1[i] == 0], False)
