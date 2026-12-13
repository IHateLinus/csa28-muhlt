# Writes overview deck v4 and issues deck v5 (13 Dec 2026). Usage: python3 gen_v4.py
# Starts from copies of overview v3 and issues v4 (deck-overview/project, deck-issues/project), writes the changed and new
# slides, the order, and the page numbers as plain text in each slide (the Slides viewer shows no CSS counter).
import os, json, shutil, re
S = '/tmp/claude-31008/s/599367624097/scratchpad'
import sys
RUN = sys.argv[1]  # a new run name each time, nothing is overwritten or deleted
OV, IS = f'{S}/deck-overview-v4-{RUN}/project', f'{S}/deck-issues-v5-{RUN}/project'
OLDWIN = ('win-dphi.html', 'win-deta.html', 'win-scan.html')  # v3 window slides, replaced by per-region slides
for src, dst in ((f'{S}/deck-overview/project', OV), (f'{S}/deck-issues/project', IS)):
    assert not os.path.exists(os.path.dirname(dst)), dst
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns(*OLDWIN))

# blob ids, overview deck (O) and issues deck (I)
O = {'p1dphi_b': '959942f93fd8c6cde53f9cf15a7cd3b8', 'p1deta_b': 'e132fb0cb1b2a2d382da9428c115e23e', 'p2_b': '88f81a7fff6b07da5f15b32035227f7f',
     'p1dphi_o': 'c1cd12c8b67428b8a139655f669c7bf6', 'p1deta_o': '377aab73593dc7d5a7418db0940e7763', 'p2_o': '302e3da181710f5a54121eaea503535b',
     'p1dphi_e': '09cc831a0484bca2aefa0098e9036680', 'p1deta_e': '9e38f59e97ca90edae185e1a0ed5e988', 'p2_e': '3d175cbeffae782cebdace6672cf33d2',
     'p3': 'a4d023e0d506deb78fcf4f9008360e12', 'p4': '58ba01efdb7499481aeb0461c9b8fbe9',
     'plot1': '3a5b50782c50c7b571e660678d16e88c', 'plot2': '2c41febbe9bd4fee27a2a60d16642baa', 'plot3': 'ab95f8ad30f964252eae4c7aa047fe3e',
     'plot4': '587e372fb6c2b0f0d56fafa776021fd7', 'plot5': 'f29656ab4b9d7d9a2b6e806960f6a348', 'plot6': 'ccb837b3d57967d3b15aa9edd2d00b26',
     'dphiL': '07296d69fb8df9feb445ffa132a1294c', 'tol': '88f1ee19aecb820c67999f28fa79f5a4', 'dups': '0f066b842023794d94999a25a86b4caa',
     'wrap': '26dab485a60042e5cf823384c9a23f4f'}
I = {'plot1': 'd32c812b36695cfd49238b4422ec843d', 'plot2': '67c2206916b69e2eb54af582f7cbb4b8', 'plot3': 'ff37e12d016f31e4f8090249d5153862',
     'plot4': 'c816b38e147a7aadb11850c2d2abe610', 'plot5': '8afa91297bdf604f4401e706f916b698', 'plot6': '372da05ae5e64eb027c1b40a715c38f7',
     'dphiL': 'cd748e461bdd99ffcd1f882ea9fd4daf', 'tol': '90253758704c43b5d841079df8c61701', 'dups': 'eea600344fe7963246c7e96f6741c966',
     'wrap': '6718600112462626cd581a3bf0511709'}

COND = 'CMSSW_20_1_0_pre5, PU200, D128.'


def ul(items, cls=''):
    c = f' class="{cls}"' if cls else ''
    return f'<ul{c}>\n' + '\n'.join(f'<li>{x}</li>' for x in items) + '\n</ul>'


def side(sid, title, img, w, h, alt, bullets, source, notes, small=False):
    return f'''<section id="{sid}">
<h2>{title}</h2>
<div class="plotrow">
<img src="/_blob/{img}" alt="{alt}" style="width:{w}px;height:{h}px">
<div class="col">
{ul(bullets, 'small' if small else '')}
</div>
</div>
<p class="source">{source}</p>
<p class="pg">PG</p>
<aside>{notes}</aside>
</section>
'''


def stack(sid, title, img, w, h, alt, bullets, source, notes):
    return f'''<section id="{sid}">
<h2>{title}</h2>
<div class="plotcol">
<img src="/_blob/{img}" alt="{alt}" style="width:{w}px;height:{h}px">
<ul style="margin-top:20px">
{chr(10).join(f'<li>{x}</li>' for x in bullets)}
</ul>
</div>
<p class="source">{source}</p>
<p class="pg">PG</p>
<aside>{notes}</aside>
</section>
'''


TRUTHM = ('An SA muon is truth-matched when it lies within dR 0.1 of a prompt truth muon above 2 GeV, with the truth eta at the vertex and '
          'the truth phi at the station of the SA phi. Regions are the track finder that built the SA muon.')
SEL5 = ('Prompt truth muons and tracks above 2 GeV. SingleMuPt10 500, SingleMuPt100 500, ZMM 435, TTbar 200, BsToMuMu 200 events.')
P1NOTE = ('Not independently checked. The truth-matched counts for SingleMuPt10, ZMM and TTbar equal the checked numbers of the table. '
          'SingleMuPt100 and BsToMuMu use larger samples than the table, these are not checked.')


