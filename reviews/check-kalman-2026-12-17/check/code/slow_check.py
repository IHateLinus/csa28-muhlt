"""Second version, one muon / one candidate at a time, plain python, own file reading and own angle code. Compares with the csv and the saved per-muon table."""
import csv, math, uproot, numpy as np
B='/ceph/users/yagil/muhlt/blind-2026-12-17-kalman/'; IN=B+'inputs/'; OUT=B+'check/out/'
files=[l.split() for l in open(IN+'files.txt')]
def dr(a,b,c,d):
    x=abs(b-d)
    while x>math.pi: x=abs(x-2*math.pi)
    return math.sqrt((a-c)**2+x*x)
def region(e): return 'barrel' if abs(e)<.83 else('overlap' if abs(e)<=1.24 else 'endcap')
def rows(f,br):
    t=uproot.open(f)['probe/t']; a={b:t[b].array(library='np') for b in ['lumi','evt']+br}
    for i in range(t.num_entries): yield {b:a[b][i] for b in a}
nc=nd=0
def cmp(name,x,y):
    global nc,nd
    nc+=1
    if not(x==y or abs(x-y)<1e-4*(1+abs(y)) or (x!=x and y!=y)): nd+=1; print('DISAGREE',name,x,y)
for s in('GUN1','GUN2'):
    C=np.load(IN+'candidates_%s.npz'%s.lower())['C'].tolist(); T=np.load(IN+'stored_tracks_%s.npz'%s.lower())['T'].tolist()
    ob={}
    for c in C:
        for m,k in(('A',c[5]),('B',c[6])):
            if k==k: ob.setdefault((m,int(c[0]),int(c[1])),[]).append((c[3],c[4],k,1/abs(k)))
    for t in T:
        if t[2]==2: ob.setdefault(('D',int(t[0]),int(t[1])),[]).append((t[4],t[5],t[6]/t[3],t[3]))
    G={};V={};mu=[]
    for ss,f in files:
        if ss!=s: continue
        for e in rows(f,['tp_pt','tp_eta','tp_phi','tp_q','tp_vx','tp_vy']):
            for p,et,ph,q,vx,vy in zip(*[map(float,e['tp_'+x]) for x in('pt','eta','phi','q','vx','vy')]):
                if not(p>2 and abs(et)<2.4 and math.sqrt(vx*vx+vy*vy)<(50 if s=='GUN1' else 1)): continue
                d=abs(-vx*math.sin(ph)+vy*math.cos(ph)); half='odd' if int(e['evt'])%2 else 'even'
                res={}
                for m in 'ABD':
                    best=None;hi=-1
                    for o in ob.get((m,int(e['lumi']),int(e['evt'])),[]):
                        r=dr(et,ph,o[0],o[1])
                        if r<.5:
                            hi=max(hi,o[3])
                            if best is None or r<best[0]: best=(r,o[2])
                    res[m]=(hi,best[1]*q*p if best else None)
                for dn in ['all']+(['0-5' if d<5 else '5-20' if d<20 else '20-50'] if s=='GUN1' else []):
                  for pn in ['all>2']+[n for n,a,b in(('5-10',5,10),('10-20',10,20),('20-30',20,30),('30-100',30,100)) if a<=p<b]:
                    for rn in('all',region(et)):
                        k=(s,half,dn,pn,rn); g=G.setdefault(k,{}); g['n']=g.get('n',0)+1
                        for m in 'ABD':
                            hi,x=res[m]
                            if hi>0: g[m,'found']=g.get((m,'found'),0)+1; V.setdefault(k+(m,),[]).append(x)
                            for c in(10,20,30):
                                if hi>c: g[m,'gt%d'%c]=g.get((m,'gt%d'%c),0)+1
                        for a,b in('BA','DA','DB'):
                            u,v=res[a][0]>20,res[b][0]>20
                            if u and not v: g[a+'-'+b,'g']=g.get((a+'-'+b,'g'),0)+1
                            if v and not u: g[a+'-'+b,'l']=g.get((a+'-'+b,'l'),0)+1
    for r in csv.DictReader(open(OUT+'G1.csv')):
        if r['sample']==s:
            g=G.get((s,r['half'],r['dxy'],r['tp_pt'],r['region']),{}); cmp(('G1 n',r),g.get('n',0),int(r['muons']))
            for x in('found','gt10','gt20','gt30'): cmp(('G1',x,r),g.get((r['method'],x),0),int(r[x]))
    for r in csv.DictReader(open(OUT+'G2.csv')):
        if r['sample']==s and r['pass']=='>20':
            g=G.get((s,r['half'],r['dxy'],r['tp_pt'],r['region']),{})
            cmp(('G2',r),g.get((r['difference'],'g'),0),int(r['gained'])); cmp(('G2',r),g.get((r['difference'],'l'),0),int(r['lost']))
    for r in csv.DictReader(open(OUT+'G3.csv')):
        if r['sample']==s and int(r['found'])>0:
            v=sorted(V[(s,r['half'],r['dxy'],r['tp_pt'],r['region'],r['method'])]); n=len(v)
            def pc(q):
                h=(n-1)*q; i=int(h); return v[i]+(h-i)*(v[min(i+1,n-1)]-v[i])
            cmp(('G3med',r),round(pc(.5),4),float(r['median'])); cmp(('G3wid',r),round((pc(.84)-pc(.16))/2,4),float(r['halfwidth'])); cmp(('G3pos',r),sum(x>0 for x in v),int(r['n_above0']))
    print(s,'compared',nc,'disagree',nd)
