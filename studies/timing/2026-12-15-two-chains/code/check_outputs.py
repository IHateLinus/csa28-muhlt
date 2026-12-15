"""Compare the muons of our rerun with the ones stored in the input files, event by event, and count the products.
usage: python3 check_outputs.py <today out.root> <new out.root> <nEvents> <out csv>
"""
import sys, csv, glob, warnings
import ROOT
ROOT.gROOT.SetBatch(True)
ROOT.gSystem.Load('libFWCoreFWLite'); ROOT.FWLiteEnabler.enable()
from DataFormats.FWLite import Events, Handle
D = '/ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5/RelValBsToMuMu_14TeV/GEN-SIM-DIGI-RAW/PU_200X_mcRun4_realistic_v1_STD_D128_RegeneratedGS_PU_20261031_202411_RV37-v1/2830000/'
F = [D + f for f in ('00916ac8-620f-4370-8ab7-ce7fa6aae2a3.root', '01be2cce-a64f-4fb8-b8a8-2afccad24c73.root', '04ab7075-1035-46b1-8cc6-9ef4d90d2ec1.root')]
today, new, N, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
MU = 'vector<reco::io_v1::Muon>'; TK = 'vector<reco::io_v1::Track>'; TR = 'edm::TriggerResults'

def key(e):
    i = e.eventAuxiliary().id(); return (i.run(), i.luminosityBlock(), i.event())

def get(e, typ, label):
    h = Handle(typ)
    try:
        e.getByLabel(label, h)
        return h.product() if h.isValid() else None
    except Exception as x:
        return None

def trig(e, proc, want):
    p = get(e, TR, ('TriggerResults', '', proc))
    if p is None: return None
    n = e.object().triggerNames(p)
    return {w: (p.accept(n.triggerIndex(w)), p.index(n.triggerIndex(w))) if n.triggerIndex(w) < n.size() else None for w in want}

P = 'HLT_IsoMu24_FromL1TkMuon'
rows = {}
for k, e in enumerate(Events(F)):
    if k >= N: break
    m = get(e, MU, ('hltPhase2L3Muons', '', 'HLT')); t = get(e, TK, ('hltGeneralTracks', '', 'HLT')); l1 = get(e, 'vector<l1t::io_v1::TrackerMuon>', ('l1tTkMuonsGmt', '', 'HLT'))
    tr = trig(e, 'HLT', [P, 'HLT_Mu50_FromL1TkMuon'])
    rows[key(e)] = dict(stored=sorted(round(x.pt(), 3) for x in m) if m is not None else None, gt=t.size() if t is not None else -1,
                        gt2=sum(x.pt() > 2 for x in t) if t is not None else -1, gt3=sum(x.pt() > 3 for x in t) if t is not None else -1,
                        l1tk=l1.size() if l1 is not None else -1, l1max=max([x.phPt() for x in l1] or [0]) if l1 is not None else -1, trig_stored=tr)
for e in Events(today):
    m = get(e, MU, ('hltPhase2L3Muons', '', 'MUTODAY')); r = rows[key(e)]
    r['rerun'] = sorted(round(x.pt(), 3) for x in m); r['trig_rerun'] = trig(e, 'MUTODAY', [P])
    r['cand'] = len(r['rerun'])
for e in Events(new):
    r = rows[key(e)]
    r['io'] = get(e, MU, ('muhltIoMuons', '', 'MUNEW')).size(); r['io3'] = get(e, MU, ('muhltIoMuonsPt3', '', 'MUNEW')).size()
    r['sa'] = get(e, TK, ('standAloneMuons', '', 'MUNEW')).size()
n = len(rows); s = lambda k: sum(r[k] for r in rows.values())
print('events', n)
print('hltPhase2L3Muons stored', sum(len(r['stored']) for r in rows.values()), 'rerun', s('cand'), 'events with identical pT lists', sum(r['stored'] == r['rerun'] for r in rows.values()))
print('events with >= 1 rerun muon', sum(r['cand'] > 0 for r in rows.values()), 'with pT > 24', sum(any(p > 24 for p in r['rerun']) for r in rows.values()))
print('L1 tracker muons', s('l1tk'), 'events with L1 tracker muon', sum(r['l1tk'] > 0 for r in rows.values()), 'phPt > 22:', sum(r['l1max'] > 22 for r in rows.values()))
print('path stored accepts', sum(bool(r['trig_stored'] and r['trig_stored'][P] and r['trig_stored'][P][0]) for r in rows.values()), 'rerun accepts', sum(bool(r['trig_rerun'][P][0]) for r in rows.values()))
from collections import Counter
print('stop index rerun ', Counter(r['trig_rerun'][P][1] for r in rows.values()))
print('stop index stored', Counter((r['trig_stored'][P][1] if r['trig_stored'] and r['trig_stored'][P] else None) for r in rows.values()))
print('global tracks', s('gt') / n, 'pT>2', s('gt2') / n, 'pT>3', s('gt3') / n, 'per event')
print('new chain per event: ioMuons', s('io') / n, 'ioMuons pT>3', s('io3') / n, 'standAlone', s('sa') / n)
w = csv.writer(open(out, 'w')); cols = ['gt', 'gt2', 'gt3', 'l1tk', 'l1max', 'io', 'io3', 'sa']
w.writerow(['run', 'lumi', 'event'] + cols + ['n_stored', 'n_rerun', 'same_pt', 'rerun_stop_index', 'rerun_accept', 'max_pt_rerun'])
for k, r in rows.items():
    w.writerow(list(k) + [r[c] for c in cols] + [len(r['stored']), len(r['rerun']), int(r['stored'] == r['rerun']), r['trig_rerun'][P][1], int(r['trig_rerun'][P][0]), max(r['rerun'] or [0])])
