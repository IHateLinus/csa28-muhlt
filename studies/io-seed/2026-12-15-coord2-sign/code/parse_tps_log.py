# coord2-sign (15 Dec 2026): copied unchanged from studies/io-seed/2026-12-15-coord2-losses/code/.
#!/usr/bin/env python3
"""coord2-losses copy (15 Dec 2026): module map changed to l1tTkMuonsGmtFix = fix, l1tTkMuonsGmtC1 = c1. Original docstring follows.
l1-fix-misses (muhlt, 14 Dec 2026). Parse the MessageLogger file of rerun_tkmu_verbose_cfg.py (TPSAlgorithm verbose = 1).
NOT CHECKED.

The log has one %MSG block per LogInfo call, with the module label (l1tTkMuonsGmt = released (a), l1tTkMuonsGmtFix = fixed (b))
and the event number in the header. Lines used (L1Trigger/Phase2L1GMT/src/TPSAlgorithm.cc, CMSSW_20_1_0_pre5):
  processTrack, line 603: "-----------processing new track----------" then the ConvertedTTTrack print
      (charge, pt, phi, eta with hw values in brackets, curvature).
  propagate, lines 418-422: "Propagating to layer L:is barrel=B  coords=C1+-S1 , C2 +-S2 etas = E +- SE1 +-SE2".
  match, lines 456-522: "Matching to coord1= coord2= eta1= eta2=" then "Coord1 matched= delta= res=", "Coord2 ...",
      "eta1 ...", "eta2 ...", line 560 "GlobalMatchQuality = q".
  processTrack, lines 689-697: "Output PreTrackMatchedMuon: valid=..., quality=...".
  cleanAll, lines 61-93: after "-----Cleaning Up Muons in all regions", each premuon print ("TPS premuon:" ... stubIDk ...,
      quality) followed by "kept" or "discarded".
Writes <outdir>/<tag>_matches.csv (one row per track x stub test), <tag>_tracks.csv (one row per processed track and
collection, with the premuon result), <tag>_clean.csv (one row per premuon in cleanAll, kept or discarded, with stub IDs and quality).
usage: parse_tps_log.py <tps.log> <outdir> <tag>
"""
import sys, re, csv

logf, outdir, tag = sys.argv[1:4]
HDR = re.compile(r'^%MSG-i (\S+):\s+Phase2L1TGMTTkMuonProducer:(\S+)\s+Run: (\d+) Event: (\d+)')
TRK = re.compile(r'charge = ([+-]1) \((\d)\),\s+pt = (\S+) \((\d+)\),\s+phi = (\S+) \((-?\d+)\),\s+eta = (\S+) \((-?\d+)\)')
TRK2 = re.compile(r'z0 = (-?\d+),\s+d0 = (-?\d+),\s+quality = (\d+),\s+\(curvature = (-?\d+)\)')
PROP = re.compile(r'Propagating to layer (\d+):is barrel=(\d)\s+coords=(-?\d+)\+-(\d+) , (-?\d+) \+-(\d+) etas = (-?\d+) \+- (\d+) \+-(\d+)')
MAT = re.compile(r'Matching to coord1=(-?\d+) coord2=(-?\d+) eta1=(-?\d+) eta2=(-?\d+)')
RES = re.compile(r'^(Coord1|Coord2|eta1|eta2) matched=(\d) delta=(\d+) res=(\d+)')
GQ = re.compile(r'GlobalMatchQuality = (\d+)')
OUT = re.compile(r'Output PreTrackMatchedMuon: valid=(\d), .*quality=(\d+),')
PRE = re.compile(r'TPS premuon:\s+charge = ([+-]1) \((\d)\),\s+pt = (\S+) \((\d+)\),\s+phi = (\S+) \((-?\d+)\),\s+eta = (\S+) \((-?\d+)\)')
PREID = re.compile(r'stubID0 = (\d+),\s+stubID1 = (\d+),\s+stubID2 = (\d+),\s+stubID3 = (\d+),\s+stubID4 = (\d+)')
PREQ = re.compile(r'quality = (\d+),\s+quality0 = (\d+),\s+quality1 = (\d+),\s+quality2 = (\d+),\s+quality3 = (\d+),\s+quality4 = (\d+)')

fm = csv.writer(open(f'{outdir}/{tag}_matches.csv', 'w'))
fm.writerow(['evt', 'coll', 'itrk', 'trk_q', 'trk_pt', 'trk_hwpt', 'trk_phi', 'trk_hwphi', 'trk_eta', 'trk_hweta', 'trk_curv',
             'layer', 'is_barrel', 'prop_c1', 'sig_c1', 'prop_c2', 'sig_c2', 'prop_eta', 'sig_eta1', 'sig_eta2',
             'st_c1', 'st_c2', 'st_eta1', 'st_eta2', 'c1_m', 'c1_d', 'c1_r', 'c2_m', 'c2_d', 'c2_r', 'e1_m', 'e1_d', 'e1_r',
             'e2_m', 'e2_d', 'e2_r', 'gq'])
