"""Table of the PF muon-ID probe (pfprobe_cfg.py). Reads the PFPROBE lines of a job log, writes the per-muon csv and prints counts.
Generator muons: status 1, prompt final state, pT > 20 GeV, |eta| < 2.4. Barrel |eta| < 1.2, endcap 1.2 to 2.4 (muon-system boundary).
usage: python3 pfprobe_table.py <job.log> <csv out>"""
import sys, csv
COLS = ['run', 'lumi', 'event', 'coll', 'genPt', 'genEta', 'matched', 'dR', 'pt', 'isMuon', 'isLoose', 'GlobalTight', 'TrackerTight',
        'Isolated', 'GlobalLoose', 'TrackerLoose', 'isGlobal', 'isTracker', 'isSA', 'nMatchesArb', 'nTrkHits', 'AllArbitrated',
        'TM2DCompTight', 'ptErrOverPt', 'isPhase2Muon', 'caloComp', 'segComp']
rows = [dict(zip(COLS, l.split()[1:])) for l in open(sys.argv[1]) if l.startswith('PFPROBE ')]
with open(sys.argv[2], 'w', newline='') as f:
    w = csv.DictWriter(f, COLS); w.writeheader(); w.writerows(rows)
TESTS = [('PF muon (isMuon)', lambda r: r['isMuon'] == '1'), ('PF loose muon (isLooseMuon)', lambda r: r['isLoose'] == '1'),
         ('GlobalTight', lambda r: r['GlobalTight'] == '1'), ('TrackerTight', lambda r: r['TrackerTight'] == '1'),
         ('Isolated', lambda r: r['Isolated'] == '1'), ('GlobalLoose', lambda r: r['GlobalLoose'] == '1'),
         ('TrackerLoose', lambda r: r['TrackerLoose'] == '1'),
         ('TrackerTight part: tracker hits > 12', lambda r: int(r['nTrkHits']) > 12),
         ('TrackerTight part: AllArbitrated', lambda r: r['AllArbitrated'] == '1'),
         ('TrackerTight part: TM2DCompatibilityTight', lambda r: r['TM2DCompTight'] == '1'),
         ('TrackerTight part: ptError/pt < 0.10', lambda r: 0 <= float(r['ptErrOverPt']) < 0.10),
         ('Phase2Muon flag set', lambda r: r['isPhase2Muon'] == '1')]
REG = [('barrel |eta|<1.2', lambda r: abs(float(r['genEta'])) < 1.2), ('endcap 1.2-2.4', lambda r: abs(float(r['genEta'])) >= 1.2)]
for coll in ['hltPhase2L3Muons', 'muhltL3Muons', 'muhltGlobalMuons']:
    rc = [r for r in rows if r['coll'] == coll]
    print(f'\n{coll}')
    for name, sel in REG:
        g = [r for r in rc if sel(r)]
        m = [r for r in g if r['matched'] == '1']
        print(f'  {name}: generator muons {len(g)}, collection absent {sum(r["matched"] == "-2" for r in g)}, matched {len(m)}')
        for t, f in TESTS:
            n = sum(f(r) for r in m)
            print(f'    {t:45s} {n:4d} of {len(m)}' + (f'  ({100 * n / len(m):.0f}%)' if m else ''))
        for t, f in TESTS[:3]:
            fail = [r for r in m if not f(r)]
            nm = {}
            for r in fail: nm[r['nMatchesArb']] = nm.get(r['nMatchesArb'], 0) + 1
            print(f'    failing {t}: {len(fail)}, by number of arbitrated chambers ' + ', '.join(f'{k}: {nm[k]}' for k in sorted(nm, key=int)))
