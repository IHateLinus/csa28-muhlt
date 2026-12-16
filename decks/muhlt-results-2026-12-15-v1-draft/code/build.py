"""Write the slides. Numbers are read from the saved tables, so a rerun of this file updates the deck. A table that does not exist yet shows as 'running'.
usage: build.py   then render.py <firefox profile dir>"""
import csv,os,json,re
H=os.path.dirname(os.path.abspath(__file__)); R=H+'/../../../'; S=R+'studies/io-match/2026-12-15-final-table/out/'; S0=R+'studies/timing/2026-12-15-two-paths-consistent/out/'; P=H+'/../project/'
rd=lambda f:list(csv.DictReader(open(f))) if os.path.exists(f) else []
F={(r['path'],r['sample'],r['region'],r['pt']):(int(r['found']),int(r['muons'])) for r in rd(S+'found.csv')}
fk={(r['path'],r['quantity']):int(r['count']) for r in rd(S+'minbias.csv')}; cells={}
D0={(r['path'],r['sample'],r['region'],r['pt']):r['found'] for r in rd(S0+'found.csv')}; f0={(r['path'],r['quantity']):r['count'] for r in rd(S0+'minbias.csv')}
for r in rd(S+'minbias_cells.csv'): cells[r['path'],r['kind'],r['region']]=cells.get((r['path'],r['kind'],r['region']),0)+int(r['objects'])
EV=2750; G=['barrel','overlap','endcap']
pc=lambda p,s,g='all',b='all':f"{100*F[p,s,g,b][0]/F[p,s,g,b][1]:.0f}%"; n=lambda p,s,g='all':str(F[p,s,g,'all'][0]); fe=lambda p:f"{fk[p,'fake objects']/EV:.2f}"
def tab(head,rows,cls=''):
    o='<table'+(f' class="{cls}"' if cls else '')+'><tr>'+''.join(f'<th{" class=num" if i else ""}>{h}</th>' for i,h in enumerate(head))+'</tr>'
    return o+''.join('<tr>'+''.join(f'<td{" class=num" if i else ""}>{c}</td>' for i,c in enumerate(r))+'</tr>' for r in rows)+'</table>'
ul=lambda *x:'<ul>'+''.join(f'<li>{i}</li>' for i in x)+'</ul>'
TM={(r['path'],r['sample'],r['row']):float(r['mean']) for r in rd(S+'times.csv')}
def t(p,k,s='mb'): return 'running' if not TM else f"{TM[p,s,k]:.0f}" if (p,s,k) in TM else '0'
FX={}  # release with the fixed L1, filled from its study when it is done
fx=R+'studies/io-match/2026-12-15-release-fixed-l1/out/deck.json'
if os.path.exists(fx): FX=json.load(open(fx))
w=lambda k:FX.get(k,'running')
X=json.load(open(H+'/late.json')) if os.path.exists(H+'/late.json') else {}
w2=lambda k:X.get(k,'running')
SL=[]
def slide(i,title,body,src,refs=''): SL.append((i,title,body,src,refs))
B,Z='BsToMuMu','ZMM'
slide('summary','With the L1 bug fixed, both find about 80% of the muons. Ours needs no private tracking, and has more fakes before the L1 match.',
 tab(['','Release, L1 as released','Release, L1 fixed','New'],[['<b>Muons for everybody</b>','','','no L1'],['BsToMuMu muons found',pc('R',B),pc('R fix',B),pc('N all',B)],['Z muons found',pc('R',Z),pc('R fix',Z),pc('N all',Z)],['Fakes per MinBias event',fe('R'),fe('R fix'),fe('N all')],
  ['<b>Muons for the trigger decision</b>','','','matched to the fixed L1'],['BsToMuMu muons found',pc('R',B),pc('R fix',B),pc('N trigger fix',B)],['Fakes per MinBias event',fe('R'),fe('R fix'),fe('N trigger fix')],['<b>CPU time per MinBias event</b>',w2('TIME_R'),'not measured',w2('TIME_N')]]),
 'Muons above 3 GeV, |η| &lt; 2.4. PU200, CMSSW_20_1_0_pre5. Errors are below 1% for BsToMuMu, 2% for Z and 0.01 for fakes. The time leaves out global tracking and our standalone muon.','regions,timing,definitions')
