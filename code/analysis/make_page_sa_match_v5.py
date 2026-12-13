import html, re, shutil, os
R = '/home/users/yagil/csa28/exchange/muhlt/studies/sa-match'
S = f'{R}/2026-12-13-v5'
OUT = '/home/users/yagil/csa28/muhlt/pages/sa-match-2026-12-13-v5'
samples = [('singlemupt10', 'SingleMuPt10, 500 ev'), ('singlemupt100', 'SingleMuPt100, 300 ev'), ('zmm', 'ZMM, 435 ev'),
           ('ttbar', 'TTbar, 200 ev'), ('bstomumu', 'BsToMuMu, 100 ev')]
REG = [('bmtf', 'Barrel'), ('omtf', 'Overlap'), ('emtf', 'Endcap')]

def parse(path):
    txt = open(path).read()
    a, b = {}, {}
    for tf, _ in REG:
        m = re.search(rf'^  {tf} pT \(2,1e\+09\]: true inside (\d+/\d+); tracks inside mean ([\d.]+), max (\d+), more than 1: (\d+); true nearest (\d+/\d+)', txt, re.M)
        a[tf] = m.groups() if m else None
        m = re.search(rf'^  {tf}: \(2,1e\+09\] (\d+/\d+)', txt, re.M)
        b[tf] = m.group(1) if m else '0/0'
    return txt, a, b

D = {s: parse(f'{S}/{s}/summary.txt') for s, _ in samples}
N = {s: parse(f'{S}/sensitivity-no-barrel-eta/{s}/summary.txt') for s, _ in samples}
V4 = {s: parse(f'{R}/2026-12-13-v4/{s}/summary.txt') for s, _ in samples if os.path.exists(f'{R}/2026-12-13-v4/{s}/summary.txt')}

def tab_a(src):
    rows = ''
    for s, lab in samples:
        rows += f'<tr><td>{lab}</td>' + ''.join(
            (f'<td>{x[0]}</td><td>{x[1]}</td><td>{x[3]}</td><td>{x[4]}</td>' if (x := src[s][1][tf]) else '<td colspan=4>none</td>')
            for tf, _ in REG) + '</tr>'
    head = '<tr><th rowspan=2>Sample</th>' + ''.join(f'<th colspan=4>{n}</th>' for _, n in REG) + '</tr><tr>' + \
        '<th>true inside</th><th>tracks inside, mean</th><th>more than 1 inside</th><th>true nearest</th>' * 3 + '</tr>'
    return f'<div class="scroll"><table>{head}{rows}</table></div>'

rows_b = ''
for s, lab in samples:
    v4 = V4[s][2]['bmtf'] if s in V4 else 'n/a'
    rows_b += (f'<tr><td>{lab}</td><td>{v4}</td><td>{D[s][2]["bmtf"]}</td><td>{N[s][2]["bmtf"]}</td>'
               f'<td>{D[s][2]["omtf"]}</td><td>{D[s][2]["emtf"]}</td></tr>')
rows_n = ''
for s, lab in samples:
    x, y = D[s][1]['bmtf'], N[s][1]['bmtf']
    rows_n += f'<tr><td>{lab}</td><td>{x[1]} ({x[3]})</td><td>{y[1]} ({y[3]})</td></tr>'

v1 = open(f'{R}/2026-12-13-v1/index.html').read()
css = v1[v1.index('<style>'):v1.index('</style>') + 8]
mb2 = open(f'{S}/mb2-check/mb2_check.txt').read()
mb2s = '\n'.join(l for l in mb2.splitlines() if not l.startswith('    pT'))
full = ''.join(f'<h3>{lab}</h3><pre>{html.escape(D[s][0])}</pre>' for s, lab in samples)

page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>muhlt L1 SA to track windows 2026-12-13 11:48 PT</title>
<meta name="claude:search" content="Physics study page on matching Level-1 standalone muons to tracker tracks with eta and phi windows at the muon stations, five samples, tables by detector region. White scientific-plate style.">
<link href="https://fonts.googleapis.com/css2?family=Literata:opsz,wght@7..72,400;7..72,600&display=swap" rel="stylesheet">
{css}
</head>
<body>
<main>
<h1>The true track falls inside the SA windows for almost every muon. The barrel needs a wide eta window</h1>
<p class="meta">muhlt, 13 Dec 2026, version 2026-12-13-v5 (ntuples probe-v7, MB2 check on probe-v8). CMSSW_20_1_0_pre5, PU200, D128. Five RelVal samples, each shown separately. Prompt truth muons (production radius below 1 cm), pT above 2 GeV.</p>
<p class="warn">Checks. The window numbers with the barrel window at 0.2 (v4) were recomputed by an independent agent with its own code and agree everywhere. The v5 numbers (barrel window 0.5 and no barrel eta match) were also recomputed independently and agree everywhere (check/, 11:46 PT). Small counts in TTbar and BsToMuMu.</p>

<h2>Bottom line</h2>
<ul>
<li>Inside the windows around a truth-matched L1 SA muon, the true track is found in 1,676 of 1,678 cases [M].</li>
<li>Usually only one track above 2 GeV is inside. The true track is the nearest one inside in all but 10 cases.</li>
<li>The barrel SA eta is coarse. With |deta| &lt; 0.2 the true track misses for 10 of 234 barrel muons in ZMM and 11 of 202 in SingleMuPt100. With one wheel length (0.5) only one muon is missed, whose SA phi is off.</li>
<li>Weak spot: BsToMuMu overlap at low pT. With SA muons associated to truth by phi only, 23 of 31 pass, 6 of 12 for pT 2 to 5 GeV. These muons are left to the inside-out path.</li>
</ul>

