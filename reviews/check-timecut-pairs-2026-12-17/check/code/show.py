import csv,sys
def T(f,flt,row,col,val):
    R=[r for r in csv.DictReader(open('../out/'+f)) if all(r[k]==v for k,v in flt.items())]
    cs=list(dict.fromkeys(tuple(r[c] for c in col) for r in R)); print('\n',f,flt); print('%-14s'%'',*['%-18s'%'/'.join(c) for c in cs])
    for x in dict.fromkeys(r[row] for r in R):
        print('%-14s'%x,*['%-18s'%next((' '.join(r[v] for v in val) for r in R if r[row]==x and tuple(r[c] for c in col)==c),'-') for c in cs])
for s in('BsToMuMu','ZMM'):
    for h in('odd','even'): T('found.csv',dict(sample=s,half=h),'method',['region','true'],['found','eff','eff_err'])
    for h in('odd',): T('found_differences.csv',dict(sample=s,half=h,region='all'),'option',['minus'],['gained','lost','eff_diff','paired_err'])
for h in('odd','even'):
    T('fakes_minbias.csv',dict(half=h),'method',['region'],['real','fakes','fakes_err'])
    T('fakes_minbias_differences.csv',dict(half=h,region='all'),'option',['minus'],['fakes_diff','fakes_paired_err','real_diff'])
for s in('BsToMuMu','ZMM','MinBias'):
    for h in('odd','even'): T('pairs.csv',dict(sample=s,half=h),'option',['cut','events'],['passed','fraction','err'])
    T('pairs_differences.csv',dict(sample=s,half='odd',minus='PA'),'option',['cut'],['gained','lost','diff','diff_err'])
    for o in ('P1','P2','P3'): T('pairs_differences.csv',dict(sample=s,half='odd',minus=o),'option',['cut'],['gained','lost','diff','diff_err'])
for s in('BsToMuMu','ZMM','both'): 
  for h in ('odd','even'):
    R=[r for r in csv.DictReader(open('../out/found_differences.csv')) if r['sample']==s and r['half']==h and r['option']==r['minus']+'W']
    print(s,h,'W lost/gained by region',[(r['option'],r['region'],r['gained'],r['lost']) for r in R])
