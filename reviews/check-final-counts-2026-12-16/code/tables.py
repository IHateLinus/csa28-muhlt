import pickle,glob,csv,numpy as np,collections,itertools
B='/ceph/users/yagil/muhlt/blind-2026-12-16-final/check/out/'
RG=['barrel','overlap','endcap'];PAR=['even','odd'];SM=['BsToMuMu','ZMM','MinBias']
P=[pickle.load(open(f,'rb')) for f in sorted(glob.glob(B+'parts/*.pkl'))]
MUC=['file','entry','odd','tp','pt','eta','phi','q','region','dR_nearest_true']+['U_L1','U','V_L1','V','W2']+[f'SA_{f}_pt{x}'+('_L1' if l else '') for f in('All','Rest') for x in(3,5,10) for l in(0,1)]
EVC=['file','entry','run','lumi','evt','odd','n_true','n_trk3','n_seg','n_tp2','n_pumu2']
TKC=['file','entry','odd','pt','eta','phi','region','nst','U','V','L1','real','trk_tp']
SAC=['file','entry','odd','form','pt','q','eta','phi','nst','nseg','region','L1','real']
D={}
for s in SM:
    D[s]={}
    for k,c in(('ev',EVC),('mu',MUC),('tk',TKC),('sa',SAC)):
        a=np.array([r for p in P if p['sample']==s for r in p[k]],float).reshape(-1,len(c));D[s][k]={n:a[:,i] for i,n in enumerate(c)}
        with open(B+f'list_{k}_{s}.csv','w') as f:
            w=csv.writer(f);w.writerow(c)
            for r in a: w.writerow([('%.8g'%x if n in('pt','eta','phi','dR_nearest_true') else int(x)) for n,x in zip(c,r)])
def save(n,h,R):
    with open(B+n+'.csv','w') as f: w=csv.writer(f);w.writerow(h);w.writerows(R)
    print('\n### '+n);print('| '+' | '.join(h)+' |');print('|'+'---|'*len(h))
    for r in R: print('| '+' | '.join(map(str,r))+' |')
regs=[(i,r) for i,r in enumerate(RG)]+[(None,'all')]
def rs(x,i): return np.ones(len(x['region']),bool) if i is None else x['region']==i
def pc(k,n): return '%d / %d = %.2f +- %.2f%%'%(k,n,100*k/n,100*np.sqrt(k/n*(1-k/n)/n)) if n else '0 / 0'
def everr(x,m):
    """count and sqrt(sum over events of n^2)"""
    if not m.any(): return 0,0.
    _,c=np.unique(x['file'][m]*1e6+x['entry'][m],return_counts=True);return int(m.sum()),round(float(np.sqrt((c**2).sum())),2)
# 1
R=[]
for s in SM:
    for o in(0,1):
        e=D[s]['ev'];m=D[s]['mu'];q=m['odd']==o
        R.append([s,PAR[o],int((e['odd']==o).sum())]+[int((q&rs(m,i)).sum()) for i,_ in regs]+[int((e['n_tp2']+e['n_pumu2'])[e['odd']==o].sum())])
save('t1_events_true',['sample','half','events','true barrel','true overlap','true endcap','true all','true list pt>2 (tp+pumu)'],R)
key=collections.Counter((s,)+tuple(x) for s in SM for x in zip(*[D[s]['ev'][k] for k in('run','lumi','evt')]))
print('duplicate events',sum(v>1 for v in key.values()),'files',collections.Counter(p['sample'] for p in P))
tot=collections.Counter()
for p in P:
    for k,v in p['bad'].items(): tot[k]+=v
print('segment id checks',dict(tot))
# 2
R=[]
for s in SM[:2]:
    m=D[s]['mu']
    for o in(1,0):
        for i,r in regs:
            q=(m['odd']==o)&rs(m,i);R.append([s,PAR[o],r]+[pc(int(m[k][q].sum()),int(q.sum())) for k in('U_L1','U','V_L1','V','W2')])
save('t2_tracks_found',['sample','half','region','U+L1','U no L1','V+L1','V no L1','W2'],R)
t=D['MinBias']['tk'];NE=[int((D['MinBias']['ev']['odd']==o).sum()) for o in(0,1)]
def opts(t):
    U,V,L=[t[k]>0 for k in('U','V','L1')];return dict(U_L1=U&L,U=U,V_L1=V&L,V=V,W2=(U&L)|V)
R=[]
for o in(1,0):
    for i,r in regs:
        for n,mm in opts(t).items():
            q=(t['odd']==o)&rs(t,i)&mm;re=t['real']>0;a,ae=everr(t,q&re);f,fe=everr(t,q&~re)
            f2,_=everr(t,q&~re&(abs(t['eta'])>2.4));_,c=np.unique((t['file']*1e6+t['entry'])[q&~re],return_counts=True)
            R.append([PAR[o],r,n,a,ae,f,fe,len(c),int((c>1).sum()),f2,'%.2f +- %.2f'%(1e3*f/NE[o],1e3*fe/NE[o])])