def windows_slides(b):
    d = {}
    d['win-dphi-barrel'] = stack(
        'win-dphi-barrel', 'Barrel, the true track sits well inside the dphi window', b['p1dphi_b'], 1664, 383,
        'Barrel KMTF SA muons, dphi between the SA muon and tracks, true track against other tracks, five samples',
        ['The true track forms a narrow peak inside |dphi| 0.08. Other tracks are spread flat, at most 10 per bin of 0.01.',
         'The truth-matched SA muon has its true track inside for 251 of 251, 295 of 296, 205 of 205, 45 of 45 and 40 of 40.',
         'With the loose association in phi, which can show tails, TTbar keeps 53 of 56 and BsToMuMu 52 of 54. Their other 5 true tracks lie beyond 0.2 in dphi.',
         'Loose in phi means the SA muon nearest in eta within 0.3 with |dphi| below 1.'],
        SEL5, P1NOTE)
    d['win-deta-barrel'] = stack(
        'win-deta-barrel', 'Barrel, the deta peak is wide and the 0.5 window keeps it', b['p1deta_b'], 1664, 383,
        'Barrel KMTF SA muons, deta between the SA muon and tracks, true track against other tracks, five samples',
        ['The barrel SA eta is coarse, so the true-track peak is wide. The window is 0.5.',
         'The truth match bounds deta below 0.1, so only the loose association shows the tail. It stops at |deta| 0.5 and cannot show tails beyond.',
         'Beyond 0.5, the slope wrap of issue 5 moves the SA eta of many muons above truth |eta| 0.8, shown two slides on.',
         'Loose in eta means the SA muon nearest in phi within 0.05 at its station, with |deta| below 0.5.'],
        SEL5, P1NOTE)
    d['win-scan-barrel'] = side(
        'win-scan-barrel', 'Barrel, a looser dphi cut adds tracks and no true tracks', b['p2_b'], 1000, 679,
        'Barrel, share of truth muons with the true track inside and mean number of tracks inside, against the dphi and the deta window',
        ['Past 0.08 in dphi the share stays flat in every sample while the tracks inside keep rising.',
         'TTbar 53 of 56 and BsToMuMu 52 of 54 stay flat up to 0.2.',
         'In deta, 0.5 keeps 269 of 273, 337 of 353, 234 of 243, 53 of 54 and 51 of 52. No eta cut keeps all, with more tracks inside, next slide.'],
        'Top, loose association. In the deta scan it is widened to |deta| below 1.0, and 1.1 on the axis means no eta cut. Bottom, around the truth-matched SA muon.',
        P1NOTE)
    d['win-dphi-overlap'] = stack(
        'win-dphi-overlap', 'Overlap, the true track sits inside the dphi window except in BsToMuMu', b['p1dphi_o'], 1664, 383,
        'Overlap OMTF SA muons, dphi between the SA muon and tracks, true track against other tracks, five samples',
        ['The true track forms a narrow peak inside |dphi| 0.08 in SingleMuPt10, SingleMuPt100, ZMM and TTbar, all truth-matched SA muons inside.',
         'BsToMuMu is the exception. 49 of 51 truth-matched and 48 of 54 loosely associated SA muons have the true track inside. The loose tail reaches the edge of the plot.',
         'Other tracks are spread flat, at most 4 per bin of 0.01.',
         'Loose in phi means the SA muon nearest in eta within 0.3 with |dphi| below 1.'],
        SEL5, P1NOTE)
    d['win-deta-overlap'] = stack(
        'win-deta-overlap', 'Overlap, the true track sits inside the deta window except in BsToMuMu', b['p1deta_o'], 1664, 383,
        'Overlap OMTF SA muons, deta between the SA muon and tracks, true track against other tracks, five samples',
        ['In SingleMuPt10, SingleMuPt100 and ZMM the true-track peak lies inside |deta| 0.1 for every SA muon. TTbar keeps 10 of 11 loosely associated.',
         'BsToMuMu keeps 49 of 56 loosely associated. Its loose tail reaches 0.19 for 55 of 56 and 0.3 for the last.',
         'The loose association stops at |deta| 0.5 and cannot show tails beyond.',
         'Loose in eta means the SA muon nearest in phi within 0.05 at its station, with |deta| below 0.5.'],
        SEL5, P1NOTE)
    d['win-scan-overlap'] = side(
        'win-scan-overlap', 'Overlap, looser cuts gain only in BsToMuMu and TTbar', b['p2_o'], 1000, 679,
        'Overlap, share of truth muons with the true track inside and mean number of tracks inside, against the dphi and the deta window',
        ['SingleMuPt10, SingleMuPt100 and ZMM are flat past the chosen cuts.',
         'BsToMuMu gains in dphi, 48 of 54 at 0.08 and 51 at 0.16 to 0.2. It gains in deta, 49 of 56 at 0.1 and 55 at 0.19.',
         'TTbar gains in deta, 10 of 11 at 0.1 and 11 at 0.105.',
         'At the chosen cuts there are 1.01 to 1.20 tracks inside per SA muon, and the number rises slowly beyond.'],
        'Top, loose association. Bottom, around the truth-matched SA muon. Counts read from the table behind the plot.', P1NOTE)
    d['win-dphi-endcap'] = stack(
        'win-dphi-endcap', 'Endcap, the true track sits well inside the dphi window', b['p1dphi_e'], 1664, 383,
        'Endcap EMTF++ SA muons, dphi between the SA muon and tracks, true track against other tracks, five samples',
        ['Every truth-matched SA muon has its true track inside, 231, 311, 247, 25 and 18.',
         'With the loose association in phi BsToMuMu keeps 19 of 20, all other samples keep all.',
         'Other tracks are spread flat, at most 9 per bin of 0.01.',
         'Loose in phi means the SA muon nearest in eta within 0.3 with |dphi| below 1.'],
        SEL5, P1NOTE)
    d['win-deta-endcap'] = stack(
        'win-deta-endcap', 'Endcap, the true track sits well inside the deta window', b['p1deta_e'], 1664, 383,
        'Endcap EMTF++ SA muons, deta between the SA muon and tracks, true track against other tracks, five samples',
        ['The true-track peak lies inside |deta| 0.1 for every truth-matched SA muon.',
         'With the loose association in eta BsToMuMu keeps 18 of 20, all other samples keep all.',
         'The loose association stops at |deta| 0.5 and cannot show tails beyond.',
         'Loose in eta means the SA muon nearest in phi within 0.05 at its station, with |deta| below 0.5.'],
        SEL5, P1NOTE)
    d['win-scan-endcap'] = side(
        'win-scan-endcap', 'Endcap, looser cuts gain true tracks only in BsToMuMu', b['p2_e'], 1000, 679,
        'Endcap, share of truth muons with the true track inside and mean number of tracks inside, against the dphi and the deta window',
        ['SingleMuPt10, SingleMuPt100, ZMM and TTbar are flat past the chosen cuts.',
         'BsToMuMu stays at 19 of 20 in dphi up to 0.2. In deta it has 18 of 20 at 0.1, 19 at 0.115 and 20 at 0.265.',
         'At the chosen cuts there are 1.15 to 1.40 tracks inside per SA muon, and the number rises slowly beyond.'],
        'Top, loose association. Bottom, around the truth-matched SA muon. Counts read from the table behind the plot.', P1NOTE)
    d['win-barrel-deta'] = stack(
        'win-barrel-deta', 'Barrel deta window, 0.2, 0.5 or no cut', b['p3'], 1450, 470,
        'Barrel |deta| of the true track, and efficiency against tracks inside for windows 0.2, 0.5 and no eta cut',
        ['With the association by phi only (middle), 0.2 loses 2 to 6% of the true tracks and 0.5 loses none. Not checked.',
         'Widened to |deta| below 1.0 (right), 31 more barrel SA muons have the right phi and an eta off by 0.5 to 1.0. 24 of them are at the barrel edge, truth |eta| 0.78 to 0.97. They are the partial cases of the slope wrap of issue 5. Not checked.',
         'The barrel window stays at 0.5. The cost is that the SA muons with a wrapped eta, 115 of 173 at truth |eta| 0.8 and above, stay outside it. Not checked.'],
        'Barrel KMTF SA muons, prompt truth muons above 2 GeV, tracks above 2 GeV, |dphi| below 0.08. In the plot P is the association by phi only, '
        'nearest SA in phi within 0.05 with |deta| below 0.5, and "assoc. |deta|&lt;1.0" the same widened.',
        'Not independently checked. With P, the counts equal the checked numbers for SingleMuPt10, ZMM and TTbar. The cause of the 31 is from the barrel-eta study, its 24, 2 and 5 split is not checked.')
    d['win-bsmumu'] = side(
        'win-bsmumu', 'BsToMuMu, most muons below 5 GeV have no truth-matched SA muon', b['p4'], 1060, 431,
        'BsToMuMu, |dphi| against truth pT, and shares of muons with an SA muon and with the true track inside, per pT bin',
        ['At low pT the weak spot is the SA muon itself, more than the window.',
         'At pT 2 to 5 GeV, 17 of 207 muons have a truth-matched SA muon, and 15 have the true track inside the windows. Not checked.',
         'From 5 to 10 GeV, 66 of 123 have one, and all 66 have the true track inside. Not checked.',
         'So below 5 GeV most muons have no SA muon, and the window keeps 15 of the 17 that do. Between 0.08 and 0.2 in dphi the BsToMuMu overlap gains 48 to 51 of 54. Not checked.'],
        'RelValBsToMuMu, 200 events, prompt truth muons above 2 GeV at |eta| below 2.4, tracks above 2 GeV. In the plot T is the truth-matched SA muon and D the loose association in phi.',
        'Not independently checked, 200 events. The 100 event sample of the table is checked. The last bullet links this slide with the BsToMuMu line of the windows slide.')
    return d


