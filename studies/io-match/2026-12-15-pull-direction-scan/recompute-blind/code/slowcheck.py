"""Separate row-by-row implementation (csv module, dicts, no pandas joins) of counting, compared with table1 numbers; plus hand prints."""
import csv,gzip,collections,math
from bisect import bisect_right as br
P='/ceph/users/yagil/muhlt/blind-2026-12-15-matchcuts/'
rd=lambda f:csv.DictReader((gzip.open if f.endswith('gz') else open)(f,'rt'))
fl=lambda z:float(z) if z!='' else float('nan')
pb=lambda p:br([4,5,10,200],p); rb=lambda e:br([.83,1.24],abs(e))
PT=['3-4','4-5','5-10','10-200','>200'];RG=['barrel','overlap','endcap']
K={(r['table'],r['det'],r['station']):(float(r['u_cut']),float(r['v_cut'])) for r in rd(P+'cut_K.csv')}
def tab(f,a,b): return {(r['ptbin'],r['region'],r['det'],r['st']):(float(r[a]),float(r[b])) for r in rd(P+'check/out/'+f)}
M=tab('cuts_M.csv','Cx','Cy');R=tab('cuts_R.csv','Cx','Cy');T=tab('cuts_T_f0.99_all.csv','Cs','Ct');TT=tab('cuts_T_f0.99_tagged.csv','Cs','Ct')
for d in('signal','minbias'):
    st=collections.defaultdict(lambda:collections.defaultdict(set)); hand=collections.defaultdict(list)
    for r in rd(P+d+'/segments.csv.gz'):
        if int(r['evt'])%2==0: continue
        k=(r['sample'],r['file'],r['ev'],r['trk']); p=float(r['trk_pt']); c=(PT[pb(p)],RG[rb(float(r['trk_eta']))],r['det'],r['st'])
        if len(hand)<3 or k in hand: hand[k].append((r,c))
        for n,(x,y),(cx,cy) in (('K','uv',K['pT>15' if p>15 else 'pT<=15',r['det'],r['st']]),('M','uv',M[c]),('R','uv',R[c]),('T','st',T[c]),('TT','st',TT[c])):
            if fl(r[x])<cx and (r['has_v']=='0' or fl(r[y])<cy): st[k][n].add((r['det'],r['st']))
    tr={(r['sample'],r['file'],r['ev'],r['trk']):(float(r['pt']),r['in_tag']=='1') for r in rd(P+d+'/tracks.csv.gz') if int(r['evt'])%2}
    F={n:{k for k in tr if tr[k][0]>3 and len(st[k][n])>=2} for n in('K','M','R','T','TT')}
    if d=='minbias': print('bkg',{n:(len(F[n]),sum(tr[k][1] for k in F[n])) for n in F})
    else:
        mu=[(r['sample'],r['file'],r['ev'],r['trk']) for r in rd(P+'signal/muons.csv.gz') if r['sample']=='BsToMuMu' and int(r['evt'])%2 and float(r['tp_pt'])>3]
        print('sig n',len(mu),{n:(sum(k in F[n] for k in mu),sum(k in F[n] and tr[k][1] for k in mu)) for n in F})
        for k,v in hand.items():
            print('HAND',k,'pt,tag',tr[k])
            for r,c in v: print('   st',r['det'],r['st'],*[f"{q}={r[q]}" for q in('u','v','s','t','has_v','own')],'K',K['pT>15' if float(r['trk_pt'])>15 else 'pT<=15',r['det'],r['st']],'R',R[c],'T',T[c])
            print('   stations passing',{n:sorted(st[k][n]) for n in st[k]})
