"""Build the website without a package manager. Run from anywhere with Python 3.10+."""
from html import escape
from pathlib import Path
from shutil import copyfile, rmtree
import re
import library
import sys

site = Path(__file__).resolve().parent
sys.path.insert(0, str(site))
from bench_data import build_bench_sections
root = site.parent
out = root / '_site'
repo = 'https://github.com/maplepreneur/vampiric-web'
release = 'https://github.com/anomalyco/blood/releases/tag/v0.0.24'
pages = [
    ('', 'Getting started', 'Run the three tests with Blood 0.0.24 and check that a draft stays private.'),
    ('journal', 'Night Journal', 'Follow a post from draft to published and back again in the interactive browser demo.'),
    ('conventions', 'Proposed layout', 'Explore how a scaffold could connect a model, typed HTML views, routes and a migration.'),
    ('contributing', 'Contributing', 'Help shape Vampiric Web by trying the example and reporting where the workflow gets in the way.'),
]
if out.exists():
    rmtree(out)
(out/'assets').mkdir(parents=True)
for f in [*sorted((site/'assets').glob('*')), site/'art/castle.png', site/'art/headline.png',
          root/'brand/logo/favicon.svg', root/'brand/logo/wordmark-on-dark.png', root/'brand/tokens.css']:
    copyfile(f, out/'assets'/f.name)

def write(path, html):
    file = out / path
    file.parent.mkdir(exist_ok=True, parents=True)
    file.write_text(html, encoding='utf-8')

def icon(name):
    paths = {
        'arrow':'<path d="M4 12h16m-7-7 7 7-7 7"/>',
        'external':'<path d="M6 18 18 6M7 6h11v11"/>',
        'book':'<path d="M12 6Q8 3 2 5v14q6-2 10 1 4-3 10-1V5q-6-2-10 1v14"/>',
        'play':'<path d="m6 4 13 8-13 8Z"/>',
        'menu':'<path d="M3 6h18M3 12h18M3 18h18"/>',
        'copy':'<rect x="8" y="8" width="13" height="13" rx="2"/><path d="M16 5V4a1 1 0 0 0-1-1H4a1 1 0 0 0-1 1v11a1 1 0 0 0 1 1h1"/>',
        'github':'<path fill="currentColor" stroke="none" d="M12 .6a11.7 11.7 0 0 0-3.7 22.8c.6.1.8-.3.8-.6v-2.3c-3.3.7-4-1.4-4-1.4-.5-1.3-1.3-1.7-1.3-1.7-1-.7.1-.7.1-.7 1.2.1 1.8 1.2 1.8 1.2 1.1 1.8 2.8 1.3 3.4 1 .1-.7.4-1.2.7-1.5-2.6-.3-5.3-1.3-5.3-5.8 0-1.3.4-2.3 1.2-3.2-.1-.3-.5-1.5.1-3.1 0 0 1-.3 3.3 1.2a11.3 11.3 0 0 1 6 0c2.3-1.5 3.2-1.2 3.2-1.2.7 1.6.3 2.8.2 3.1.8.9 1.2 1.9 1.2 3.2 0 4.5-2.8 5.5-5.4 5.8.5.4.8 1.1.8 2.2v3.2c0 .3.2.7.8.6A11.7 11.7 0 0 0 12 .6Z"/>',
    }
    shape = paths.get(name)
    if shape is None:
        shape = (root/'brand/icons'/f'{name}.svg').read_text().split('</title>')[1].split('</svg>')[0]
    return f'<svg class="icon" width="20" height="20" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{shape}</svg>'

def page(title, desc, main, current=''):
    def nav(label, href):
        aria = ' aria-current="page"' if current==label else ''
        return f'<a href="{href}"{aria}>{label}</a>'
    logo='<a class="logo" href="/"><img src="/assets/wordmark-on-dark.png" width="666" height="128" alt="Vampiric Web"></a>'
    return f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}"><meta name="theme-color" content="#171521">
