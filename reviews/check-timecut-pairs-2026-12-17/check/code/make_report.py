"""REPORT.md from the csv files plus fixed text"""
import csv,time
O='../out/'; R=lambda f:list(csv.DictReader(open(O+f)))
F,FD,K,KD,P,PD=map(R,('found.csv','found_differences.csv','fakes_minbias.csv','fakes_minbias_differences.csv','pairs.csv','pairs_differences.csv'))
def g(T,**k): return next(r for r in T if all(r[a]==b for a,b in k.items()))
REG=['barrel','overlap','endcap','all']; ME=['A','M1','M1W','M2','M2W','M3','M3W','M4','M4W']; OP=['PA','P1','P1W','P2','P2W','P3','P3W']
def tab(h,rows): return '|'+'|'.join(h)+'|\n|'+'---|'*len(h)+'\n'+''.join('|'+'|'.join(map(str,r))+'|\n' for r in rows)
def found(s,h):
    ms=[m for m in ME if h=='odd' or m!='A']
    return f'{s}, {h} events, found (efficiency % +- error)\n\n'+tab(['method']+[f"{r}, of {g(F,sample=s,half=h,region=r,method='M1')['true']}" for r in REG],
     [[m]+[(lambda r:f"{r['found']} ({100*float(r['eff']):.1f} +- {100*float(r['eff_err']):.1f})")(g(F,sample=s,half=h,region=q,method=m)) for q in REG] for m in ms])
def fakes(h):
    ms=[m for m in ME if h=='odd' or m!='A']
    return f'MinBias, {h}, 2750 events, fakes +- error (real)\n\n'+tab(['method']+REG,[[m]+[(lambda r:f"{r['fakes']} +- {float(r['fakes_err']):.0f} ({r['real']})")(g(K,half=h,region=q,method=m)) for q in REG] for m in ms])
def wl():
    rows=[]
    for m in('M1','M2','M3','M4'):
        for h in('odd','even'):
            f=[g(FD,sample=s,half=h,region='all',option=m+'W',minus=m) for s in('BsToMuMu','ZMM')]; k=g(KD,half=h,region='all',option=m+'W',minus=m)
            rows.append([m,h]+[f"{x['gained']} / {x['lost']} of {x['true']} ({100*float(x['eff_diff']):.2f} +- {100*float(x['paired_err']):.2f} %)" for x in f]+[f"{k['fakes_diff']} +- {float(k['fakes_paired_err']):.0f}",k['real_diff']])
    return tab(['method','half','Bs true muons gained / lost','ZMM gained / lost','MinBias fakes change','MinBias real change'],rows)
def va():
    return tab(['option minus A, odd','Bs gained / lost (%)','ZMM gained / lost (%)','MinBias fakes','MinBias real'],[[m]+[(lambda x:f"{x['gained']} / {x['lost']} ({100*float(x['eff_diff']):+.1f} +- {100*float(x['paired_err']):.1f})")(g(FD,sample=s,half='odd',region='all',option=m,minus='A')) for s in('BsToMuMu','ZMM')]+[(lambda k:f"{int(k['fakes_diff']):+d} +- {float(k['fakes_paired_err']):.0f}")(g(KD,half='odd',region='all',option=m,minus='A')),g(KD,half='odd',region='all',option=m,minus='A')['real_diff']] for m in ME[1:]])
C=['pair','charge_dz','mass_4.5_6.5','mass_gt12']
def pairs(h):
    t=''
    for s in('BsToMuMu','ZMM','MinBias'):
        n=g(P,sample=s,half=h,option='P1',cut='pair')['events']
        t+=f'{s}, {h}, {n} events\n\n'+tab(['option']+['allowed pair','+ charge, dz','+ mass 4.5-6.5','+ mass > 12'],[[o]+[(lambda r:r['passed']+(f" ({100*float(r['fraction']):.1f} +- {100*float(r['err']):.1f} %)" if s!='MinBias' else ''))(g(P,sample=s,half=h,option=o,cut=c)) for c in C] for o in OP if h=='odd' or o!='PA'])+'\n'
    return t
def pd():
    rows=[]
    for a,b in [('P1','PA'),('P1W','PA'),('P2','PA'),('P2W','PA'),('P3','PA'),('P3W','PA'),('P1W','P1'),('P2W','P2'),('P3W','P3')]:
        rows.append([a+' - '+b]+[(lambda x:f"{int(x['diff']):+d} +- {float(x['diff_err']):.1f} ({x['gained']} / {x['lost']})")(g(PD,sample=s,half='odd',option=a,minus=b,cut=c)) for s,c in(('BsToMuMu','mass_4.5_6.5'),('ZMM','mass_gt12'),('MinBias','pair'),('MinBias','charge_dz'))])
    return tab(['odd events, difference (gained / lost)','Bs, mass 4.5-6.5','ZMM, mass > 12','MinBias allowed pair','MinBias charge, dz'],rows)
def gt():
    X=R('same_event_gate_odd.csv'); Q=[('true muons found','BsToMuMu','M'),('true muons found','ZMM','M'),('fakes','MinBias','M'),('pairs mass_4.5_6.5','BsToMuMu','P'),('pairs mass_gt12','ZMM','P'),('events pair','MinBias','P'),('events charge_dz','MinBias','P')]; t=[]
    for q,s,k in Q:
        for a in ((k+'1',k+'1W',k+'2',k+'2W',k+'3',k+'3W')+(('M4','M4W') if k=='M' else ())):
            r=g(X,quantity=q,sample=s,option=a); t.append([q,s,a,r['total'],r['A'],r['option_count'],f"{int(r['diff']):+d} +- {float(r['err']):.1f}"])
    return tab(['odd events with leading L1 >= 3.5 GeV','sample','option','total (events for MinBias)','A or PA','option count','difference'],t)
txt=open('report_text.md').read()
for k,v in dict(FB=found('BsToMuMu','odd'),FBE=found('BsToMuMu','even'),FZ=found('ZMM','odd'),FZE=found('ZMM','even'),KO=fakes('odd'),KE=fakes('even'),WL=wl(),VA=va(),PO=pairs('odd'),PE=pairs('even'),PD=pd(),GT=gt()).items(): txt=txt.replace('@@'+k+'@@',v)
assert '@@' not in txt
open('../REPORT.md','w').write(time.strftime('%a %d %b %Y %H:%M PT')+'\n'+txt)