save('t2_tracks_minbias',['half','region','option','real','err','fake','err','events with a fake','events with >1','fakes |eta|>2.4','fakes per 1000 events'],R)
# 3
R=[]
for s in SM[:2]:
    m=D[s]['mu']
    for o in(1,0):
        for i,r in regs: q=(m['odd']==o)&rs(m,i);R.append([s,PAR[o],r,pc(int(m['SA_All_pt3'][q].sum()),int(q.sum()))])
save('t3_standalone_found',['sample','half','region','found'],R)
x=D['MinBias']['sa'];R=[]
for o in(1,0):
    for i,r in regs:
        q=(x['odd']==o)&(x['form']==0)&rs(x,i);a=everr(x,q&(x['real']>0));f=everr(x,q&(x['real']==0));R.append([PAR[o],r,*a,*f,'%.1f +- %.1f'%(1e3*f[0]/NE[o],1e3*f[1]/NE[o])])
save('t3_standalone_minbias',['half','region','real','err','fake','err','fakes per 1000 events'],R)
# 4
R=[];F=[]
for base,l in(('U_L1','_L1'),('U','')):
    for s in SM[:2]:
        m=D[s]['mu']
        for o in(1,0):
            for i,r in regs:
                q=(m['odd']==o)&rs(m,i);n=int(q.sum());b=m[base]>0;row=[base,'L1' if l else 'none',s,PAR[o],r,n,int((q&b).sum())]
                for c in(3,5,10): k=int((q&~b&(m[f'SA_Rest_pt{c}{l}']>0)).sum());row+=[k,'%.2f'%(100*k/n)]
                R.append(row)
    for o in(1,0):
        for i,r in regs:
            for c in(3,5,10):
                q=(x['odd']==o)&(x['form']==1)&rs(x,i)&(x['pt']>c)&((x['L1']>0)|(l==''));re=x['real']>0
                tb=(t['odd']==o)&rs(t,i)&opts(t)[base]&(t['real']==0);f0=int(tb.sum())
                # total error with both kinds of fakes in the same event
                ks=np.r_[(t['file']*1e6+t['entry'])[tb],(x['file']*1e6+x['entry'])[q&~re]];_,cc=np.unique(ks,return_counts=True)
                a=everr(x,q&re);f=everr(x,q&~re);F.append([base,'L1' if l else 'none',PAR[o],r,'>%d'%c,*a,f0,*f,f0+f[0],round(float(np.sqrt((cc**2).sum())),2)])
save('t4_added_muons',['tracks','standalone L1','sample','half','region','true','found by tracks','added pT>3','%','added pT>5','%','added pT>10','%'],R)
save('t4_added_fakes',['tracks','standalone L1','half','region','pT','standalone real','err','track fakes','added fakes','err','total fakes','err'],F)
# 5
m=D['BsToMuMu']['mu'];ek=m['file']*1e6+m['entry'];R=[];O=[];close=0
cat=[f'{RG[a]}-{RG[b]}' for a in range(3) for b in range(a,3)]+['all']
pr=collections.defaultdict(list)
for j,k in enumerate(ek): pr[k].append(j)
cnt={(o,c):[0]*6 for o in(0,1) for c in cat}
for k,j in pr.items():
    if len(j)!=2: continue
    a,b=sorted(j,key=lambda z:m['region'][z]);o=int(m['odd'][a]);UL,V2,U=m['U_L1'],m['W2'],m['U'];close+=m['dR_nearest_true'][a]<0.05
    w=[(UL[a]and UL[b]),(UL[a]and V2[b])or(UL[b]and V2[a]),(UL[a]and U[b])or(UL[b]and U[a])]
    O.append([int(m['file'][a]),int(m['entry'][a]),o]+[('%.5g'%m['pt'][z]) for z in(a,b)]+[('%.5g'%m['eta'][z]) for z in(a,b)]+[int(bool(z)) for z in w])
    for c in(f"{RG[int(m['region'][a])]}-{RG[int(m['region'][b])]}",'all'):
        z=cnt[o,c];z[0]+=1
        for q in range(3): z[q+1]+=bool(w[q])
        z[4]+=bool(w[1])-bool(w[0]);z[5]+=bool(w[2])-bool(w[1])
for o in(1,0):
    for c in cat: z=cnt[o,c];R.append([PAR[o],c,z[0]]+[pc(z[q],z[0]) for q in(1,2,3)]+z[4:])
