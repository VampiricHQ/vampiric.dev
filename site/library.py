"""Build standalone SVGs and a portable kit from checked-in geometry."""
from html import escape
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import json

brand = Path(__file__).resolve().parents[1] / 'brand'
source = brand / 'library'


def shapes():
    for line in (source / 'signatures.txt').read_text().splitlines():
        name, base, accent = line.split('|')
        yield name, 'Signature', 'vampire blood night', f'<path d="{base}"/><path stroke="#FF79C6" d="{accent}"/>'
    for file in sorted((brand / 'icons').glob('*.svg')):
        yield file.stem, 'Framework', 'developer', file.read_text().split('</title>')[1].split('</svg>')[0]
    for name, (tags, nodes) in json.loads((source / 'lucide.json').read_text()).items():
        parts = []
        for tag, attrs in nodes:
            props = ' '.join(f'{k}="{escape(str(v))}"' for k, v in attrs.items())
            accent = ' stroke="#FF79C6"' if parts and len(parts) == len(nodes)-1 else ''
            parts.append(f'<{tag} {props}{accent}/>')
        yield name, 'Lucide', tags, ''.join(parts)


def build(out):
    catalog = []
    with ZipFile(out / 'vampiric.zip', 'w', ZIP_DEFLATED) as kit:
        for path in [source / 'LUCIDE.txt', brand.parent / 'LICENSE', brand / 'tokens.css']:
            kit.write(path, path.name)
        for folder in ['still', 'motion']:
            (out / folder).mkdir()
        used = set()
        for name, family, tags, drawing in shapes():
            if name in used:
                name = 'lucide-' + name
            used.add(name)
            catalog.append([name, family, tags])
            for folder in ['still', 'motion']:
                style = ''
                if folder == 'motion':
                    effect = 'translateY(-1px)' if family == 'Signature' else 'scale(.9)'
                    style = ('<style>@media(prefers-reduced-motion:no-preference){svg>g{'
                             'transform-origin:12px 12px;animation:vamp 2.4s ease-in-out infinite}'
                             '@keyframes vamp{50%{transform:' + effect + ';color:#8BE9FD}}}</style>')
                svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" '
                       f'color="#BD93F9" fill="none" stroke="currentColor" stroke-width="1.75" '
                       f'stroke-linecap="round" stroke-linejoin="round"><title>{name}</title>{style}<g>{drawing}</g></svg>')
                path = f'{folder}/{name}.svg'
                (out / path).write_text(svg)
                kit.writestr(path, svg)
        data = json.dumps(catalog)
        # Keep the picker usable from file:// without a server or fetch.
        assets = brand.parent / 'site' / 'assets'
        page = (assets.parent / 'pages/brand.html').read_text()
        picker = page[page.index('<section class="wrap library"'):].split('</section>')[0]
        picker = picker.replace('download either version', 'open either file in a new tab')
        picker = picker.replace(' download>', ' target="_blank" rel="noopener">')
        script = (assets / 'library.js').read_text().replace('/assets/', '')
        script = script.replace("fetch('catalog.json').then(response => response.json())",
                                'Promise.resolve(' + data + ')')
        kit.writestr('index.html', '<!doctype html><html lang="en"><meta charset="utf-8">'
                     '<meta name="viewport" content="width=device-width, initial-scale=1">'
                     '<title>Vampiric Web icons</title><style>' + (brand / 'tokens.css').read_text()
                     + (assets / 'site.css').read_text() + '</style>' + picker
                     + '</section><script>' + script + '</script></html>')
        kit.writestr('catalog.json', data)
        (out / 'catalog.json').write_text(data)
    return len(catalog)
