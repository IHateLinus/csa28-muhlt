# Independent recomputation, blind check of muon ID and isolation, 18 Dec 2026.
import pandas as pd, numpy as np, math
D='/ceph/users/yagil/muhlt/check-id-iso-2026-12-18/'
idc=pd.read_csv(D+'id_cands.csv'); ie=pd.read_csv(D+'iso_even.csv'); io=pd.read_csv(D+'iso_odd.csv')
rows=[]
def rec(table,cls,qty,N,k,extra=''):
    p=k/N if N else float('nan'); e=math.sqrt(p*(1-p)/N) if N else float('nan')
    rows.append(dict(table=table,cls=cls,quantity=qty,N=N,passing=k,pct=100*p,binom_err_pct=100*e,note=extra))
    return f"{N:6d} {k:6d} {100*p:7.2f} +- {100*e:5.2f}"
def q_up(x,frac_num,frac_den=100):
    # smallest v in sample with count(x<=v) >= frac*n
    x=np.sort(np.asarray(x)); n=len(x); k=-(-frac_num*n//frac_den); return x[k-1]
def wp(s,x_num):
    # largest t with count(s>=t) >= x*n
    s=np.sort(np.asarray(s))[::-1]; n=len(s); k=-(-x_num*n//100); return s[k-1]

print('########## ISOLATION')
def isoclasses(d):
    S,C=d['sample'],d['class']
    return {'prompt W/Z (WToMuNu+ZMM prompt)':d[S.isin(['WToMuNu','ZMM'])&(C=='prompt')],
     'ttbar W':d[(S=='TTbar')&(C=='W')],'ttbar b':d[(S=='TTbar')&(C=='b')],'ttbar c':d[(S=='TTbar')&(C=='c')],
     'ttbar tau':d[(S=='TTbar')&(C=='tau')],'ttbar pileup':d[(S=='TTbar')&(C=='pileup')],'ttbar fake':d[(S=='TTbar')&(C=='fake')],
     'MinBias pileup':d[(S=='MinBias')&(C=='pileup')],'MinBias fake':d[(S=='MinBias')&(C=='fake')],'BsToMuMu bdecay':d[(S=='BsToMuMu')&(C=='bdecay')]}
ce=isoclasses(ie); co=isoclasses(io)
xa=ce['ttbar W'].reliso_dz005.values; xb=ce['prompt W/Z (WToMuNu+ZMM prompt)'].reliso_dz005.values
A=q_up(xa,99); B=q_up(xb,99)
print(f'cut A = {A!r} from N={len(xa)} even ttbar W; rank {-(-99*len(xa)//100)}; sorted top 5: {np.sort(xa)[-5:]}')
print(f'cut B = {B!r} from N={len(xb)} even prompt W/Z; rank {-(-99*len(xb)//100)}; sorted top 12: {np.sort(xb)[-12:]}')
print('frac(<=A) even ttW',(xa<=A).mean(),' frac(<A)',(xa<A).mean(),'| frac(<=B) even prompt',(xb<=B).mean(),' frac(<B)',(xb<B).mean())
print('even frac reliso==0: ttW',(xa==0).mean(),' prompt',(xb==0).mean())
rng=np.random.default_rng(20261218); nb=5000
bA=np.array([q_up(rng.choice(xa,len(xa)),99) for _ in range(nb)])
bB=np.array([q_up(rng.choice(xb,len(xb)),99) for _ in range(nb)])
for n,b,c in [('A',bA,A),('B',bB,B)]:
    print(f'bootstrap cut {n}: nominal {c:.5f}, median {np.median(b):.5f}, 16-84% [{np.quantile(b,.16):.5f}, {np.quantile(b,.84):.5f}], 2.5-97.5% [{np.quantile(b,.025):.5f}, {np.quantile(b,.975):.5f}], distinct values {len(np.unique(b))}')
    rows.append(dict(table='iso_cut',cls=n,quantity='bootstrap',N=nb,passing=np.nan,pct=np.nan,binom_err_pct=np.nan,
        note=f'nominal={c};q16={np.quantile(b,.16)};q84={np.quantile(b,.84)}'))
cuts=[('A',A),('B',B),('0.1',0.1),('0.15',0.15),('0.2',0.2),('0.3',0.3)]
print('\nodd half, pass = reliso_dz005 < cut. N, passing, % +- binomial')
for name,d in co.items():
    x=d.reliso_dz005.values
    print(f'-- {name}')
    for cn,c in cuts: print(f'   cut {cn:5s} ({c:.5f}): '+rec('iso_odd',name,f'reliso<{cn}',len(x),int((x<c).sum())))
    eqA=int((x==A).sum()); eqB=int((x==B).sum())
    if eqA or eqB: print(f'   rows exactly at cut A: {eqA}, at cut B: {eqB}')
print('\nodd half, cut A, pT bins')
bins=[(3,5),(5,10),(10,20),(20,np.inf)]
for name in ['ttbar W','ttbar b']:
    d=co[name]; print(f'-- {name}; pT<3: {(d.pt<3).sum()}')
    for lo,hi in bins:
        s=d[(d.pt>=lo)&(d.pt<hi)]; print(f'   pT {lo}-{hi}: '+rec('iso_odd_ptbin',name,f'reliso<A pT{lo}-{hi}',len(s),int((s.reliso_dz005<A).sum())))

print('\n########## ID')
o=idc[idc.parity==1].copy()
o['pumu_b']=o.pumu.astype(str).str.lower().eq('true')
cls={'prompt':o[o.cls=='prompt'],'ups':o[o.cls=='ups'],'ttW':o[o.cls=='ttW'],'ttb':o[o.cls=='ttb'],'ttc':o[o.cls=='ttc'],'b':o[o.cls=='b'],
 'fakepu':o[o.cls=='fakepu'],'fakepu pileup mu':o[(o.cls=='fakepu')&o.pumu_b],'fakepu fake':o[(o.cls=='fakepu')&~o.pumu_b],
 'ttfakepu':o[o.cls=='ttfakepu'],'ttfakepu pileup mu':o[(o.cls=='ttfakepu')&o.pumu_b],'ttfakepu fake':o[(o.cls=='ttfakepu')&~o.pumu_b]}
wps={}
for x in [95,98,99]: wps[f'P{x} ref prompt']=wp(cls['prompt'].score_selected,x)
wps['P98 ref ttW']=wp(cls['ttW'].score_selected,98)
for k,t in wps.items():
    ref=cls['prompt'] if 'prompt' in k else cls['ttW']; xn=int(k[1:3])
    print(f'{k}: t = {t!r}; ref N={len(ref)}, pass {(ref.score_selected>=t).sum()} ({100*(ref.score_selected>=t).mean():.2f}%), with > instead of >=: {(ref.score_selected>t).sum()}')
for k,t in wps.items():
    print(f'-- {k} (t={t:.6f}): score >= t')
    for n,d in cls.items(): print(f'   {n:20s} '+rec('id_odd',n,f'score>={k}',len(d),int((d.score_selected>=t).sum())))
print('-- reference chi2ndof < 2.04')
for n,d in cls.items(): print(f'   {n:20s} '+rec('id_odd',n,'chi2ndof<2.04',len(d),int((d.chi2ndof<2.04).sum())))
print('-- impact parameter significance, own error')
for n,d in cls.items():
    err=np.sqrt(d.fit_dxyerr**2+(d.wx_cm*np.sin(d.phi))**2+(d.wy_cm*np.cos(d.phi))**2); sig=(d.fit_dxy.abs()/err).values
    raw=(d.fit_dxy.abs()/d.fit_dxyerr).values
    s=f'   {n:20s} N={len(d):5d}'
    for c in [2,3,5]:
        r=rec('id_odd_ip',n,f'sig<{c}',len(d),int((sig<c).sum())); s+=f' | <{c}: {int((sig<c).sum()):5d} ({100*(sig<c).mean():5.1f}%)'
    s+=f' | median sig {np.median(sig):.3f} | median |dxy|/dxyerr {np.median(raw):.3f}'
    rows.append(dict(table='id_odd_ip',cls=n,quantity='median_sig',N=len(d),passing=np.nan,pct=np.nan,binom_err_pct=np.nan,note=f'{np.median(sig)}'))
    rows.append(dict(table='id_odd_ip',cls=n,quantity='median_raw_sig',N=len(d),passing=np.nan,pct=np.nan,binom_err_pct=np.nan,note=f'{np.median(raw)}'))
    print(s)
    # comparison with provided columns
    if len(d):
        print(f'      vs dxyerr_bs: max|diff| {np.nanmax(np.abs(err-d.dxyerr_bs)):.3g}; vs sdxy_bs: max|diff| {np.nanmax(np.abs(sig-d.sdxy_bs)):.3g}; vs sdxy (raw): max|diff| {np.nanmax(np.abs(raw-d.sdxy)):.3g}')
t98=wps['P98 ref prompt']; print(f'-- P98 ref prompt (t={t98:.6f}) pass counts in pT bins; N<3 GeV listed')
for n,d in cls.items():
    s=f'   {n:20s} pT<3: {(d.pt<3).sum():4d}'
    for lo,hi in bins:
        b=d[(d.pt>=lo)&(d.pt<hi)]; k=int((b.score_selected>=t98).sum()); rec('id_odd_ptbin',n,f'score>=P98prompt pT{lo}-{hi}',len(b),k)
        s+=f' | {lo}-{hi}: {k}/{len(b)}'+(f' ({100*k/len(b):.1f}%)' if len(b) else '')
    print(s)
print('-- beam spot columns, all rows (both halves)')
for c in ['wx_cm','wy_cm','x0_cm','y0_cm']: print(f'   {c}: unique {idc[c].unique()!r}')
pd.DataFrame(rows).to_csv('results.csv',index=False)