def issue_slides(b):
    d = {}
    d['emtf-score'] = side(
        'emtf-score', 'No lost endcap muon has a nearby EMTF++ track at relevance 127', b['plot2'], 1000, 600,
        'EMTF++ relevance score of the track nearest each simulated endcap muon, lost muons above, found muons below',
        ['The lost muons do have tracks. The relevance cut throws them away.',
         'Their nearest tracks score just below the cut, 136 of 169 at 120 to 126.',
         'For found muons the nearest track mostly scores 127, 224 of 275. Not checked.',
         'A cut at 120 in place of exactly 127 keeps most of the lost tracks.'],
        'RelValSingleMuPt10, 500 events, prompt muons at |eta| 1.24 to 2.4, 444 muons. Nearest is the valid in-time vertex-constrained EMTF++ track nearest in dR, within 0.3.',
        'Lost muon scores are from the independent check. The found muon scores are new and not checked.')
    d['endcap-eff'] = side(
        'endcap-eff', 'SingleMuPt10 endcap muons are lost above |eta| 1.4, ZMM less, and relevance at least 120 recovers most', b['plot1'], 1060, 469,
        'Endcap SA efficiency against simulated muon |eta| for the release, relevance at least 120 and no relevance cut, SingleMuPt10 and ZMM',
        ['In SingleMuPt10 the loss grows with |eta|. At 2.2 to 2.4 the release finds 6 of 80 muons.',
         'Relevance at least 120 finds 411 of 444, and 67 of 80 at 2.2 to 2.4.',
         'In ZMM the loss is milder. The release finds 159 of 175, and relevance at least 120 finds 170.',
         'Dropping the cut finds 439 or 440 of 444 in two independent counts. The plot shows 440. Its cost is on the cost slide.'],
        'RelValSingleMuPt10 500 events, RelValZMM 260 events. Prompt truth muons above 2 GeV at |eta| 1.24 to 2.4. Found as defined on the words slide.',
        'Counts equal the independently checked numbers. The bypass study counts 439 without the relevance cut, its check 440, not investigated.')
    d['dt-stub-field'] = side(
        'dt-stub-field', 'The DT stub eta field holds z in cm, so the 0.3 eta test passes only by accident', b['plot4'], 1060, 477,
        'Barrel DT stub eta field against simulated muon eta, left as released, right with eta computed from z',
        ['OMTF candidates in the release cannot pick up barrel stubs.',
         'Only 5 of 1166 DT stubs pass the test, all near z = 0, and none of the 236 next to overlap muons. Not checked.',
         'With eta computed as asinh(z / R) of the station, 1112 of 1166 pass, and 198 of 236. The other 38 of 236 still fail, which we infer are stubs without a theta segment, placed at the chamber centre in z. Not checked.',
         'Tested against the OMTF candidates themselves, no DT stub passes.'],
        'RelValSingleMuPt10, 500 events. DT stubs in bunch crossing 0, each paired with the prompt simulated muon nearest in phi within 0.3. The muon eta stands in for the OMTF candidate eta.',
        'The stub counts are new and not checked. The independent check of the issue tested the OMTF candidates and found no DT stub passing.')
    d['overlap-eff'] = side(
        'overlap-eff', 'Overlap muons are lost below |eta| 1.0, and barrel stub eta from z recovers almost all', b['plot3'], 1060, 469,
        'Overlap SA efficiency against simulated muon |eta| for the release, barrel stub eta from z and no OMTF stub requirement, SingleMuPt10 and ZMM',
        ['The overlap loss comes almost entirely from the stub eta field.',
         'At |eta| 0.83 to 1.0 the release finds 22 of 53 SingleMuPt10 and 5 of 25 ZMM muons. With stub eta from z it finds 51 of 53 and 25 of 25.',
         'Stub eta from z finds 130 of 133 SingleMuPt10 muons. With relevance at least 120 as well it finds 131, adding the muon whose EMTF++ track has relevance 124.',
         'Dropping the OMTF stub requirement finds 132 of 133, against 130, but adds unmatched SA muons, 0.32 against 0.17 per event.'],
        'RelValSingleMuPt10 500 events, RelValZMM 260 events. Prompt truth muons above 2 GeV at |eta| 0.83 to 1.24. Found as defined on the words slide.',
        'Counts equal the independently checked numbers. The variants are GMT bypass reruns on the same events.')
    d['kmtf-aphi-plot'] = side(
        'kmtf-aphi-plot', 'The fix moves the KMTF vertex phi bias from -0.23 to +0.07 rad at 10 GeV', b['plot5'], 940, 609,
        'Charge times KMTF vertex phi minus generator phi, released against fixed, SingleMuPt10 and ZMM, full range and zoom',
        ['The wrapped constant pulls the vertex phi to one side.',
         'The fix brings most tracks closer to the true phi, 52 of 64 and 41 of 54.',
         'It leaves a bias of about +0.07 rad at 10 GeV and widens the ZMM tail. The 95% point of |dphi| goes from 0.136 to 0.230 rad.',
         'So the fix is needed but not enough. Our reading is that the vertex step needs retuning too.'],
        'One SingleMuPt10 file, 100 events, and one ZMM file, 84 events. KMTF tracks of the prompt list matched to a generator muon. The KMTF writes a prompt list and a displaced list of tracks.',
        'Counts and medians equal the independently checked numbers. The SingleMuPt10 95% points in the legend are not checked.')
    d['gmt-bypass-cost'] = side(
        'gmt-bypass-cost', 'Only dropping the relevance cut adds many unmatched SA muons', b['plot6'], 1100, 440,
        'Unmatched SA muons per event for each bypass variant, stacked by track finder, SingleMuPt10, ZMM and TTbar',
        ['The two chosen changes recover the lost muons at a small cost. Together they add 0.03 to 0.05 unmatched SA muons per event.',
         'Without the relevance cut there are 0.81 to 0.95 per event, almost all from EMTF++.',
         'Dropping the OMTF stub requirement adds 0.15 to 0.18, all from OMTF.'],
        'SingleMuPt10 500, ZMM 260, TTbar 200 events. Unmatched as defined on the words slide. Trigger rates are not measured.',
        'Counts by track finder equal the independently checked numbers. This version draws the segments without white edges, which hid the smallest ones in the earlier plot.')
    d['gmt-dedup'] = side(
        'gmt-dedup', 'Stubs of one muon seen by two track finders sit at the same phi but never compare equal', b['dphiL'], 900, 605,
        'Distance in phi between two stubs in one chamber, for one muon seen by two track finders, for pairs with an unmatched candidate, and for two different stubs, three samples',
        ['The GMT cleans KMTF against OMTF SA muons only through stubs that compare exactly equal.',
         'OMTF candidates carry hybrid copies of the DT stubs, with coordinates divided by 256 and quality set to 3, so a KMTF stub and its copy never compare equal. This is read from the code.',
         '952 of the 964 same-muon stub pairs have the same phi. 12 lie at 0.004 to 0.021 rad, 10 of them OMTF and EMTF++ pairs. The 964 include 864 OMTF and EMTF++ pairs. Not checked.',
         'Two different stubs in one barrel chamber can come as close, 5 or 6 pairs per sample within 0.001 rad. In SingleMuPt10 one pair in each panel sits at exactly the same phi. Not checked.'],
        'SingleMuPt10 500, ZMM 260, TTbar 200 events, bypass with relevance at least 120 and barrel stub eta from z. Code, Phase2L1TGMTStubProducer.cc lines 84 to 88 and MuonStub.cc lines 52 to 77.',
        'The stub pair counts are not independently checked. The check confirmed that KMTF and OMTF copies of one stub differ in coord1, coord2 and quality.', small=True)
    d['gmt-dedup-effect'] = side(
        'gmt-dedup-effect', 'Cleaning by stub position removes most KMTF and OMTF duplicates and loses one muon', b['dups'], 720, 600,
        'Duplicates, efficiency and unmatched SA muons per event with the stub-position cleaning off and on, three samples',
        ['A tested option counts two stubs in one chamber within 0.001 rad as the same stub.',
         'Barrel duplicates fall from 27 to 19 of 251 in SingleMuPt10 and from 13 of 114 to 3 of 113 in ZMM.',
         'Unmatched SA muons per event fall from 0.188 to 0.118 in SingleMuPt10 and from 0.223 to 0.104 in ZMM. One ZMM barrel muon is lost.',
         'The duplicates that remain pair two SA muons of one track finder, KMTF with KMTF, OMTF with OMTF or EMTF++ with EMTF++, plus one OMTF and EMTF++ pair in the SingleMuPt10 overlap.',
         'From the independent check, the removed unmatched KMTF SA muons lie within 0.1 in phi of a truth muon, 35 of 35 in SingleMuPt10, 31 with eta of opposite sign. They are KMTF copies of overlap muons with a wrapped eta, issue 5 (inferred).',
         'Tested, not adopted.'],
        'Same events and bypass as the previous slide. In the plot, r120bz is that bypass and r120bzd1 adds the option at 0.001 rad (interStubDPhiMax).',
        'All numbers on this slide are checked by an independent recomputation, which agrees on every one. The link to issue 5 is inferred from the eta of these muons.', small=True)
    d['gmt-dedup-tolerance'] = side(
        'gmt-dedup-tolerance', 'In these samples every tolerance gives the same output, and 0.001 rad keeps same-muon stubs together', b['tol'], 820, 620,
        'Change in KMTF SA muons, duplicates, unmatched SA muons and found muons against the tolerance, and the share of stub pairs within each tolerance, three samples',
        ['Top, every tolerance from 0 to pi gives the same output in each sample, so the data set no upper limit. Values other than 0.001 and 0.03 come from a python emulation of the cleaner. Not checked.',
         'Bottom, same-muon pairs all lie within 0.021 rad. Different stubs in one barrel chamber are 6 to 14% within 0.001 rad and 75 to 90% within 0.03. Different endcap stubs, none within 0.001. Not checked.',
         'No two muons share a chamber here, so the risk that a wide window merges two muons is not measured.',
         '0.001 rad is the recommended tolerance.'],
        'Same events and bypass as the previous slides. interStubDPhiMax is the tolerance, off is the release stub comparison. tps stubs are all stubs of one chamber in bunch crossing 0.',
        'The check confirmed that 0.001, 0.03 and 0.03 with eta and z cuts give identical outputs. The 67-point scan and the stub pair shares are not checked.', small=True)
    d['barrel-eta-wrap'] = side(
        'barrel-eta-wrap', 'Barrel SA eta flips sign above |eta| about 0.85 because the DT theta slope wraps in 16 bits', b['wrap'], 900, 489,
        'Left, DT theta stub slope k against the truth slope with the wrap line. Right, barrel SA eta against truth eta, the 31 barrel-edge muons circled',
        ['The DT emulator writes the theta slope as k, the slope times 2 to the 15, a plain int. The GMT stub conversion casts it to 16 bits, so a slope of 1 or more wraps to the opposite sign.',
         'A clamp exists, but only for stubs without a theta segment.',
         'The KMTF SA eta comes from the fitted slope alone, so it follows the wrapped k.',
         'In five samples the barrel SA eta has the opposite sign for 63 of 66 muons at truth |eta| 0.9 to 1.0, 34 of 42 at 1.0 to 1.3, 28 of 101 at 0.8 to 0.9 and 26 of 938 below 0.8. At 0.9 and above, 90 of the 97 lie on the predicted wrapped eta.',
         'SA eta between the two lines at |eta| 0.8 to 1.05 we infer comes from fits that mix wrapped and unwrapped stubs.'],
        'L1TPhase2GMTBarrelStubProcessor.cc line 146, ap_int&lt;16&gt; k, clamp at lines 165 to 173. KMTFCore.cc lines 1249 to 1252. Barrel SA muons associated by phi only, within 0.05 at MB1 or MB2, no eta bound. Left, SingleMuPt10 stubs.',
        'The sign counts are from the independent check, which confirmed the code chain line by line. The plot title still says not checked, and its 70 of 74 is the study number for |eta| 0.9 to 1.1.', small=True)
    return d