slide('design','One set of muons in every event. It serves everybody and the trigger.',
 tab(['','Release HLT','New'],[['Starts from','L1 muons','all global tracks above 3 GeV'],['Tracking','its own','none'],['Muon for everybody','the same L1 muons','every track with segments in 2 stations'],['Muon for the trigger','the same L1 muons','one of these, matched to an L1 muon'],['Muons the tracker misses','a fit seeded by L1','our own standalone muon']]).replace('class=num','class=lft'),
 'Global tracks are the tracks the HLT makes anyway for everybody.','cuts,definitions')
slide('eff','We find more in the endcap at 3 to 4 GeV. With the L1 fixed, the release finds more in the barrel below 5 GeV.','<img src="assets/eff_all.png" style="width:1680px">','Of the 402 barrel muons at 3 to 4 GeV, 214 do not reach two stations.','regions,l1bug')
slide('fakes','Our extra fakes are in the endcap at 3 to 4 GeV.','<img src="assets/fakes_all.png" style="width:1680px">','In all other bins together we have 125 fakes, the release with the fixed L1 has 134. Error bars are statistical. Pileup repeats between events, so the true errors are a little larger.','regions,definitions')
slide('trigger','For the trigger, we have half the fakes. We lose muons in the barrel.',
 tab(['L1 fixed for both','Release HLT','New'],[['BsToMuMu muons found']+[f"{n(p,B)} of 3720, {pc(p,B)}" for p in('R fix','N trigger fix')]]+[[f'&nbsp;&nbsp;&nbsp;{g}']+[pc(p,B,g) for p in('R fix','N trigger fix')] for g in G]+[['Z muons found']+[pc(p,Z) for p in('R fix','N trigger fix')],['Fakes per MinBias event',fe('R fix'),fe('N trigger fix')]])
 +ul('The loss is 9 points in the barrel and 5 points in the overlap.',f"In the endcap we gain 2 points, with {cells['N trigger fix','fake','endcap']} fakes against {cells['R fix','fake','endcap']} in 2750 events."),'This is not a trigger rate. No trigger threshold is applied.','l1fixed,regions')
slide('time','TIME_TITLE','TIME_BODY','One thread, L1 as released, isolation left out.','timing')
slide('standalone','With a time cut, our standalone muon adds muons and almost no fakes.','SA_BODY',X.get('SA_SRC',''),'satime')
slide('open','What is still missing.',ul('Trigger rates. They need a trigger threshold and a much larger sample.','Isolation, for both chains.','The fakes at 3 to 4 GeV in the endcap.','The CPU time of our standalone muon.','The barrel, where the release finds more.'),'','')
BK=''
Q5=('R','R fix','N all','N trigger','N trigger fix')
slide('regions',BK+'Muons found and fakes by region.',tab(['','Muons','Release, L1 released','Release, L1 fixed','New, no L1','New, L1 released','New, L1 fixed'],[[f'{l}, {g}',str(F['R',y,g,'all'][1])]+[n(p,y,g) for p in Q5] for y,l in((B,B),(Z,'Z')) for g in G+['all']]+[[f'Fakes, {g}','']+[str(cells.get((p,'fake',g),0)) for p in Q5] for g in G]+[['Fakes, all','']+[str(fk[p,'fake objects']) for p in Q5]],'small'),'Fakes are counts in 2750 MinBias events. The last two columns are our muons matched to an L1 muon.','')
slide('cuts',BK+'The direction cut halves our fakes and costs about 1% of the muons.',tab(['New, all muons','BsToMuMu found of 3720','Fakes in 2750 events'],[['Position cut only',D0['N all, no dir','BsToMuMu','all','all'],f0['N all, no dir','fake objects']],['Position and direction cut',n('N all','BsToMuMu'),str(fk['N all','fake objects'])]])+ul('A track is a muon when it matches DT or CSC segments in at least two stations.','The position cut is on the distance over its error. The direction cut is on the angle.','Our own matching code gives nearly the same result as the release code on the same tracks.'),'Cuts are set on even events and tested on odd events. The form of the position formula was adjusted on odd events in an earlier study. The direction cut keeps 98% of true muons in each of two views.','')
slide('l1bug',BK+'The L1 tracker muon has a bug in the barrel.',ul('The barrel stubs carry z and slope. The L1 muon code reads them as η.','We fixed it in our copy. L1 then finds 2083 of 3547 barrel muons. Before it found 742.','The release HLT then finds 2927 of 3720 BsToMuMu muons above 3 GeV. Before it found 2176.'),'The L1 counts are for BsToMuMu muons above 2 GeV in all events. The fix also changes the L1 muons in the endcap a little. Full list of L1 issues in the deck muhlt L1 muon emulator issues 2026-12-15-v6, slides 18 to 22.','')
slide('l1fixed',BK+'With the L1 as released, both chains lose most barrel muons.',
 tab(['L1 as released for both','Release HLT','New, for the trigger'],[['BsToMuMu muons found']+[f"{n(p,B)} of 3720, {pc(p,B)}" for p in('R','N trigger')]]+[[f'&nbsp;&nbsp;&nbsp;{g}']+[pc(p,B,g) for p in('R','N trigger')] for g in G]+[['Z muons found']+[pc(p,Z) for p in('R','N trigger')],['Fakes per MinBias event',fe('R'),fe('N trigger')]]),'Where a slide says L1 fixed, the release chain was rerun with only the L1 barrel bug fixed. Nothing was retuned.','l1bug')
