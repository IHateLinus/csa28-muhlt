"""Independent timing table, 15 Dec 2026. CPU ms per event per module from the job JSON (sum over 300 events) minus the first event read from the log
(per-event FastReport, 0.1 ms steps), divided by 299. Mean of the two repeats. Also the event lists of both paths."""
import json,re,csv,sys
J='/ceph/users/yagil/muhlt/two-paths-consistent/jobs/'; T='/home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-15-two-paths-consistent/out/timing/'
O='/home/users/yagil/csa28/exchange/muhlt/reviews/check-two-paths-2026-12-15/out/'
def log(tag):
    ev=[]; per=[]; cur=None; mode=0
    for l in open(J+tag+'.log',errors='replace'):
        m=re.match(r'Begin processing the (\d+)\S+ record. Run (\d+), Event (\d+), LumiSection (\d+)',l)
        if m: ev.append((int(m.group(2)),int(m.group(4)),int(m.group(3)))); continue
        if not l.startswith('FastReport'): continue
        if 'Event Summary' in l: cur={}; per.append(cur); mode=0; continue
        if 'Job Summary' in l or 'Run Summary' in l: cur=None; continue
        if cur is None: continue
        if l.rstrip().endswith('Modules'): mode=1; continue
        if 'Processes and Paths' in l: mode=2; continue
        m=re.match(r'FastReport\s+([\d.]+) ms\s+([\d.]+) ms\s+\S+ kB\s+\S+ kB(\s+)(.+)$',l.rstrip('\n'))
        if m and mode==1 and len(m.group(3))>=4: cur[m.group(4).strip()]=float(m.group(1))
        elif m and mode==1: cur['_'+m.group(4).strip()]=float(m.group(1))
    return ev,per
res={}; types={}; nevm={}
for s in('bs','mb'):
    for p in('R','N'):
        reps=[]
        for r in('r1','r2'):
            tag=f'{p}-{s}-{r}'; ev,per=log(tag); j=json.load(open(T+tag+'/timing.json'))
            assert len(ev)==300 and len(per)==300,(tag,len(ev),len(per))
            d={}
            for m in j['modules']:
                types[m['label']]=m['type']; nevm[(p,s,m['label'])]=m['events']
                first=per[0].get(m['label'],per[0].get('_'+m['label'],0.))
                d[m['label']]=((m['time_thread']-first)/299, sum(e.get(m['label'],0.) for e in per[1:])/299, m['time_thread']/300)
            reps.append(d); res[(p,s,r)]=(ev,d,j['total']['time_thread'])
        print(p,s,'events same in both repeats',res[(p,s,'r1')][0]==res[(p,s,'r2')][0])
    print(s,'R and N same events, same order:',res[('R',s,'r1')][0]==res[('N',s,'r1')][0],'n distinct',len(set(res[('R',s,'r1')][0])))
w=csv.writer(open(O+'my_modules.csv','w')); w.writerow('path sample module type r1_ms r2_ms mean_ms mean_from_log_ms mean_all300_ms'.split())
for s in('bs','mb'):
    for p in('R','N'):
        a,b=res[(p,s,'r1')][1],res[(p,s,'r2')][1]; assert set(a)==set(b)
        for m in sorted(a,key=lambda m:-(a[m][0]+b[m][0])):
            w.writerow([p,s,m,types[m]+':'+str(nevm[(p,s,m)])]+['%.4f'%x for x in(a[m][0],b[m][0],(a[m][0]+b[m][0])/2,(a[m][1]+b[m][1])/2,(a[m][2]+b[m][2])/2)])
