import sys,csv,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from load import *
from collections import Counter
OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'out')
def save(n,h,rows):
    with open(f'{OUT}/{n}.csv','w') as f: w=csv.writer(f); w.writerow(h); w.writerows(rows)
def show(h,rows):
    s=[[f'{x:.4g}' if isinstance(x,float) else str(x) for x in r] for r in [h]+rows]; wd=[max(len(r[i]) for r in s) for i in range(len(h))]
    for r in s: print('  '.join(x.rjust(w) for x,w in zip(r,wd)))
MS=['M1','M2','M3','M4']; PAIRS=[('M4','M3'),('M2','M1'),('M4','M1')]
c1=[];c3=[];c4=[];c5=[]; pool={}
for s in ['BsToMuMu','ZMM']:
    ev=read(s); log=Counter(); R=[]; new=[]
    for ie,(key,e) in enumerate(ev.items()):
        M,cd=build(e,log); tp=e['tp']; T=e['trk']
        t=np.where((tp['pt']>3)&(np.abs(tp['eta'])<2.4)&(np.hypot(tp['vx'],tp['vy'])<1))[0]
        if not len(t): continue
        te,tf,tpt=tp['eta'][t],tp['phi'][t],tp['pt'][t]
        f={m:(dr(te,tf,M[m]['eta'],M[m]['phi'])<M[m]['rad'][None,:]) for m in MS}
        nm=(f['M4']&(M['M4']['rad'][None,:]>.1)).any(1)
        for i in range(len(t)):
            R.append((ie,te[i],tpt[i])+tuple(f[m][i].any() for m in MS))
            if f['M4'][i].any() and not f['M3'][i].any():
                o=np.where(f['M4'][i])[0]; d=dr(te[i:i+1],tf[i:i+1],M['M4']['eta'][o],M['M4']['phi'][o])[0]; o=o[np.argmin(d)]
                c=cd[int(M['M4']['cand'][o])]
                near=lambda q,r:bool(((q['pt']>2)&(dr(te[i:i+1],tf[i:i+1],q['eta'],q['phi'])[0]<r)).any())
                def se(only):
                    js=[x['trk'] for x in cd if x['trk']>=0 and (x['use'] or not only)]
                    return bool(len(js) and (dr(te[i:i+1],tf[i:i+1],T['eta'][js],T['phi'][js])[0]<.05).any())
                new.append((region(te[i]).item(),tpt[i],near(T,.05),near(e['l1tkfix'],.025),se(True),se(False),c['pt'],T['pt'][c['trk']] if c['trk']>=0 else np.nan,f['M1'][i].any(),c['trk']>=0))
    print(dict(log)); R=np.array(R,dtype=float); new=np.array(new,dtype=float)
    reg=region(R[:,1])
    for rn in ['all']+REG:
        for bn,lo,hi in BINS:
            q=((rn=='all')|(reg==(REG.index(rn) if rn!='all' else -1)))&(R[:,2]>lo if lo==3 else R[:,2]>=lo)&(R[:,2]<hi); X=R[q]; n=len(X)
            F=dict(zip(MS,X[:,3:].T)); c1.append([s,rn,bn,n]+[int(F[m].sum()) for m in MS])
            for a,b in PAIRS:
                d=F[a]-F[b]; g,l=int((d>0).sum()),int((d<0).sum()); pe=np.bincount(X[:,0].astype(int),weights=d) if n else np.zeros(1)
                c3.append([s,'found true muons',rn,bn,f'{a}-{b}',n,g-l,float(np.sqrt(g+l)),float(np.sqrt((pe**2).sum())),g,l,100*(g-l)/n if n else 0.,100*np.sqrt(g+l)/n if n else 0.])
            if bn=='>3' or rn=='all':
                z=new[((rn=='all')|(new[:,0]==(REG.index(rn) if rn!='all' else -1)))&(new[:,1]>=lo)&(new[:,1]<hi)]
                c4.append([s,rn,bn,len(z)]+[int(z[:,k].sum()) for k in (2,3,4,5,8,9)])
                if len(z):
                    for nme,v in [('1/|k|, all new',z[:,6]/z[:,1]),('1/|k|, new with track',(z[:,6]/z[:,1])[z[:,9]>0]),('track pT',(z[:,7]/z[:,1])[z[:,9]>0])]:
                        if len(v):
                            p=np.percentile(v,[16,50,84]); bs=np.percentile(np.random.default_rng(1).choice(v,(2000,len(v))),[16,50,84],axis=1)
                            c5.append([s,rn,bn,nme,len(v),float(p[1]),float(bs[1].std()),float((p[2]-p[0])/2),float(((bs[2]-bs[0])/2).std())])
