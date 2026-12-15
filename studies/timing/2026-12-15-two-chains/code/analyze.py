"""Tables of the two-chain timing (15 Dec 2026). usage: python3 analyze.py <tag> [<tag> ...]   e.g. bs300-r1 bs300-r2
Reads out/<chain>-<tag>/timing.json (job sums, full precision) and the per-event tables in /ceph/.../<chain>-<tag>.log
(0.1 ms steps). The first event is taken out of the JSON sums with its value from the log.
Writes out/modules.csv (every module, its group, ms per event per repeat), out/groups.csv (groups), out/per_event.csv.gz
(time per group and event), and prints the tables. Numbers are NOT CHECKED until recomputed independently.
"""
import csv, gzip, json, re, sys
from collections import OrderedDict, defaultdict

H = '/home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-15-two-chains'
C = '/ceph/users/yagil/muhlt/timing-two-chains'
LOCAL = ['hltCsc2DRecHits', 'hltCscSegments', 'hltDt1DRecHits', 'hltDt4DSegments', 'hltGemRecHits', 'hltGemSegments', 'hltRpcRecHits']
FRAMEWORK = ['source', 'TriggerResults', 'HLT_IsoMu24_FromL1TkMuon', 'noFilter', 'newChain', 'out', 'outPath', 'cleanup', 'other', 'eventsetup', 'idle']


def group(chain, m):
    """One group per module. An unknown module stops the script, so nothing is left out silently."""
    if m in FRAMEWORK: return 'z. framework, input, output'
    if m in LOCAL: return 'b. muon local reco'
    if chain == 'new':
        if m == 'muhltIoMuons': return 'c. match global tracks pT>2 to segments'
        if m == 'muhltIoMuonsPt3': return 'c3. match global tracks pT>3 to segments'
        if m in ('ancientMuonSeed', 'standAloneMuons'): return 'd. standalone muon'
        raise SystemExit('no group for ' + m)
    if m in ('hltMuonCSCDigis', 'hltMuonDTDigis', 'hltMuonGEMDigis'): return 'a. muon raw to digi (output not used)'
    if m in ('hltL2MuonSeedsFromL1TkMuon', 'hltL2MuonsFromL1TkMuon'): return 'c. L2'
    if m.startswith(('hltPhase2L3FromL1TkMuonPixel', 'hltPhase2L3FromL1TkMuonTrimmed', 'hltIter0Phase2L3FromL1TkMuon', 'hltIter2Phase2L3FromL1TkMuon')) \
            or m in ('hltPhase2PixelFitterByHelixProjections', 'hltPhase2PixelTrackFilterByKinematics'): return 'd. L3 inside-out'
    if m.startswith('hltPhase2L3OI') or m == 'hltPhase2L3MuonFilter': return 'e. L3 outside-in'
    if m in ('hltPhase2L3MuonMerged', 'hltPhase2L3GlbMuon', 'hltPhase2L3MuonsNoID', 'hltPhase2L3Muons', 'hltPhase2L3MuonCandidates',
             'hltL3fL1TkSingleMu22L3Filtered24Q'): return 'f. merge, global fit, ID'
    if m in ('hltTrackerClusterCheck', 'hltPhase2L3MuonGeneralTracks', 'hltL3crIsoL1TkSingleMu22L3f24QL3trkIsoRegionalNewFiltered0p07EcalHcalHgcalTrk') \
            or m.startswith(('hltPhase2L3MuonPixelTracks', 'hltPhase2L3MuonPixelVertices', 'hltPhase2L3MuonInitialStep', 'hltPhase2L3MuonHighPtTriplet',
                             'hltPhase2L3MuonsTrkIso')): return 'g. track isolation with private tracking'
    if m.startswith(('hltPhase2L3MuonsEcalIso', 'hltPhase2L3MuonsHcalIso', 'hltPhase2L3MuonsHgcalLCIso', 'hltL3crIsoL1TkSingleMu22L3f24QL3pf')):
        return 'x4. calorimeter isolation'
    if m in ('hltPhase2SiPixelClustersSoA', 'hltSiPixelClusters', 'hltSiPixelClusterShapeCache', 'hltPhase2SiPixelRecHitsSoA', 'hltSiPixelRecHits',
             'hltSiPhase2Clusters', 'hltMeasurementTrackerEvent', 'hltSiPhase2RecHits'): return 'x1. tracker local reco'
    if m in ('hltHgcalDigis', 'hltEcalDigis', 'hltHcalDigis', 'hltBunchSpacingProducer', 'hltEcalDetIdToBeRecovered', 'hltEcalMultiFitUncalibRecHit',
             'hltEcalRecHit', 'hltEcalDetailedTimeRecHit', 'hltHbhereco', 'hltHoreco', 'hltHfprereco', 'hltHfreco', 'hltHGCalUncalibRecHit',
             'hltHGCalRecHit'): return 'x2. calorimeter raw to digi and local reco'
    if m.startswith(('hltParticleFlow', 'hltHgcalLayerClusters')) or m in ('hltMergeLayerClusters', 'hltFixedGridRhoFastjetAllCaloForEGamma'):
        return 'x3. layer clusters (TICL input) and PF clustering'
    if m in ('hltTriggerType', 'hltOnlineBeamSpot', 'hltPhase2OnlineBeamSpotDevice', 'hltSingleTkMuon22L1TkMuonFilter', 'hltBoolEnd'):
        return 'x5. path begin, L1 filter, end'
    raise SystemExit('no group for ' + m)