def text_slides():
    d = {}
    d['words'] = '''<section id="words">
<h2>Words used on the emulator slides</h2>
<div class="cols">
<div class="col">
<ul class="small">
<li>The Global Muon Trigger (GMT) builds the L1 standalone (SA) muons from the tracks of three track finders, the Kalman track finder (KMTF) in the barrel, the overlap track finder (OMTF) and the endcap track finder (EMTF++).</li>
<li>EMTF++ gives each track a relevance score from 0 to 127, read from a network lookup table. The GMT also keeps only tracks with quality above 3, the track quality cut.</li>
<li>The KMTF writes two track lists, a prompt list and a displaced list, which feed the prompt and the displaced SA muons.</li>
</ul>
</div>
<div class="col">
<ul class="small">
<li>A prompt truth muon is a simulated muon of the signal interaction made within 1 cm of the beam line, above 2 GeV.</li>
<li>A truth muon is found when an SA muon lies within dR 0.1 of the truth muon position at ME2 or MB2, or at ME1 or MB1 when it has no station 2 position.</li>
<li>An SA muon is unmatched when no simulated muon of the signal interaction above 0.5 GeV has a position at ME1, ME2, MB1 or MB2 within dR 0.3. Pileup muons are not in the simulated truth, so this is an upper bound on fakes.</li>
<li>Regions are by true |eta|, barrel below 0.83, overlap 0.83 to 1.24, endcap 1.24 to 2.4. The window slides instead split SA muons by the track finder that built them.</li>
</ul>
</div>
</div>
<p class="pg">PG</p>
<aside>Each definition is worded the same wherever it is used. The found rule is in eff_fake.py of the bypass study and in the independent check, analyse.py.</aside>
</section>
'''
    d['emtf-rels'] = '''<section id="emtf-rels">
<h2>169 of 444 endcap muons lose their L1 SA muon at a relevance cut in the GMT</h2>
<div class="cols">
<div class="col">
<ul>
<li>EMTF++ gives each track a relevance score of at most 127. The GMT keeps an EMTF++ track only if the score is exactly 127.</li>
<li>All 169 lost muons have a valid in-time EMTF++ track within dR 0.3. None scores 127.</li>
<li>For 165 of them the relevance cut is the only cut failed. The other 4 also fail the track quality cut.</li>
<li>Without the relevance cut 439 or 440 of 444 are found, in two independent counts. 440 equals 275 plus 165.</li>
</ul>
<p class="code">Phase2L1TGMTFwdMuonTranslator.cc:131<br>if (track.emtfRels() != 127) { continue; }</p>
</div>
<div class="col">
<table>
<tr><th>|eta|</th><th>lost</th></tr>
<tr><td>1.24 to 1.4</td><td>0 of 44</td></tr>
<tr><td>1.4 to 1.6</td><td>19 of 86</td></tr>
<tr><td>1.6 to 1.8</td><td>17 of 94</td></tr>
<tr><td>1.8 to 2.0</td><td>19 of 70</td></tr>
<tr><td>2.0 to 2.2</td><td>40 of 70</td></tr>
<tr><td>2.2 to 2.4</td><td>74 of 80</td></tr>
</table>
</div>
</div>
<p class="source">RelValSingleMuPt10, 500 events, prompt 10 GeV muons at |eta| 1.24 to 2.4. Lost means not found, as defined on the words slide.</p>
<p class="pg">PG</p>
<aside>Measured on a rerun of the emulator and checked by an independent recomputation. The relevance score comes from a network lookup table (ActivationLut.cc), where only 30 of 1024 addresses give 127. The bypass study counts 439 without the cut, its check 440, not investigated.</aside>
</section>
'''
    d['barrel-stub-eta'] = '''<section id="barrel-stub-eta">
<h2>35 of 134 overlap muons lose their L1 SA muon, mostly because barrel stubs carry z in the eta field</h2>
<div class="cols">
<div class="col">
<ul>
<li>The GMT attaches a stub to an OMTF candidate only when |deta| &lt; 0.3, among other conditions.</li>
<li>For barrel DT stubs the eta field holds z in cm, up to about 650. No DT stub passes.</li>
<li>The cleaner keeps only candidates with more than one stub, so these OMTF candidates are removed.</li>
<li>For 33 of the 35 an OMTF candidate with fewer than two stubs lies within dR 0.1. We infer that the stub eta explains these 33. The loss is 32 of 54 at |eta| 0.83 to 1.0.</li>
<li>Stub eta from z recovers 31 of the 33. In the other two only one DT stub and no CSC stub lie near the candidate, so it still has fewer than two stubs. Not checked.</li>
</ul>
</div>
<div class="col">
<p class="code">L1TPhase2GMTBarrelStubProcessor.cc:179 and 182<br>setOfflineQuantities(globalPhi, ..., zPhys, kPhys)</p>
<p class="code">Phase2L1TGMTFwdMuonTranslator.cc:233-235<br>deltaPhi &lt; 0.3 &amp;&amp; deltaEta &lt; 0.3</p>
<p class="code">SAMuonCleaner.cc:48<br>if (source.stubs().size() &gt; 1)</p>
</div>
</div>
<p class="source">RelValSingleMuPt10, 500 events, prompt 10 GeV muons at |eta| 0.83 to 1.24. One of the 35 has no muon hits, so the bypass study counts 133 overlap muons and 34 lost.</p>
<p class="pg">PG</p>
<aside>Measured on a rerun of the emulator and checked by an independent recomputation. The 31 of 33 recovered is not checked. Of the other two lost muons, one has an EMTF++ track with relevance 124 and one has no muon hits.</aside>
</section>
'''
    d['kmtf-aphi'] = '''<section id="kmtf-aphi">
<h2>KMTF steps phi to the vertex with a wrapped constant</h2>
<div class="cols">
<div class="col">
<ul>
<li>The step from station 1 to the vertex multiplies the curvature by aPhi[0] = 5.653.</li>
<li>It is held in ap_fixed&lt;15,2&gt;, range -2 to 2, and becomes 1.653.</li>
<li>Only the KMTF vertex phi changes. The L1 SA muons use phi at station 1 and are bit for bit the same after the fix. muHLT is not affected.</li>
</ul>
<p class="code">KMTFCore.cc:570<br>ap_fixed&lt;BITSPARAM+1,2&gt;(aPhi_[step-1]) * K</p>
</div>
<div class="col">
<table>
<tr><th>Median of q times (vertex phi minus true phi)</th><th>released</th><th>fixed</th></tr>
<tr><td>SingleMuPt10, 64 tracks</td><td>-0.229</td><td>+0.066</td></tr>
<tr><td>ZMM, 54 tracks</td><td>-0.065</td><td>+0.014</td></tr>
</table>
<p style="margin-top:24px">The fixed vertex phi is closer to the true phi for 52 of 64 and 41 of 54 tracks. A bias of about +0.07 rad remains at 10 GeV, which is not understood.</p>
</div>
</div>
<p class="source">One SingleMuPt10 file, 100 events, and ZMM file 1, 84 events. KMTF tracks of the prompt list matched to a generator muon. q is the charge of the generator muon. Values in rad.</p>
<p class="pg">PG</p>
<aside>Measured on released and fixed reruns and checked by an independent recomputation, whose median for SingleMuPt10 fixed is +0.066. A search of the release finds no reader of the vertex phi apart from printouts. A bug report is drafted and not sent.</aside>
</section>
'''
    d['kmtf-other-wraps'] = '''<section id="kmtf-other-wraps">
<h2>Two more KMTF constants wrap with no effect, and a fix must widen the product too</h2>
<table>
<tr><th>Where</th><th>Value</th><th>Becomes</th><th>Effect today</th></tr>
<tr><td>KMTFCore.cc:582</td><td>aPhiB[0] = -2.02 in ap_fixed&lt;14,1&gt;</td><td>-0.020</td><td>none, overwritten at step 1</td></tr>
<tr><td>KMTFCore.cc:584</td><td>bPhiB[0] = -1 in ap_ufixed&lt;15,1&gt;</td><td>+1.0</td><td>none, overwritten at step 1</td></tr>
<tr><td>KMTFCore.cc:570</td><td>16-bit product of the wrapped constant and K</td><td>wraps for |K| above 19820</td><td>vertex phi of 1 displaced-list track per sample</td></tr>
</table>
<p style="margin-top:40px">With the correct 5.653 the 16-bit product would overflow for |K| above 5796, pT below about 4.5 GeV. So a fix of aPhi[0] must widen the product too.</p>
<p class="source">Same reruns as the previous slide. K is the track curvature at the muon station in hardware units. The displaced list is the second KMTF track list, cleaned with the ranking without vertex constraint.</p>
<p class="pg">PG</p>
<aside>Measured with a compiled test of the conversions and on the released and fixed reruns, and checked by an independent recomputation. All other configured KMTF constants are in range. The gain lookup tables were not checked.</aside>
</section>
'''
    d['gmt-bypass'] = '''<section id="gmt-bypass">
<h2>Two GMT changes recover 136 of 169 lost endcap and 32 of 34 lost overlap SingleMuPt10 muons</h2>
<table>
<tr><th>Variant</th><th>SingleMu barrel</th><th>SingleMu overlap</th><th>SingleMu endcap</th><th>ZMM overlap</th><th>ZMM endcap</th><th>Unmatched per event, SingleMu</th><th>ZMM</th><th>TTbar</th></tr>
<tr><td style="white-space:nowrap">Released</td><td>244/279</td><td>99/133</td><td>275/444</td><td>57/78</td><td>159/175</td><td>0.16</td><td>0.18</td><td>0.09</td></tr>
<tr><td style="white-space:nowrap">Relevance at least 120</td><td>244/279</td><td>100/133</td><td>411/444</td><td>57/78</td><td>170/175</td><td>0.17</td><td>0.19</td><td>0.11</td></tr>
<tr><td style="white-space:nowrap">Barrel stub eta from z</td><td>251/279</td><td>130/133</td><td>275/444</td><td>78/78</td><td>159/175</td><td>0.17</td><td>0.21</td><td>0.11</td></tr>
<tr><td style="white-space:nowrap">Both changes</td><td>251/279</td><td>131/133</td><td>411/444</td><td>78/78</td><td>170/175</td><td>0.19</td><td>0.22</td><td>0.13</td></tr>
<tr><td style="white-space:nowrap">No relevance cut</td><td>244/279</td><td>100/133</td><td>439 or 440/444</td><td>57/78</td><td>175/175</td><td>0.81</td><td>0.95</td><td>0.92</td></tr>
</table>
<ul class="small" style="margin-top:20px">
<li>Duplicates grow. In SingleMu, found muons with two or more SA muons go from 17 of 244 to 27 of 251 in the barrel and from 11 of 99 to 29 of 131 in the overlap. Most added ones pair a KMTF and an OMTF SA muon, which the GMT does not clean against each other.</li>
<li>The release barrel loss, 35 of 279, is not from these two cuts. It is listed on the observations slide.</li>
</ul>
<p class="source">SingleMuPt10 500 events, ZMM files 1 to 3 with 260 events, TTbar 200 events. Found, unmatched and regions as defined on the words slide. 439 or 440 are two independent counts.</p>
<p class="pg">PG</p>
<aside>Checked by an independent recomputation from the bypass outputs and the truth ntuples. It agrees on every count but the no relevance cut endcap, 440 against 439, not investigated. The bypass is a test copy, not a proposed fix.</aside>
</section>
'''
    d['open-obs'] = '''<section id="open-obs">
<h2>Observations not yet understood</h2>
<ul>
<li>The release does not find 35 of 279 SingleMuPt10 barrel muons. 18 have an SA muon at the right phi with eta off by 0.1 or more, 15 of them by less than 0.5, and 5 of the 18 are at truth |eta| 0.78 and above, where the slope wraps. 17 have no SA muon within 1.5 rad in phi, 6 of them in 3 events with no SA muon at all. 9 of the 17 are at truth |eta| 0.16 to 0.21. Not checked.</li>
<li>The endcap loss at |eta| 2.0 to 2.2 differs between files, 1 of 10 muons in one file and 39 of 60 in the other four. Not checked.</li>
<li>Some EMTF++ tracks carry the full-scale pT, 255.97 GeV, the largest 13-bit pT code. Two 10 GeV endcap muons are found by SA muons of 255.97 GeV from tracks of quality 15 and relevance 127. Not checked.</li>
<li>One 100 GeV barrel muon has an SA muon of 7.2 GeV built from DT station 2 hits about 75 cm off its path. Its track is right. The hits are probably from a secondary particle.</li>
</ul>
<p class="source">RelValSingleMuPt10, 500 events, and RelValSingleMuPt100, 300 events. Found as defined on the words slide. Comparing at MB1 in place of MB2 finds none of the 35 barrel muons.</p>
<p class="pg">PG</p>
<aside>None is established as an emulator issue. The barrel loss counts are from studies/sa-loss/2026-12-13-barrel-loss. In ZMM the release misses 21 of 131 barrel muons, 18 of them with an SA muon at the right phi and the wrong eta.</aside>
</section>
'''
    return d