save('t5_pairs_bsmumu',['half','regions of the two muons','events','W1','W2','W3','W2-W1','W3-W2'],R)
with open(B+'list_pairs_BsToMuMu.csv','w') as f: w=csv.writer(f);w.writerow(['file','entry','odd','pt1','pt2','eta1','eta2','W1','W2','W3']);w.writerows(O)
print('Bs pairs with dR<0.05 (one track could find both):',close)
tk=t['file']*1e6+t['entry'];ot=opts(t);cn={(o,c,w):[0,0,0,0] for o in(0,1) for c in cat for w in(1,2,3)};O=[]
for k in np.unique(tk):
    j=np.flatnonzero(tk==k)
    if len(j)<2 or not ot['U_L1'][j].any(): continue
    o=int(t['odd'][j[0]]);fl=[]
    for w,n in((1,'U_L1'),(2,'W2'),(3,'U')):
        a=[z for z in j if ot[n][z]];ok=len(a)>=2;fl.append(int(ok))
        if not ok: continue
        l1=max([z for z in a if ot['U_L1'][z]],key=lambda z:t['pt'][z]);l2=max([z for z in a if z!=l1],key=lambda z:t['pt'][z])
        nr=int(t['real'][l1]+t['real'][l2]);r=sorted((int(t['region'][l1]),int(t['region'][l2])))
        for c in(f'{RG[r[0]]}-{RG[r[1]]}','all'): z=cn[o,c,w];z[0]+=1;z[1+(2-nr)]+=1
        if w==3: O.append([int(t['file'][l1]),int(t['entry'][l1]),o,len(a),'%.5g'%t['pt'][l1],'%.5g'%t['pt'][l2],'%.5g'%t['eta'][l1],'%.5g'%t['eta'][l2],int(t['real'][l1]),int(t['real'][l2]),'%.3g'%np.hypot(t['eta'][l1]-t['eta'][l2],(t['phi'][l1]-t['phi'][l2]+np.pi)%(2*np.pi)-np.pi)]+fl)
R=[[PAR[o],c,NE[o],f'W{w}']+cn[o,c,w]+['%.2f +- %.2f'%(1e3*cn[o,c,w][0]/NE[o],1e3*np.sqrt(cn[o,c,w][0])/NE[o])] for o in(1,0) for c in cat for w in(1,2,3) if c=='all' or any(cn[o,c,y][0] for y in(1,2,3))]
save('t5_pairs_minbias',['half','regions of the two tracks','all events','option','events with a pair','both real','one fake','two fake','per 1000 events'],R)
save('list_pairs_MinBias',['file','entry','odd','n tracks W3','pt1','pt2','eta1','eta2','real1','real2','dR','W1','W2','W3'],O)
print('MinBias events with a U+L1 track',[len(np.unique(tk[ot['U_L1']&(t['odd']==o)])) for o in(0,1)],'even, odd')
# 6
pb=[3,4,5,10,20,1e9];pn=['3-4','4-5','5-10','10-20','>20'];sn=['DT1','DT2','DT3','DT4','CSC1','CSC2','CSC3','CSC4','CSC1 ring 1,4','CSC1 other rings']
R=[]
for s in SM[:2]+['both']:
    a=np.concatenate([q for p in P if p['sample'] in((s,) if s!='both' else SM[:2]) for q in p['pos']])
    for o in(1,0):
        for st in range(10):
            z=a[:,1]==st if st<8 else a[:,2]==8 if st==8 else a[:,2]==4
            for b in range(5):
                q=(a[:,0]==o)&z&(a[:,3]>pb[b])&(a[:,3]<=pb[b+1])&(a[:,5]>0);row=[s,PAR[o],sn[st],pn[b]]
                for qq in(q,q&(a[:,6]>0)):
                    row.append(int(qq.sum()))
                    for c in(8,7):
                        if qq.sum()<5: row+=['','',''];continue
                        v=np.percentile(a[qq,c],[16,50,84]);w=(v[2]-v[0])/2;row+=['%.3f'%v[1],'%.3f'%w,'%.3f'%(1.2533*w/np.sqrt(qq.sum()))]
                R.append(row)
    print(s,'crossings',len(a),'not ok or behind',int((a[:,5]==0).sum()),'outside margin',int(((a[:,6]==0)&(a[:,5]>0)).sum()),'non finite',int((~np.isfinite(a)).sum()))
H=[p+h for p in('','in: ') for h in('n','dy median','dy half width','dy err of median','dx median','dx half width','dx err of median')]
with open(B+'t6_position.csv','w') as f: w=csv.writer(f);w.writerow(['sample','half','station','pT bin']+H);w.writerows(R)
print('\n### t6_position, both samples together, all crossings with ok table. Full table with samples apart in csv')
print('| half | station | pT bin | n | dy median | dy half width | err | dx median | dx half width | err |\n|'+'---|'*10)
for r in R:
    if r[0]=='both': print('| '+' | '.join(map(str,r[1:11]))+' |')