ft = csv.writer(open(f'{outdir}/{tag}_tracks.csv', 'w'))
ft.writerow(['evt', 'coll', 'itrk', 'q', 'pt', 'hwpt', 'phi', 'hwphi', 'eta', 'hweta', 'z0', 'curv', 'ntested', 'premu_valid',
             'premu_quality'])
fc = csv.writer(open(f'{outdir}/{tag}_clean.csv', 'w'))
fc.writerow(['evt', 'coll', 'ipre', 'q', 'pt', 'hwpt', 'phi', 'hwphi', 'eta', 'hweta', 'id0', 'id1', 'id2', 'id3', 'id4',
             'quality', 'q0', 'q1', 'q2', 'q3', 'q4', 'decision'])

coll = evt = None
cat = None
itrk = {}
trk = None      # current track: dict
prop = None
mat = None
res = {}
in_clean = False
pre = None
ipre = {}
ntested = 0


def flush_track():
    global trk
    if trk is not None:
        ft.writerow([trk['evt'], trk['coll'], trk['i'], trk['q'], trk['pt'], trk['hwpt'], trk['phi'], trk['hwphi'], trk['eta'],
                     trk['hweta'], trk.get('z0'), trk.get('curv'), trk['n'], trk.get('valid'), trk.get('quality')])
    trk = None


for line in open(logf, errors='replace'):
    line = line.rstrip('\n')
    h = HDR.match(line)
    if h:
        cat, mod, run, ev = h.group(1), h.group(2), h.group(3), int(h.group(4))
        c = {'l1tTkMuonsGmtFix': 'fix', 'l1tTkMuonsGmtC1': 'c1'}.get(mod)  # coord2-losses: fix and c1
        if (c, ev) != (coll, evt):
            flush_track(); in_clean = False
        coll, evt = c, ev
        continue
    if line.startswith('%MSG') or coll is None:
        continue
    s = line.strip()
    if s == '-----------processing new track----------':
        flush_track()
        k = (coll, evt); itrk[k] = itrk.get(k, -1) + 1
        trk = dict(evt=evt, coll=coll, i=itrk[k], n=0, q=None, pt=None, hwpt=None, phi=None, hwphi=None, eta=None, hweta=None)
        trk['await'] = True
        continue
    if cat == 'ConvertedTTTrack' and trk is not None and trk.get('await'):
        m = TRK.search(s)
        if m:
            trk.update(q=m.group(1), pt=m.group(3), hwpt=m.group(4), phi=m.group(5), hwphi=m.group(6), eta=m.group(7), hweta=m.group(8))
            continue
        m = TRK2.search(s)
        if m:
            trk.update(z0=m.group(1), curv=m.group(4)); trk['await'] = False
        continue
    if cat == 'TPSAlgo':
        m = PROP.search(s)
        if m and trk is not None:
            prop = m.groups(); continue
        m = MAT.match(s)
        if m:
            mat = m.groups(); res = {}; continue
        m = RES.match(s)
        if m:
            res[m.group(1)] = m.groups()[1:]; continue
        if s.startswith('Output PreTrackMatchedMuon matched stubs'):
            # lines 699-713: the verbose printout calls propagateAndMatch again for each matched stub; these repeats are not tests
            if trk is not None:
                trk['repeat'] = True
            continue
        m = GQ.match(s)
        if m and trk is not None and trk.get('repeat'):
            mat = None
            continue
        if m and trk is not None and mat is not None and prop is not None and not in_clean:
            r = [res.get(x, ('', '', '')) for x in ('Coord1', 'Coord2', 'eta1', 'eta2')]
            fm.writerow([evt, coll, trk['i'], trk['q'], trk['pt'], trk['hwpt'], trk['phi'], trk['hwphi'], trk['eta'], trk['hweta'],
                         trk.get('curv')] + list(prop) + list(mat) + [v for t in r for v in t] + [m.group(1)])
            trk['n'] += 1
            mat = None
            continue
        m = OUT.search(s)
        if m and trk is not None:
            trk['valid'], trk['quality'] = m.group(1), m.group(2); continue
        if s == '-----Cleaning Up Muons in all regions':
            flush_track(); in_clean = True; pre = None; continue
        if in_clean and s in ('kept', 'discarded') and pre is not None:
            k = (coll, evt); ipre[k] = ipre.get(k, -1) + 1
            fc.writerow([evt, coll, ipre[k]] + pre + [s]); pre = None; continue
    if cat == 'TPS' and s.startswith('After cleaning premuons'):
        in_clean = False
        continue
    if cat == 'PreTrackMatchedMuon' and in_clean:
        m = PRE.search(s)
        if m:
            pre = [m.group(1), m.group(3), m.group(4), m.group(5), m.group(6), m.group(7), m.group(8)]; continue
        m = PREID.search(s)
        if m and pre is not None:
            pre += list(m.groups()); continue
        m = PREQ.search(s)
        if m and pre is not None and len(pre) == 12:
            pre += list(m.groups()); continue
flush_track()
print('parsed', logf, 'tracks per (coll, evt):', sorted(itrk.items()))