slide('timing',BK+'Where the time goes.','TIMING_BODY','CPU ms per event, 300 events each, mean of two runs, AMD EPYC 7763, one thread. L1 as released. Rows are rounded.','')
slide('satime',BK+'The segment time separates the standalone candidates by bunch crossing.','<img src="assets/segment_time.png" style="width:1680px">','Candidates above 5 GeV. Time is the median of the segments. The grey band is the cut, ±7 ns. Muon means a true muon above 2 GeV within ΔR 0.2. The simulated times are ideal, in data they will be wider.','')
slide('definitions',BK+'What we count.','<ul class="small">'+''.join(f'<li>{x}</li>' for x in ('True muon. From the signal collision, made within 1 cm of the beam line, above 3 GeV, |η| &lt; 2.4.','Found. An HLT muon above 3 GeV within ΔR 0.05 of the true muon. For the standalone muon ΔR 0.2.','Fake. An HLT muon above 3 GeV in MinBias with no true muon above 2 GeV within ΔR 0.05, from any collision of the same crossing. Muons from decays in flight count as true. For the standalone muon ΔR 0.2.','MinBias. One PU200 crossing with no signal collision added.','Release HLT. The L3 muons of the HLT_75e33 menu, as stored in the samples. With the fixed L1, the same chain rerun.','New, trigger. Our muon within ΔR 0.025 of an L1 tracker muon above 2 GeV.','Samples. RelVal, PU200, geometry D128, CMSSW_20_1_0_pre5. BsToMuMu 45 files, MinBias 55 files, ZMM 10 files. Only odd events are counted.','Barrel |η| below 0.83. Overlap 0.83 to 1.24. Endcap 1.24 to 2.4.'))+'</ul>','','')
# ---- parts that wait for running jobs
X=json.load(open(H+'/late.json')) if os.path.exists(H+'/late.json') else {}
TP=dict(summary='Main results',design='Design',eff='Muons for everybody, found',fakes='Muons for everybody, fakes',trigger='Muons for the trigger decision',time='Time',standalone='Standalone muon',open='Open')
order=['cover']+[s[0] for s in SL]; pg={s:i+1 for i,s in enumerate(order)}
os.makedirs(P+'slides',exist_ok=True)
open(P+'slides/cover.html','w').write('<section id="cover" class="cover"><h1>Muons at the Phase-2 HLT</h1><p>Results of the redesign, next to the release.</p><p>Draft v1, 15 December 2026.</p></section>')
for i,ti,b,src,refs in SL:
    h=b
    for k in re.findall(r'[A-Z]+_(?:TITLE|BODY|LINE)',ti+b):
        v=X.get(k,'Running.'); ti=ti.replace(k,v); h=h.replace(k,v)
    if refs: src+=' Details on backup '+('slide ' if ',' not in refs else 'slides ')+' and '.join(', '.join(str(pg[r]) for r in refs.split(',')).rsplit(', ',1))+'.'
    nc=X.get('CHECK',{}).get(i,'Not checked.') if i not in('open','definitions','design') else ''
    open(f'{P}slides/{i}.html','w').write(f'<section id="{i}">\n<p class="topic">{TP.get(i,"Backup")}</p>\n<h2>{ti}</h2>\n{h}\n<p class="source">{src} {nc}</p>\n<p class="pg">{pg[i]}</p>\n</section>')
json.dump({'title':'muhlt results 2026-12-15-v1-draft','order':order},open(P+'deck.json','w'),indent=1); print(pg)
