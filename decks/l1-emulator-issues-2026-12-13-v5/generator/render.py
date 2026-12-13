import json,sys,os,subprocess
S='/tmp/claude-31008/s/599367624097/scratchpad'
deck=sys.argv[1]; only=sys.argv[2:] 
base=f'{S}/{deck}/project'; out=f'{S}/{deck}/render3'; os.makedirs(out,exist_ok=True)
bm=json.load(open(f'{S}/blobmap.json'))
d=json.load(open(base+'/deck.json')); css=open(base+'/deck.css').read()
for i,sid in enumerate(d['order'],1):
    if only and sid not in only: continue
    sec=open(f'{base}/slides/{sid}.html').read()
    for k,v in bm.items(): sec=sec.replace(f'/_blob/{k}',f'file://{S}/deck-plots/{v}')
    html=f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
body{{margin:0;counter-reset:page {i-1};}} section{{position:relative;width:1920px;height:1080px;box-sizing:border-box;overflow:hidden}} section::before{{content:"";position:absolute;top:920px;left:0;width:1920px;border-top:2px dashed red;}} aside{{display:none}}
{css}</style></head><body>{sec}</body></html>'''
    h=f'{out}/{i:02d}-{sid}.html'; open(h,'w').write(html)
    subprocess.run(['firefox','--headless','--profile',f'{S}/ffprof2','--screenshot',f'{out}/{i:02d}-{sid}.png','--window-size=1920,1080',f'file://{h}'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=120)
    print(sid, os.path.exists(f'{out}/{i:02d}-{sid}.png'))