h1=['sample','region','tp_pt','true','M1','M2','M3','M4'];save('C1',h1,c1)
h4=['sample','region','tp_pt','new','trk_pt2_dR0.05','l1tkfix_pt2_dR0.025','search_track_dR0.05','same_without_L1_match','also_found_by_M1','finding_cand_has_track'];save('C4',h4,c4)
h5=['sample','region','tp_pt','pT used','n','median','err','half_width','err'];save('C5',h5,c5)
# MinBias
ev=read('MinBias'); log=Counter(); O=[]; dup=Counter()
for ie,(key,e) in enumerate(ev.items()):
    M,cd=build(e,log); tp,pu=e['tp'],e['pumu']; a=tp['pt']>2; b=(pu['pt']>2)&(pu['bx']==0)
    log['tp pt>2']+=a.sum(); log['pumu pt>2 bx0']+=b.sum(); log['pumu bx0 evt0']+=(b&(pu['evt']==0)).sum()
    a2=a&(np.abs(tp['eta'])<2.4)&(np.hypot(tp['vx'],tp['vy'])<1); b2=b&(np.abs(pu['eta'])<2.4)&(pu['r']<1)
    G=[(np.r_[tp['eta'][x],pu['eta'][y]],np.r_[tp['phi'][x],pu['phi'][y]]) for x,y in ((a,b),(a2,b2))]
    for im,m in enumerate(MS):
        o=M[m]
        if not len(o['pt']): continue
        real=[(dr(o['eta'],o['phi'],*g)<o['rad'][:,None]).any(1) for g in G]
        for i in range(len(o['pt'])): O.append((ie,im,o['eta'][i],o['pt'][i],real[0][i],real[1][i],o['rad'][i],o['cand'][i]))
print(dict(log)); O=np.array(O,dtype=float); N=len(ev); c2=[]; x2=[]
reg=region(O[:,2])
for rn in ['all']+REG:
    for bn,lo,hi in BINS:
        q=((rn=='all')|(reg==(REG.index(rn) if rn!='all' else -1)))&(O[:,3]>=lo)&(O[:,3]<hi)
        row=[rn,bn,N]; pe={}
        for im,m in enumerate(MS):
            z=q&(O[:,1]==im)
            for kind,sel in (('fake',O[:,4]==0),('real',O[:,4]==1)):
                row.append(int((z&sel).sum())); pe[m,kind]=np.bincount(O[z&sel,0].astype(int),minlength=N)
            x2.append([rn,bn,m,int((z&(O[:,5]==0)).sum()),int((z&(O[:,5]==1)).sum())])
        c2.append(row)
        for kind in ('fake','real'):
            for a,b in PAIRS:
                d=pe[a,kind]-pe[b,kind]; c3.append(['MinBias',kind+' objects',rn,bn,f'{a}-{b}',N,int(d.sum()),float(np.sqrt((np.abs(d)).sum())),float(np.sqrt((d**2).sum())),int(d[d>0].sum()),int(-d[d<0].sum()),100*d.sum()/N,100*float(np.sqrt((d**2).sum()))/N])
for name,sel in (('with track',O[:,6]<.1),('without track',O[:,6]>.1)):
    z=(O[:,1]==3)&(O[:,7]>=0)&sel; print('M4 additions MinBias',name,'fake',int((z&(O[:,4]==0)).sum()),'real',int((z&(O[:,4]==1)).sum()))
h2=['region','pt','events']+[f'{m}_{k}' for m in MS for k in('fake','real')];save('C2',h2,c2)
save('C2_truth_with_eta_vertex_cut',['region','pt','method','fake','real'],x2)
h3=['sample','what','region','pt','pair','N','diff','err_pair','err_event','gain','loss','diff_pct','err_pct'];save('C3',h3,c3)
print('\nC1');show(h1,[r for r in c1 if r[1]=='all']);print('\nC2');show(h2,[r for r in c2 if r[0]=='all'])
print('\nC2 other truth reading');show(['region','pt','method','fake','real'],[r for r in x2 if r[0]=='all'])
print('\nC3');show(h3,[r for r in c3 if r[2]=='all']);print('\nC4');show(h4,c4);print('\nC5');show(h5,[r for r in c5 if r[0]=='BsToMuMu'])
