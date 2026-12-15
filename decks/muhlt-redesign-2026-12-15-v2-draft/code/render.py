"""Render the slides of this deck to PNG with headless Firefox (copied from decks/l1-emulator-issues-2026-12-15-v6/code/render.py).
usage: python3 render.py <firefox profile dir> [slide id ...]   Images are referenced as assets/<file> and read from ../assets."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); base = os.path.join(HERE, '..', 'project'); out = os.path.join(HERE, '..', 'render')
os.makedirs(out, exist_ok=True)
prof = sys.argv[1]; only = sys.argv[2:]
d = json.load(open(os.path.join(base, 'deck.json'))); css = open(os.path.join(base, 'deck.css')).read()
for i, sid in enumerate(d['order'], 1):
    if only and sid not in only: continue
    sec = open(os.path.join(base, 'slides', sid + '.html')).read()
    sec = sec.replace('src="assets/', 'src="file://' + os.path.abspath(os.path.join(HERE, '..', 'assets')) + '/')
    html = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300..700&family=Inter:wght@400;600&display=swap"><style>
body{{margin:0}} section{{position:relative;width:1920px;height:1080px;box-sizing:border-box;overflow:hidden}} aside{{display:none}}
{css}</style></head><body>{sec}</body></html>'''
    h = os.path.join(out, f'{i:02d}-{sid}.html'); open(h, 'w').write(html); png = h[:-5] + '.png'
    subprocess.run(['firefox', '--headless', '--no-remote', '--profile', prof, '--screenshot', png, '--window-size=1920,1080', 'file://' + h], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
    print(sid, os.path.exists(png))
