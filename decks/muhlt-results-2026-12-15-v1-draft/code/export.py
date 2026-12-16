"""Make the publishable copy of the deck (Slides artifact). Plots are drawn by plots.py and copied, image paths replaced by the uploaded ones in code/blobs.json. usage: export.py <outdir>"""
import sys,os,json,shutil,datetime
H=os.path.dirname(os.path.abspath(__file__)); P=H+'/../'; O=sys.argv[1]; os.makedirs(O+'/project/slides',exist_ok=True); os.makedirs(O+'/assets',exist_ok=True)
for f in os.listdir(P+'assets'): shutil.copy(P+'assets/'+f,O+'/assets/'+f)
b=json.load(open(H+'/blobs.json')) if os.path.exists(H+'/blobs.json') else {}
alt={'eff_all.png':'Fraction of true muons found against pT in barrel, overlap and endcap, release HLT and new','fakes_all.png':'Fakes per MinBias event against pT in barrel, overlap and endcap, release HLT and new','segment_time.png':'Time of the standalone muon candidates in BsToMuMu and MinBias, split by true muon of this crossing, of another crossing and none'}
d=json.load(open(P+'project/deck.json')); at=b.get('_created','2026-12-16T01:44:24Z')
for s in d['order']:
    t=open(f'{P}project/slides/{s}.html').read()
    for k,a in alt.items(): t=t.replace(f'src="assets/{k}"',f'src="{b.get(k,"")}" alt="{a}"')
    open(f'{O}/project/slides/{s}.html','w').write(t)
shutil.copy(P+'project/deck.css',O+'/project/deck.css')
json.dump({'v':5,'createdOnFiles':{'v':1,'at':at},'lists':'css','format':{'v':1,'shared':['project/deck.css']},'title':d['title'],'order':d['order'],'cover':'cover','sections':{'s1':{'description':'Main results of the muon redesign next to the release HLT.','start':'cover'},'s2':{'description':'Backup with the details.','start':'regions'}},'faces':{},'designSystems':[]},open(O+'/project/deck.json','w'),indent=1)