def overview_text():
    d = {}
    d['issues-intro'] = '''<section id="issues-intro" class="divider">
<h2>Issues found in the Phase-2 L1 muon emulation</h2>
<p>Found while matching L1 SA muons to tracks. None of these emulator issues has been reported yet.</p>
<div class="cols" style="margin-top:24px">
<div class="col">
<h3>Issues</h3>
<ul>
<li>Endcap SA muons dropped by a relevance cut in the GMT.</li>
<li>Overlap SA muons lost because barrel stubs carry z in the eta field.</li>
<li>KMTF vertex phi uses a wrapped constant.</li>
<li>Two more wraps with no effect, and a product a fix must widen.</li>
<li>Barrel SA eta flips sign above |eta| about 0.85, because the DT theta slope wraps.</li>
<li>KMTF and OMTF duplicates are not cleaned against each other.</li>
</ul>
</div>
<div class="col">
<h3>Remedies</h3>
<ul>
<li>A bypass of the two GMT cuts, tested.</li>
<li>Cleaning of KMTF and OMTF duplicates by stub position, tested, not adopted.</li>
</ul>
<h3 style="margin-top:24px">Observations, not established as issues</h3>
<ul>
<li>A barrel loss in the release, a file-to-file endcap difference, full-scale EMTF++ pT, and one SA muon built from stray hits.</li>
</ul>
</div>
</div>
<p class="pg">PG</p>
<aside>Each issue comes from a rerun of the emulator that reproduces the stored L1 SA muons. The next slide defines the words used.</aside>
</section>
'''
    d['open'] = '''<section id="open">
<h2>What is open</h2>
<div class="cols">
<div class="col">
<h3>Not done yet</h3>
<ul>
<li>Inside-out has no results yet.</li>
<li>Path B has not been compared with Path A.</li>
<li>Which L1 seeds count as an L1 muon accept is still open.</li>
<li>Trigger rates and fakes are not measured. MinBias is not copied yet.</li>
<li>None of these emulator issues has been reported yet. A bug report for the KMTF constant and a joint report are drafted and not sent.</li>
</ul>
</div>
<div class="col">
<h3>Tested, not adopted</h3>
<ul>
<li>Duplicate cleaning by stub position at 0.001 rad removes most KMTF and OMTF duplicates. The duplicates left are within one track finder.</li>
</ul>
<h3 style="margin-top:24px">Decided</h3>
<ul>
<li>The barrel window stays at 0.5. Barrel SA muons with a wrapped eta stay outside it.</li>
</ul>
</div>
</div>
<p class="pg">PG</p>
<aside>State as of 13:24 PT, 13 December. The duplicate cleaning at 0.001 rad is being tried in the ntuple bypass list, and its adoption waits for the tolerance plot. The 5 of the 31 barrel-edge muons below |eta| 0.78 and the cause of the mismeasured theta slopes are open.</aside>
</section>
'''
    return d


