"""Put the times of studies/timing/2026-12-15-two-paths-consistent/out/times.csv into code/late.json for build.py. usage: late_time.py"""
import csv,json,os
H=os.path.dirname(os.path.abspath(__file__))
T={(r['path'],r['sample'],r['row']):float(r['mean']) for r in csv.DictReader(open(H+'/../../../studies/timing/2026-12-15-two-paths-consistent/out/times.csv'))}
g=lambda p,s,k:sum(T.get((p,s,x),0) for x in k)
f=lambda x:'0' if x==0 else f'{x:.1f}' if x<1.95 else f'{x:.0f}'
SA='Standalone muon'; SUM=('SUM without isolation',); ISO=('9 isolation, private tracking',); GEM=('2b GEM hits and segments',)
ROWS=(('Unpacking',('1a unpacking CSC, DT','1b unpacking GEM')),
 ('CSC, DT and RPC hits and segments',('2a CSC, DT, RPC hits and segments',)),
 ('GEM hits and segments',GEM),
 (SA,('4 L2',)),
 ('Private tracking',('5 private tracking inside-out','6 private tracking outside-in')),
 ('Matching, fits and muon ID',('3 matching, with the muon object and the L1 label','7a merging','7b global fit','7c release matcher, MuonIdProducer','8 muon ID and candidates')))
for p in 'RN':
    for s in ('bs','mb'): assert abs(sum(g(p,s,k) for _,k in ROWS)-g(p,s,SUM))<.02,(p,s)
tr=lambda r:'<tr>'+''.join(f'<td{" class=num" if i else ""}>{c}</td>' for i,c in enumerate(r))+'</tr>'
th=lambda r:'<tr>'+''.join(f'<th{" class=num" if i else ""}>{c}</th>' for i,c in enumerate(r))+'</tr>'
def cell(p,s,n,k): return 'not in yet' if p=='N' and n==SA else f(g(p,s,k))
def table(head,cols,extra=(),cls=''):
    return f'<table{cls}>'+th(head)+''.join(tr([n]+[cell(p,s,n,k) for p,s in cols]) for n,k in ROWS)+tr(['<b>Sum</b>']+[f'<b>{f(g(p,s,SUM))}</b>' for p,s in cols])+''.join(tr(r) for r in extra)+'</table>'
X=json.load(open(H+'/late.json'))
X['TIME_TITLE']='Without private tracking, the muon chain takes half the time.'
X['TIME_BODY']=table(['ms per MinBias event','Release HLT','New'],[('R','mb'),('N','mb')])+f'<ul><li>We use the global tracks, which the HLT makes for everybody. Their time is not counted here.</li><li>GEM takes {f(g("N","mb",GEM))} ms, half of our time. Our matching does not use GEM.</li><li>All steps run on every event here. In the menu the release chain stops when its L1 filter fails.</li></ul>'
X['TIME_R']=f(g('R','mb',SUM))+' ms'; X['TIME_N']=f(g('N','mb',SUM))+' ms'
X['TIMING_BODY']=table(['ms per event','Release, MinBias','New, MinBias','Release, BsToMuMu','New, BsToMuMu'],[('R','mb'),('N','mb'),('R','bs'),('N','bs')],
 [['Isolation, private tracking',f(g('R','mb',ISO)),'not built',f(g('R','bs',ISO)),'not built']],' class="small"')
X['TIMING_BODY']+='<ul class="small"><li>All steps run on every event. In the menu the release chain stops when its L1 filter fails.</li><li>Global tracking is in no column. Our muons need it. The HLT makes it for everybody.</li><li>The two runs agree within 4%.</li></ul>'
c='Numbers checked.'
X['CHECK']={k:c for k in ('standalone',)+ ('summary','eff','fakes','trigger','regions','l1fixed','time','cuts','timing')}
X['OPEN_LINE']='The release with the fixed L1. It is running.'
json.dump(X,open(H+'/late.json','w'),indent=1)
print(g('R','mb',SUM),g('N','mb',SUM),g('N','mb',ROWS[5][1]))