# MinBias: the flags of every candidate, all files
Z=np.load(OUT+'minbias_flags.npz'); by={}
for j,c in enumerate(Z['C'].tolist()): by.setdefault((int(c[0]),int(c[1])),[]).append((j,c))
S={};nev=0
for ss,f in files:
    if ss!='MinBias': continue
    for e in rows(f,['tp_pt','tp_eta','tp_phi','l1sa_eta','l1sa_phi','pumu_pt','pumu_eta','pumu_phi','pumu_bx']):
        nev+=1; hit=set()
        for j,c in by.get((int(e['lumi']),int(e['evt'])),[]):
            l=any(dr(c[3],c[4],float(a),float(b))<.3 for a,b in zip(e['l1sa_eta'],e['l1sa_phi']))
            rl=any(p>2 and dr(c[3],c[4],float(a),float(b))<.5 for p,a,b in zip(e['tp_pt'],e['tp_eta'],e['tp_phi']))
            if not rl:
                for p,a,b,x in zip(e['pumu_pt'],e['pumu_eta'],e['pumu_phi'],e['pumu_bx']):
                    if p>2 and x==0 and dr(c[3],c[4],float(a),float(b))<.5: rl=True;break
            for m,k in(('A',c[5]),('B',c[6])):
                if k!=k: continue
                for x in(3,5,10,20,30):
                    if 1/abs(k)>x:
                        for sel,ok in(('any',True),('l1sa',l),('notreal',not rl),('real',rl),('l1sa_notreal',l and not rl)):
                            if ok:
                                for p in(str(int(c[8])),'either'): hit.add((str(int(c[7])),p,sel,str(x),m))
        for h in hit: S[h]=S.get(h,0)+1
        for h in {(h[:4]) for h in hit}:
            a,b=h+('A',) in hit,h+('B',) in hit
            if a!=b: S[h+('g' if b else 'l',)]=S.get(h+('g' if b else 'l',),0)+1
a0=nc
for r in csv.DictReader(open(OUT+'M2.csv')):
    k=(r['form'],r['pass'],r['selection'],r['pt_above'])
    for x,y in(('A','A'),('B','B'),('g','gained'),('l','lost')): cmp(('M2',r),S.get(k+(x,),0),int(r[y]))
print('MinBias events',nev,'compared',nc-a0); print('TOTAL compared',nc,'disagreements',nd)