def read_log(f):
    """per event: {(module): (cpu, real)} in ms, plus the event ids in processing order"""
    ids, events, cur, on = [], [], None, False
    for line in open(f, errors='replace'):
        b = re.match(r'Begin processing the .* Run (\d+), Event (\d+), LumiSection (\d+)', line)
        if b: ids.append((int(b[1]), int(b[3]), int(b[2])))
        if not line.startswith('FastReport'): continue
        if '-- Event Summary --' in line: cur, on = OrderedDict(), False; continue
        if '-- Job Summary --' in line: break
        if line.rstrip().endswith('  Modules'): on = True; continue
        if 'Processes and Paths' in line:
            if cur is not None: events.append(cur)
            cur, on = None, False; continue
        if on and cur is not None:
            a = re.match(r'FastReport\s+([\d.]+) ms\s+([\d.]+) ms\s+\S+ kB\s+\S+ kB\s+(.*)$', line)
            if a and not a[3].startswith('process ') and a[3].strip() != 'total': cur[a[3].strip()] = (float(a[1]), float(a[2]))
    return ids, events


def load(chain, tag):
    j = json.load(open(f'{H}/out/{chain}-{tag}/timing.json')); n = j['total']['events']
    ids, ev = read_log(f'{C}/{chain}-{tag}.log')
    assert n == len(ev) == len(ids), (n, len(ev), len(ids))
    mods = OrderedDict()
    for m in j['modules']:
        l = m['label'].strip()
        if not l or m['type'].strip() == '' : continue
        first = ev[0].get(l, (0., 0.)) if l not in FRAMEWORK else (0., 0.)
        k = n - 1 if l not in FRAMEWORK else n
        mods[l] = dict(type=m['type'], run=m['events'], cpu=(m['time_thread'] - first[0]) / k, real=(m['time_real'] - first[1]) / k,
                       cpu_with_first=m['time_thread'] / n, first=first[0], logcpu=sum(e.get(l, (0, 0))[0] for e in ev[1:]) / (n - 1))
    return dict(n=n, ids=ids, ev=ev, mods=mods)


if __name__ == '__main__':
    tags = sys.argv[1:]
    data = {(c, t): load(c, t) for c in ('today', 'new') for t in tags}
    wm = csv.writer(open(f'{H}/out/modules.csv', 'w'))
    wm.writerow(['chain', 'group', 'module', 'type', 'events_run'] + [f'{k}_ms_per_event_{t}' for k in ('cpu', 'real', 'cpu_incl_first_event', 'first_event_cpu') for t in tags])
    wg = csv.writer(open(f'{H}/out/groups.csv', 'w')); wg.writerow(['chain', 'group'] + [f'cpu_ms_{t}' for t in tags] + [f'real_ms_{t}' for t in tags])
    for c in ('today', 'new'):
        G = defaultdict(lambda: [[0.] * len(tags), [0.] * len(tags)])
        for m in data[c, tags[0]]['mods']:
            g = group(c, m); d = [data[c, t]['mods'][m] for t in tags]
            wm.writerow([c, g, m, d[0]['type'], d[0]['run']] + [f'{x[k]:.4f}' for k in ('cpu', 'real', 'cpu_with_first', 'first') for x in d])
            for i, x in enumerate(d): G[g][0][i] += x['cpu']; G[g][1][i] += x['real']
        print(f'\n== {c}: CPU ms per event, every module on every event, first event left out; then real ms')
        for g in sorted(G):
            wg.writerow([c, g] + [f'{x:.3f}' for x in G[g][0] + G[g][1]])
            print(f'  {g:50s}', '  '.join(f'{x:8.2f}' for x in G[g][0]), ' mean %8.2f' % (sum(G[g][0]) / len(tags)), ' | real', '  '.join(f'{x:8.2f}' for x in G[g][1]))
    # per event and group
    with gzip.open(f'{H}/out/per_event.csv.gz', 'wt') as f:
        w = csv.writer(f); w.writerow(['chain', 'repeat', 'order', 'run', 'lumi', 'event', 'group', 'cpu_ms', 'real_ms'])
        for (c, t), d in data.items():
            for i, (k, e) in enumerate(zip(d['ids'], d['ev'])):
                a = defaultdict(lambda: [0., 0.])
                for m, (x, y) in e.items():
                    if m not in FRAMEWORK: a[group(c, m)][0] += x; a[group(c, m)][1] += y
                for g in sorted(a): w.writerow([c, t, i, *k, g, f'{a[g][0]:.1f}', f'{a[g][1]:.1f}'])
    for (c, t), d in data.items():
        tot = sum(x['cpu'] for m, x in d['mods'].items() if m not in FRAMEWORK); lg = sum(x['logcpu'] for m, x in d['mods'].items() if m not in FRAMEWORK)
        print(f'{c} {t}: events {d["n"]}, all modules JSON {tot:.2f} ms, from the per-event log {lg:.2f} ms (rounding check), same event order as first job: {d["ids"] == data["today", tags[0]]["ids"]}')