def edit(path, pairs):
    s = open(path).read()
    for a, b2 in pairs:
        assert a in s, (path, a[:60])
        s = s.replace(a, b2)
    open(path, 'w').write(s)


# ---------------- overview v4
ov = {**windows_slides(O), **issue_slides(O), **text_slides(), **overview_text()}
for k, v in ov.items():
    open(f'{OV}/slides/{k}.html', 'w').write(v)
edit(f'{OV}/slides/outside-in-sa.html', [
    ('<li>So outside-in also starts from the L1 standalone (SA) muons. Path B still uses the L1 tracker muons as well.</li>',
     '<li>So outside-in also starts from the L1 standalone (SA) muons. Path B still uses the L1 tracker muons as well.</li>\n'
     '<li>The Global Muon Trigger (GMT) builds them from the Kalman (KMTF), overlap (OMTF) and endcap (EMTF++) track finders.</li>'),
    ('<li>All 34 leave hits in at least two muon stations.</li>\n', ''),
    ('<li>The general track is swum out to that surface. The SA muon is not moved.</li>', '<li>The general track is swum out to that surface.</li>')])
edit(f'{OV}/slides/windows.html', [
    ('<li>Barrel SA eta is coarse. For barrel SA muons associated by phi only, a looser selection, a 0.2 window loses the true track for 10 of 234 ZMM and 11 of 202 SingleMuPt100 muons. The 0.5 window loses 1 of these 436.</li>',
     '<li>Barrel SA eta is coarse. For barrel SA muons associated by phi only, a looser selection, a 0.2 window loses the true track for 10 of 234 ZMM and 11 of 202 SingleMuPt100 muons. The 0.5 window keeps all 436 in eta. One has its true track just outside in dphi.</li>'),
    ('<li>A. Yagil expects these to gain mostly from inside-out, "Bsmumu is challenging at low pT and will likely benefit mostly from in-out" (13 Dec). This is an expectation. Inside-out has no results yet.</li>',
     '<li>BsToMuMu at low pT is expected to gain mostly from inside-out, not yet shown.</li>'),
    ('<p class="small" style="margin-top:16px">Each cell gives true track inside k/N, then the mean number of tracks above 2 GeV inside. Columns are the track finder that built the SA muon. dR is the distance in eta and phi. ZMM is five files of 84 to 91 events.</p>',
     '<p class="small" style="margin-top:16px">Each cell gives true track inside k/N, then the mean number of tracks above 2 GeV inside. Columns are the track finder that built the SA muon. ZMM is five files of 84 to 91 events. ' + TRUTHM.replace(' Regions are the track finder that built the SA muon.', '') + ' N counts such muons with a truth-matched track.</p>'),
    ('<p class="source">N counts prompt truth muons (production radius below 1 cm) above 2 GeV with an SA muon within dR 0.1 at its station and a truth-matched track. Phi only takes the SA muon nearest in phi, |dphi| &lt; 0.05, |deta| &lt; 0.5.</p>',
     '<p class="source">Phi only takes the SA muon nearest in phi within 0.05, with |deta| below 0.5.</p>')])
