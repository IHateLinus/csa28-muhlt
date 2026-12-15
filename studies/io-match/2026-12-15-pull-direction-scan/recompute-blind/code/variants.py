from main import *
def one(lbl,**kw):
    t=table1(*build(**kw)[:2]); return t.assign(variant=lbl)[['variant','tagged','set','k','n','bkg']]
o=[one('default')]+[one(l,**k) for l,k in {'tie: smallest y first':dict(tie='miny'),'tie: largest y first':dict(tie='maxy'),'Cy of a pooled source uses Cx of that source':dict(cycx='source'),
 'Cy from overall best segment only, if it measures':dict(hvsel='overall'),'working point muons tp_pt>2 in 3-4 bin':dict(ptmin=2.0)}.items()]
o=pd.concat(o); o.to_csv(OUT+'variants.csv',index=False)
o['v']=o.k.astype(str)+' / '+o.bkg.astype(str); print(o.pivot_table(index=['tagged','variant'],columns='set',values='v',aggfunc='first',sort=False).to_string())
# background without the prompt-muon tracks, default reading
Fa,Ft,info,*_=build(); tm=B['muons']; ti=tm.ti[(tm.evt%2==1)&(tm.ti>=0)].to_numpy(); no=np.ones(len(bt),bool); no[ti]=False
tg=(bt.in_tag==1).to_numpy()
print('bkg without prompt-muon tracks',{n:int((Fa[n]['b']&bodd&no).sum()) for n in Fa},'tagged',{n:int((Ft[n]['b']&bodd&no&tg).sum()) for n in Ft})
i2=build(ptmin=2.0)[2]
for tag in (False,True):
    for f in FS:
        for p in range(5):
            for r in range(3):
                a,b=info[tag][0][f][p,r],i2[tag][0][f][p,r]
                if a!=b: print('q changes with tp_pt>2: tagged',tag,'f',f,PTB[p],REG[r],QG[a],'->',QG[b])
