"""Render each slide of the backup draft deck (copy of decks/muhlt-strategy-2026-12-14-draft/render/render.py, plus a base href so images in project/assets load) to PNG with headless Firefox (same method as decks/muhlt-overview-2026-12-13-v4/generator/render.py).
usage: python3 render.py <firefox profile dir>
Writes render/NN-<slide>.html and render/NN-<slide>.png next to this script. Speaker notes (aside) are hidden."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
base = os.path.join(HERE, '..', 'project')
prof = sys.argv[1]
os.makedirs(prof, exist_ok=True)
d = json.load(open(os.path.join(base, 'deck.json')))
css = open(os.path.join(base, 'deck.css')).read()
fonts = d['faces']['inter']['href']
for i, sid in enumerate(d['order'], 1):
    sec = open(os.path.join(base, 'slides', sid + '.html')).read()
    html = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><base href="file://{os.path.abspath(base)}/"><link rel="stylesheet" href="{fonts}"><style>
body{{margin:0}} section{{position:relative;width:1920px;height:1080px;box-sizing:border-box;overflow:hidden}} aside{{display:none}}
{css}</style></head><body>{sec}</body></html>'''
    h = os.path.join(HERE, f'{i:02d}-{sid}.html')
    open(h, 'w').write(html)
    png = os.path.join(HERE, f'{i:02d}-{sid}.png')
    subprocess.run(['firefox', '--headless', '--profile', prof, '--screenshot', png, '--window-size=1920,1080', 'file://' + h],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
    print(sid, os.path.exists(png))
