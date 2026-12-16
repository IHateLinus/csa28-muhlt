#!/usr/bin/env python3
"""Audit item f: timing sums per group from the per-module timing.json files, own grouping by module name.
CPU ms per event = time_thread / events (JSON only, first event included). Second column: first event taken out with my own
parse of the per-event FastReport lines of the job log (0.1 ms steps). usage: f_timing.py <out dir>"""
import json, re, sys, csv
from collections import defaultdict
H = '/home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-15-two-chains/out'
C = '/ceph/users/yagil/muhlt/timing-two-chains'
O = sys.argv[1]
RULES = [  # first match wins; my own grouping from the names
    ('framework/input/output', r'^(source|TriggerResults|out|outPath|newChain|noFilter|HLT_.*|cleanup|other|eventsetup|idle)$'),
    ('muon digis (unpack)', r'^hltMuon(CSC|DT|GEM)Digis$'),
    ('muon local reco', r'^hlt(Csc2DRecHits|CscSegments|Dt1DRecHits|Dt4DSegments|GemRecHits|GemSegments|RpcRecHits)$'),
    ('new: track-segment match pT>2', r'^muhltIoMuons$'),
    ('new: track-segment match pT>3 (extra)', r'^muhltIoMuonsPt3$'),
    ('new: standalone muon', r'^(ancientMuonSeed|standAloneMuons)$'),
    ('L2 muon', r'^hltL2Muon'),
    ('L3 outside-in', r'^hltPhase2L3OI|^hltPhase2L3MuonFilter$'),
    ('L3 isolation: tracking', r'^hltPhase2L3Muon(PixelTracks|PixelVertices|InitialStep|HighPtTriplet|GeneralTracks|sTrkIso)|^hltTrackerClusterCheck$|L3trkIso'),
    ('L3 isolation: calorimeter', r'^hltPhase2L3Muons(Ecal|Hcal|HgcalLC)Iso|L3pf'),
    ('L3 inside-out', r'^hlt(Iter[02])?Phase2L3FromL1TkMuon|^hltPhase2Pixel(Fitter|TrackFilter)'),
    ('L3 merge/global/ID/filter', r'^hltPhase2L3(MuonMerged|GlbMuon|MuonsNoID|Muons|MuonCandidates)$|^hltL3fL1TkSingleMu'),
    ('tracker local reco', r'SiPixel|SiPhase2|^hltMeasurementTrackerEvent$'),
    ('calo digis and local reco', r'^hlt(Hgcal|Ecal|Hcal)Digis$|^hltEcal|^hltH[bof]|^hltHGCal|^hltBunchSpacing'),
    ('clusters / PF', r'^hltParticleFlow|^hltHgcalLayerClusters|^hltMergeLayerClusters$|^hltFixedGridRho'),
    ('path begin/L1 filter/end', r'^hltTriggerType$|BeamSpot|^hltSingleTkMuon22L1TkMuonFilter$|^hltBoolEnd$'),
]


def grp(m):
    for g, r in RULES:
        if re.search(r, m): return g
    return 'UNASSIGNED'


def first_event(log):
    d = {}; on = False; n = 0
    for line in open(log, errors='replace'):
        if not line.startswith('FastReport'): continue
        if 'Event Summary' in line:
            n += 1
            if n > 1: break
            continue
        if line.rstrip().endswith('Modules'): on = True; continue
        if 'Processes and Paths' in line: on = False
        a = re.match(r'FastReport\s+([\d.]+) ms\s+([\d.]+) ms\s+\S+ kB\s+\S+ kB  (\s*)(\S.*)$', line)
        if on and a and a[3] == '  ': d[a[4].strip()] = float(a[1])
    return d


mods = []; G = defaultdict(dict)
for chain in ('today', 'new'):
    for tag in ('bs300-r1', 'bs300-r2'):
        j = json.load(open(f'{H}/{chain}-{tag}/timing.json')); n = j['total']['events']
        fe = first_event(f'{C}/{chain}-{tag}.log')
        tot = tot1 = 0
        for m in j['modules']:
            l = m['label'].strip(); g = grp(l)
            a = m['time_thread'] / n; b = (m['time_thread'] - fe.get(l, 0.)) / (n - 1)
            mods.append([chain, tag, g, l, m['type'], m['events'], f'{a:.4f}', f'{b:.4f}', f'{m["time_real"]/n:.4f}'])
            G[chain, g].setdefault(tag, [0., 0.]); G[chain, g][tag][0] += a; G[chain, g][tag][1] += b
            if g != 'framework/input/output': tot += a; tot1 += b
        print(chain, tag, 'events', n, 'job total cpu/ev', round(j['total']['time_thread'] / n, 2), 'modules excl. framework incl. first event', round(tot, 2), 'excl. first event', round(tot1, 2), 'modules', len(j['modules']), 'modules run on fewer events:', [(m['label'], m['events']) for m in j['modules'] if m['events'] != n][:8])
w = csv.writer(open(O + '/f_modules.csv', 'w')); w.writerow('chain,tag,group,module,type,events,cpu_ms_incl_first,cpu_ms_excl_first,real_ms_incl_first'.split(',')); w.writerows(mods)
w = csv.writer(open(O + '/f_groups.csv', 'w')); w.writerow('chain,group,cpu_incl_first_r1,cpu_incl_first_r2,cpu_excl_first_r1,cpu_excl_first_r2,mean_excl_first'.split(','))
for (c, g), d in G.items():
    r = [d['bs300-r1'][0], d['bs300-r2'][0], d['bs300-r1'][1], d['bs300-r2'][1]]
    w.writerow([c, g] + [f'{x:.3f}' for x in r] + [f'{(r[2]+r[3])/2:.3f}']); print(f'{c:6s} {g:42s}', ' '.join(f'{x:9.2f}' for x in r), f' mean {(r[2]+r[3])/2:9.2f}')
