#!/usr/bin/env python3
"""muhlt live page (14 Dec 2026). One standing page, pinned in the claude.ai sidebar, that carries every new plot and
slide as it is reported, newest first, so A. Yagil sees it in one click (his words 14 Dec: "I want to be able to see
them as you report. most 1 click"; "I am having difficulties copying and/or clicking on links here").

usage: make_live.py <spec.json> <out.html>
spec.json: {"updated": "...", "items": [{"title", "when", "status", "bullets": [...], "images": [{"png", "caption"}],
            "links": [{"text", "url"}]}, ...]}  newest first. PNGs are embedded as data URIs (one self-contained file).
"""
import sys, json, base64, html

CSS = """
:root{color-scheme:light dark;--bg:light-dark(#fbfbf8,#11151c);--ink:light-dark(#14213d,#e8ecf2);--mut:light-dark(#4a5568,#a9b4c4);
--card:light-dark(#ffffff,#1a202a);--acc:#1f5faf;--warn:#b5470b}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Inter,Arial,sans-serif;overflow-x:clip}
header{padding:20px 16px 8px;max-width:1240px;margin:auto}
h1{font:700 32px/1.1 'Space Grotesk',Arial,sans-serif;margin:0 0 6px}
.upd{color:var(--mut);font-size:14px}
nav{max-width:1240px;margin:auto;padding:4px 16px;display:flex;gap:14px;flex-wrap:wrap;font-size:14px}
nav a{color:var(--acc)}
section{max-width:1240px;margin:16px auto;padding:16px;background:var(--card);border-radius:8px}
h2{font:700 24px/1.15 'Space Grotesk',Arial,sans-serif;margin:0 0 4px}
.when{color:var(--mut);font-size:14px;margin-bottom:8px}
.st{font-size:14px;font-weight:600;color:var(--warn)}
.st.ok{color:var(--acc)}
ul{margin:6px 0 10px;padding-left:22px}
figure{margin:12px 0}
img{width:100%;height:auto;background:#fff;border-radius:4px}
figcaption{font-size:14px;color:var(--mut)}
table{border-collapse:collapse;font-variant-numeric:tabular-nums}
th,td{padding:6px 14px 6px 0;text-align:left;border-bottom:1px solid var(--mut)}
"""


def main():
    spec = json.load(open(sys.argv[1]))
    out = []
    out.append('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
               '<meta name="viewport" content="width=device-width, initial-scale=1">'
               '<title>muhlt live</title>'
               '<meta name="claude:search" content="A running log page of physics plots and short result notes, '
               'newest first. Each entry has a title, time, check status, a few bullet points and full-width plots. '
               'Also called a plot log or results feed.">'
               '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@700&family=Inter:wght@400;600&display=swap">'
               f'<style>{CSS}</style></head><body>')
    out.append(f'<header><h1>muhlt live</h1><div class="upd">Updated {html.escape(spec["updated"])}. Newest first.</div></header>')
    out.append('<nav>' + ''.join(f'<a href="#i{k}">{html.escape(it["title"])}</a>' for k, it in enumerate(spec['items'])) + '</nav>')
    for k, it in enumerate(spec['items']):
        st = it.get('status', '')
        cls = 'st ok' if st.lower().startswith('checked') else 'st'
        out.append(f'<section id="i{k}"><h2>{html.escape(it["title"])}</h2>'
                   f'<div class="when">{html.escape(it.get("when", ""))} <span class="{cls}">{html.escape(st)}</span></div>')
        if it.get('bullets'):
            out.append('<ul>' + ''.join(f'<li>{html.escape(b)}</li>' for b in it['bullets']) + '</ul>')
        for tb in it.get('tables', []):  # {"caption", "head", "rows"} (15 Dec 2026)
            row = lambda r, t: '<tr>' + ''.join(f'<{t}>{html.escape(str(c))}</{t}>' for c in r) + '</tr>'
            out.append(f'<figure><div style="overflow-x:auto"><table>{row(tb["head"], "th")}{"".join(row(r, "td") for r in tb["rows"])}</table></div>'
                       f'<figcaption>{html.escape(tb["caption"])}</figcaption></figure>')
        for lk in it.get('links', []):
            out.append(f'<p><a href="{html.escape(lk["url"])}">{html.escape(lk["text"])}</a></p>')
        for im in it.get('images', []):
            b64 = base64.b64encode(open(im['png'], 'rb').read()).decode()
            out.append(f'<figure><img src="data:image/png;base64,{b64}" alt="{html.escape(im["caption"])}">'
                       f'<figcaption>{html.escape(im["caption"])}</figcaption></figure>')
        for tx in it.get('texts', []):  # full text of a report, folded (15 Dec 2026)
            body = html.escape(open(tx['file']).read())
            out.append(f'<details><summary>{html.escape(tx["caption"])}</summary>'
                       f'<pre style="white-space:pre;overflow-x:auto;font-size:13px">{body}</pre></details>')
        out.append('</section>')
    out.append('</body></html>')
    open(sys.argv[2], 'w').write('\n'.join(out))


if __name__ == '__main__':
    main()