<h2>Decided</h2>
<ul>
<li>Windows at the SA station: |dphi| &lt; 0.08 everywhere (A. Yagil, 13 Dec 09:52 PT). Endcap and overlap |deta| &lt; 0.1. Track phi at MB1 for barrel SA, at ME2 for overlap and endcap SA. deta uses the track eta at the vertex.</li>
<li>Barrel eta: "get rid of the eta match for the barrel or make it consistent with the chamber's resolution/length" (A. Yagil, 13 Dec 11:37 PT). Used: |deta| &lt; 0.5, about one DT wheel length seen from MB1 (wheel eta extents 0.58, 0.49, 0.38, approximate, from nominal wheel positions). No eta match is shown as a sensitivity check.</li>
<li>Truth muons prompt only. BsToMuMu low pT: "will likely benefit mostly from in-out" (A. Yagil, 13 Dec 11:37 PT).</li>
</ul>

<h2>Windows around the truth-matched SA muon</h2>
<p>Prompt truth muons with an SA muon within dR 0.1 at its station and a truth-matched track. True inside k/N. Tracks with pT above 2 GeV inside the windows: mean and number of SA muons with more than one. True nearest: the true track has the smallest sqrt(deta<sup>2</sup> + dphi<sup>2</sup>) of the tracks inside, k out of true inside. Grouped by the track finder of the SA muon.</p>
{tab_a(D)}

<h2>SA muons associated by phi only, true track inside k/N</h2>
<p>The dR 0.1 truth rule already bounds the SA eta error, so it cannot test the eta window. Here each truth muon takes the SA muon nearest in phi at its station (below 0.05, |deta to truth| &lt; 0.5).</p>
<div class="scroll"><table>
<tr><th>Sample</th><th>Barrel, |deta| &lt; 0.2 (v4)</th><th>Barrel, |deta| &lt; 0.5</th><th>Barrel, no eta match</th><th>Overlap</th><th>Endcap</th></tr>
{rows_b}
</table></div>
<p>The barrel muons lost at 0.2 all have phi right (within 0.016) and the SA eta off by 0.2 to 0.45 (studies/sa-match/2026-12-13-v4/barrel_window_misses.txt). The muon lost at 0.5 (SingleMuPt100) has no DT station 1 hits and its SA phi is off by 0.12.</p>

<h2>Cost in the barrel: tracks inside, mean (SA muons with more than one)</h2>
<div class="scroll"><table>
<tr><th>Sample</th><th>|deta| &lt; 0.5</th><th>No eta match</th></tr>
{rows_n}
</table></div>

<h2>Barrel SA phi is at MB1, also in the wheel gaps</h2>
<ul>
<li>The release code stores the barrel SA phi at the MB1 surface. Without an MB1 stub, KMTF carries its fit inward to MB1 (code reading, studies/sa-match/2026-12-13-v4/code-reading).</li>
<li>The data agree. For truth muons without DT station 1 hits the SA phi still matches the track at MB1 better than at MB2 (SingleMuPt10 files 2 to 5, 24 muons: 68% at 0.010 at MB1, 0.032 at MB2). So MB1 stays the reference for all barrel SA muons.</li>
</ul>
<pre>{html.escape(mb2s)}</pre>

<h2>Found on the way: KMTF vertex phi</h2>
<ul>
<li>KMTF multiplies the curvature by aPhi[0] = 5.653 when stepping phi from station 1 to the vertex. The code holds it in a fixed-point type with range -2 to 2. Compiled with the release HLS headers, 5.653 becomes 1.653.</li>
<li>This explains why the KMTF vertex phi stays near station 1. The SA phi used here (at MB1) is not affected. Effect on other outputs is being measured. A bug report is drafted, not sent.</li>
</ul>

<h2>Still running</h2>
<ul>
<li>The one barrel muon missed at any eta window (SingleMuPt100): no DT st1 hits, SA pT 7.2 for a 100 GeV muon, and truth phi at DT st2 and the true track phi at MB1 differ by about 0.15, large for 100 GeV. Not looked into yet.</li>
<li>KMTF fix: which outputs use the vertex phi, and released vs fixed on SingleMu and ZMM.</li>
<li>Why some endcap and overlap muons with hits have no L1 SA muon (16 of 94 in the SingleMu endcap earlier).</li>
</ul>

<h2>Full output per sample</h2>
{full}

<h2>Files</h2>
<p class="meta">Record repo IHateLinus/csa28-muhlt. studies/sa-match/2026-12-13-v5 (per sample summary.txt, per_muon.csv, plots; sensitivity-no-barrel-eta/; mb2-check/). v4 with its check/ folder. Code code/analysis/sa_match.py. Ntuples /ceph/users/yagil/muhlt/probe-v7/ and probe-v8/.</p>
</main>
</body>
</html>
'''
open(f'{S}/index.html', 'w').write(page)
os.makedirs(OUT, exist_ok=True)
open(f'{OUT}/index.html', 'w').write(page)
print('ok', len(page))
