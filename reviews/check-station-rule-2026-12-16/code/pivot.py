import csv
O='/ceph/users/yagil/muhlt/blind-2026-12-16-stations/check/out/'
rd=lambda n:list(csv.DictReader(open(O+n+'.csv'))); M=['M1','P','Q','R','S','T']
def tab(rows,keys,fmt,head):
    print('| '+' | '.join(head+M)+' |'); print('|'+'---|'*(len(head)+6)); g={}
    for r in rows: g.setdefault(tuple(r[k] for k in keys),{})[r['method']]=fmt(r)
    for k,v in g.items(): print('| '+' | '.join(list(k)+[v.get(m,'none') for m in M])+' |')
f=lambda r:f"{r['found']} ({r['percent']} ± {r['binomial error']})"
print('### Found, count (percent ± binomial error)\n'); tab(rd('2a_found'),['sample','half','region','true'],f,['sample','half','region','true'])
print('\n### BsToMuMu in true pT bins\n'); tab(rd('2b_found_ptbins_BsToMuMu'),['half','true pT','region','true'],f,['half','true pT','region','true'])
h=open(O+'3_minbias.csv'); R=list(csv.reader(h))[1:]
for nm,a in(('real',3),('fake',5)):
    print(f'\n### MinBias {nm}, count ± error\n'); tab([dict(half=r[0],region=r[1],method=r[2],v=f'{r[a]} ± {r[a+1]}') for r in R],['half','region'],lambda r:r['v'],['half','region'])