# page numbers as text, CSS counter removed
edit(f'{OV}/deck.css', [('.pg::after { content: counter(page); }\n', '')])
for f in os.listdir(f'{OV}/slides'):
    p = f'{OV}/slides/{f}'; s = open(p).read()
    s = s.replace('<div class="pg"></div>', '<p class="pg">PG</p>'); open(p, 'w').write(s)
d = json.load(open(f'{OV}/deck.json'))
d['title'] = 'muHLT overview 2026-12-13-v4'
d['order'] = ['cover', 'bottom-line', 'two-paths', 'outside-in-sa', 'windows',
              'win-dphi-barrel', 'win-deta-barrel', 'win-scan-barrel', 'win-barrel-deta',
              'win-dphi-overlap', 'win-deta-overlap', 'win-scan-overlap', 'win-bsmumu',
              'win-dphi-endcap', 'win-deta-endcap', 'win-scan-endcap',
              'issues-intro', 'words', 'emtf-rels', 'emtf-score', 'endcap-eff', 'barrel-stub-eta', 'dt-stub-field', 'overlap-eff',
              'kmtf-aphi', 'kmtf-aphi-plot', 'kmtf-other-wraps', 'barrel-eta-wrap', 'gmt-bypass', 'gmt-bypass-cost',
              'gmt-dedup', 'gmt-dedup-effect', 'gmt-dedup-tolerance', 'open-obs', 'open']