<meta property="og:title" content="{escape(title)}"><meta property="og:description" content="{escape(desc)}">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/tokens.css"><link rel="stylesheet" href="/assets/site.css">
<script defer src="/assets/site.js"></script>
</head><body>
<a class="skip" href="#content">Skip to content</a>
<header><div class="wrap bar">{logo}
<button class="menu" aria-controls="menu-links" aria-expanded="false" aria-label="Navigation">{icon('menu')}</button>
<nav id="menu-links" aria-label="Main">{nav('Why Blood?','/why-blood/')}{nav('Docs','/docs/')}{nav('Benchmarks','/benchmarks/')}{nav('Roadmap','/#roadmap')}<a class="github" href="{repo}">{icon('github')} GitHub {icon('external')}</a></nav></div></header>
<main id="content">{main}</main>
<footer><div class="wrap">{logo}<a href="/docs/contributing/">Contribute</a><a href="/brand/">Brand &amp; icons</a><a href="{repo}/blob/main/LICENSE">MIT License</a><a href="https://blood-lang.org/">Blood {icon('external')}</a></div></footer>
</body></html>"""

def copybutton(label='Copy code'):
    return f'<button class="copy" aria-label="{label}" title="{label}">{icon("copy")}<span aria-live="polite"></span></button>'

def scene(name):
    return f'''<div class="sky"><video muted loop playsinline preload="none" aria-hidden="true"
        poster="/assets/{name}.png" data-scene="/assets/{name}.mp4"></video></div>
        <button class="playback" hidden>Play animation</button>'''

def fill(content):
    content = re.sub(r'@scene\((twilight|midnight)\)', lambda m: scene(m[1]), content)
    content = content.replace('@taskcopy', copybutton('Copy agent task'))
    return re.sub(r'@icon\(([a-z]+)\)',lambda m:icon(m[1]),content).replace('@copy',copybutton()).replace('@repo',repo).replace('@blood',release)

source = (root/'examples/visibility/main.blood').read_text()
sample = source[source.index('fn visible'):source.index('pub fn main')].strip()
def highlight(line):
    bits = re.split(r'(".*?"|\b(?:fn|if|else|true|false|bool|str|i32|visible|detail_status|index_title|\d+)\b)',line)
    def token(word):
        if word.startswith('"'): return 'str'
        if word in ['fn','if','else']: return 'syntax'
        if word.isnumeric(): return 'num'
        if word in ['visible','detail_status','index_title']: return 'func'
        return 'type'
    return ''.join(escape(w) if i%2==0 else f'<span class="{token(w)}">{escape(w)}</span>' for i,w in enumerate(bits))

home=fill((site/'pages/home.html').read_text()).replace('@sample','\n'.join(highlight(line) for line in sample.splitlines()))
write('index.html',page('Vampiric Web — Build web apps with Blood','An open-source experiment in Blood. Give a coding agent a bug, run the tests and review the fix. Our goals are fast pages and code builders can maintain.',home,'Overview'))

count = library.build(out / 'assets')
copyfile(root/'brand/library/LUCIDE.txt', out/'assets/LUCIDE.txt')
copyfile(root/'brand/library/SCENES.txt', out/'assets/SCENES.txt')
brand = fill((site/'pages/brand.html').read_text()).replace('@count', f'{count:,}')
write('brand/index.html', page('Brand and icons · Vampiric Web', 'Find icons, download the kit and explore the visual identity.', brand))

for i,(slug,title,description) in enumerate(pages):
    links=''
    for s,l,_ in pages:
        active=' aria-current="page"' if s==slug else ''
        links+=f'<a href="/docs/{s+"/" if s else ""}"{active}>{l}</a>'
    content=fill((site/'pages'/((slug or 'start')+'.html')).read_text())
    nxt,name,_=pages[(i+1)%len(pages)]
    main=f"""<div class="wrap docs"><aside><div class="eyebrow">Documentation</div><nav aria-label="Documentation">{links}</nav><a class="source" href="https://github.com/maplepreneur/vampiric.dev/tree/main/site/pages">Edit on GitHub {icon('external')}</a></aside>
<article><div class="status">Experimental release</div><h1>{title}</h1>{content}
<a class="next" href="/docs/{nxt+"/" if nxt else ""}">{name} {icon('arrow')}</a></article></div>"""
    write('docs/'+(slug+'/' if slug else '')+'index.html',page(title+' · Vampiric Web docs',description,main,'Docs'))
demo = (root/'demo/index.html').read_text()
demo=demo.replace('<main>', '<main><a href="/docs/journal/" style="color:#8be9fd;display:inline-block;margin:8px 0 22px">← Back to the guide</a>').replace('</head>', '<link rel="icon" href="/assets/favicon.svg"></head>')
write('demo/index.html',demo)
write('404.html',page('Page missing · Vampiric Web','This page is missing.', '<div class="wrap missing"><div class="eyebrow">404</div><h1>Page missing</h1><p>The castle has a few unfinished rooms.</p><a class="button primary" href="/">Back home</a></div>'))

# Render the language comparison directly from the repository's Markdown table.
rows = []
for line in (root / 'WHY-BLOOD.md').read_text().splitlines():
    if line.startswith('| ['):
        label,reason,experiment=line.strip('|').split('|')
        match = re.fullmatch(r'\[(.+?)\]\((.+?)\)', label.strip())
        rows.append(f'<section><h3><a href="{escape(match[2])}">{escape(match[1])} {icon("external")}</a></h3><p>{escape(reason.strip())}</p><p><strong>In Blood</strong> {escape(experiment.strip())}</p></section>')
assert len(rows)==8
effect = (root/'examples/effects/main.blood').read_text().split('pub fn main')[0].split('\n\n',1)[1].strip()
why=fill((site/'pages/why.html').read_text()).replace('@effect',escape(effect)).replace('@languages','<div class="languages">'+''.join(rows)+'</div>')
write('why-blood/index.html',page('Why Blood? · Vampiric Web','Why typed effects, generated HTTP services and incremental testing matter for a web framework.',why,'Why Blood?'))
bench_blocks = build_bench_sections(root)
bench_src = (site/'pages/benchmarks.html').read_text()
for key, val in bench_blocks.items():
    bench_src = bench_src.replace(key, val)
assert '@bench_' not in bench_src
write('benchmarks/index.html',page('Benchmarks · Vampiric Web','Measured HTTP throughput for Vampiric, Express, Phoenix, Rails, Axum, Next.js and Go, with latency, method and honest scope boundaries.',fill(bench_src),'Benchmarks'))
bench_report = (root/'benchmarks/http/report/index.html').read_text().replace(
    'href="../results/raw/"', 'href="/assets/http-samples-2026-12-27.zip"')
write('benchmarks/report/index.html',bench_report)
(out/'benchmarks/results').mkdir(parents=True, exist_ok=True)
copyfile(root/'benchmarks/http/results/summary.csv', out/'benchmarks/results/summary.csv')
copyfile(root/'benchmarks/http/results/latest.json', out/'benchmarks/results/latest.json')
print('Built',len(list(out.rglob('*.html'))),'pages')