json.dump(d, open(f'{OV}/deck.json', 'w'))

# ---------------- issues v5
# The issues deck keeps its own, more detailed text slides (emtf-rels, barrel-stub-eta, kmtf-aphi, kmtf-other-wraps,
# gmt-bypass, open-obs), with targeted edits only. Plot slides and the words slide are shared with the overview.
iss = {**issue_slides(I), 'words': text_slides()['words']}
for k, v in iss.items():
    open(f'{IS}/slides/{k}.html', 'w').write(v)
edit(f'{IS}/slides/emtf-rels.html', [
    ('<li>For 165 the relevance cut is the only cut failed. The other 4 also fail the quality cut.</li>',
     '<li>For 165 the relevance cut is the only cut failed. The other 4 also fail the track quality cut.</li>'),
    ('<tr><td>2.2 to 2.4</td><td>74 of 80</td></tr>\n</table>',
     '<tr><td>2.2 to 2.4</td><td>74 of 80</td></tr>\n</table>\n<p style="margin-top:24px">Without the relevance cut 439 or 440 of 444 are found, in two independent counts.</p>')])
edit(f'{IS}/slides/barrel-stub-eta.html', [
    ('is removed this way, 18 with one stub and 15 with none.</li>',
     'is removed this way, 18 with one stub and 15 with none. We infer that the stub eta explains these 33.</li>'),
    ('<p>32 of 54 muons lost at |eta| 0.83 to 1.0, 3 of 80 at 1.0 to 1.24.</p>',
     '<p>32 of 54 muons lost at |eta| 0.83 to 1.0, 3 of 80 at 1.0 to 1.24.</p>\n<p>Stub eta from z recovers 31 of the 33. In the other two only one DT stub and no CSC stub lie near the candidate. Not checked.</p>')])
edit(f'{IS}/slides/kmtf-aphi.html', [('<td>+0.067</td>', '<td>+0.066</td>')])
edit(f'{IS}/slides/gmt-bypass.html', [('<td>No relevance cut</td><td>439/444</td>', '<td>No relevance cut</td><td>439 or 440/444</td>')])
edit(f'{IS}/slides/open-obs.html', [
    ('<li>The endcap loss at |eta| 2.0 to 2.2',
     '<li>The release does not find 35 of 279 SingleMuPt10 barrel muons. 18 have an SA muon at the right phi with eta off by 0.1 or more, 15 of them by less than 0.5, and 5 of the 18 are at truth |eta| 0.78 and above, where the slope wraps. '
     '17 have no SA muon within 1.5 rad in phi, 6 of them in 3 events with no SA muon at all. 9 of the 17 are at truth |eta| 0.16 to 0.21. Not checked.</li>\n'
     '<li>The endcap loss at |eta| 2.0 to 2.2')])
d = json.load(open(f'{IS}/deck.json'))
d['title'] = 'muhlt L1 muon emulator issues 2026-12-13-v5'
d['order'] = ['cover', 'words', 'emtf-rels', 'emtf-score', 'endcap-eff', 'barrel-stub-eta', 'dt-stub-field', 'overlap-eff', 'kmtf-aphi',
              'kmtf-aphi-plot', 'kmtf-other-wraps', 'barrel-eta-wrap', 'gmt-bypass', 'gmt-bypass-cost', 'gmt-dedup', 'gmt-dedup-effect',
              'gmt-dedup-tolerance', 'open-obs']
json.dump(d, open(f'{IS}/deck.json', 'w'))
# the issues deck has no overview slides, so its slides point to the words slide of its own; the overview css lines it needs
css = open(f'{IS}/deck.css').read()
if '.plotrow' not in css:
    css += open(f'{OV}/deck.css').read().split('.small { font-size:24px; }')[1]
if '.small {' not in css:
    css += '.small { font-size:24px; }\n.cols3 { display:flex; gap:56px; }\n'
open(f'{IS}/deck.css', 'w').write(css)

# page numbers from the order, as text
for base in (OV, IS):
    d = json.load(open(f'{base}/deck.json'))
    for i, sid in enumerate(d['order'], 1):
        p = f'{base}/slides/{sid}.html'; s = open(p).read()
        s = s.replace('<p class="pg">PG</p>', f'<p class="pg">{i}</p>')
        s = re.sub(r'<p class="pg">\d+</p>', f'<p class="pg">{i}</p>', s)
        open(p, 'w').write(s)
    extra = set(f[:-5] for f in os.listdir(f'{base}/slides')) - set(d['order'])
    print(base, len(d['order']), 'slides; files not in order:', extra)
