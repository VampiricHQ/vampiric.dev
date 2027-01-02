"""Build the public icon catalog, static CSS, npm tarball and offline picker."""
from gzip import GzipFile
from html import escape
from io import BytesIO
from pathlib import Path
from shutil import copyfile
from tarfile import TarFile, TarInfo
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import json
import re

site = Path(__file__).resolve().parent
brand = site.parent / 'brand'
source = brand / 'library'
VERSION = '1.5.11'
PACKAGE = f'vampiric-icons-{VERSION}.tgz'
MARKS = {
    'vampiric-web': 'brand logo framework blood north star drop wings transparent mark',
    'vampiric-web-icon': 'brand logo framework blood north star drop wings app icon night tile',
    'ship-it': 'ship it! shipit nightliner vampiric web blimp airship zeppelin pixel art launch deploy release publish',
    'vampiric-tech': 'brand logo voxel north star blood drop wings badge roundel crest 2026',
    'vampiric-tech-icon': 'brand logo voxel north star blood drop wings badge 2026 app icon night tile',
    'vampiric-cloud': 'brand logo developer hosting databases cutout lilac cloud north star drop bat wings flap soar glide flight transparent mark',
    'vampiric-cloud-icon': 'brand logo developer hosting databases cutout lilac cloud north star drop bat wings flap soar glide flight app icon night tile',
    'vampiric-cloud-site': 'brand logo vampiric cloud archived site browser window page cursor pointer north star',
    'vampiric-cloud-static': 'brand logo vampiric cloud static site hosting ssg build pages browser shooting star',
    'vampiric-cloud-hosting': 'brand logo vampiric cloud server hosting app ssr deploy launch rocket flame north star',
    'vampiric-cloud-embedded': 'brand logo vampiric cloud embedded db database studio hemocortex cms content publish ledger quill',
    'vampiric-cloud-backend': 'brand logo vampiric cloud server backend writable database hemocortex api records stack data drop north star',
    'vampiric-cloud-storage': 'brand logo vampiric storage cloud service files bucket objects chest archive drop north star',
    'vampiric-cli': 'brand logo vamp cli terminal command line toolkit fangs agent north star vampire wink chomp bite drip leap prompt transparent mark',
    'vampiric-cli-icon': 'brand logo vamp cli terminal command line toolkit fangs agent north star vampire wink chomp bite drip leap prompt app icon night tile',
    'hemocortex': 'brand logo keep beacon gothic castle towers gate cyan north star lilac pink blood drop database relational sql storage transparent mark',
    'hemocortex-icon': 'brand logo keep beacon gothic castle towers gate cyan north star lilac pink blood drop database relational sql storage app icon night tile',
    'hemocortex-site': 'brand website project hemocortex.com browser window keep beacon gothic castle towers gate pink blood drop north star database',
    'vampiric-site': 'brand website project vampiric.dev dev docs code brackets star drop transparent',
    'vampiriccloud-site': 'brand website project vampiric.cloud cloud marketing cursor pointer bat wings flight transparent',
    'original-vampiric': 'brand logo original vampiric web legacy archive fangs wings transparent mark',
    'original-vampiric-icon': 'brand logo original vampiric web legacy archive fangs wings app icon night tile',
    'original-hemocortex': 'brand logo original hemocortex database sql pink blood drop lilac cylinder storage legacy archive transparent mark',
    'original-hemocortex-icon': 'brand logo original hemocortex database sql pink blood drop lilac cylinder storage legacy archive app icon night tile',
    'original-hemocortex-tidepool': 'brand logo original tidepool pulse blood drop lilac north star layers database sql storage drip bounce legacy archive transparent mark',
    'original-hemocortex-tidepool-icon': 'brand logo original tidepool pulse blood drop lilac north star layers database sql storage drip bounce legacy archive app icon night tile',
    'original-hemocortex-tidepool-site': 'brand website original hemocortex.com browser window tidepool pulse blood drop north star database legacy archive',
    'original-hemocortex-skim': 'brand original archive legacy logo skim scan pink blood drop tilted orbit ring lilac north star layers database relational sql storage transparent mark',
    'original-hemocortex-skim-icon': 'brand original archive legacy logo skim scan pink blood drop tilted orbit ring lilac north star layers database relational sql storage app icon night tile',
    'original-hemocortex-skim-site': 'brand original archive legacy website project hemocortex.com browser window skim scan pink blood drop ring north star database',
    'original-vampiric-cloud': 'brand logo original vampiric cloud lilac bat wings drop site builder cms legacy archive transparent mark',
    'original-vampiric-cloud-icon': 'brand logo original vampiric cloud lilac bat wings drop site builder cms legacy archive app icon night tile',
    'original-vampiric-cloud-sky': 'brand logo original vampiric cloud sky cyan bat north star drop site builder cms legacy archive transparent mark',
    'original-vampiric-cloud-sky-icon': 'brand logo original vampiric cloud sky cyan bat north star drop site builder cms legacy archive app icon night tile',
    'original-vampiric-tech': 'brand logo original vampiric tech north star wings drop unbadged team web legacy archive transparent mark',
    'original-vampiric-tech-icon': 'brand logo original vampiric tech north star wings drop unbadged team web legacy archive app icon night tile',
}


def motion_group(name, transform):
    # Inline SVG styles apply to the entire document, including unrelated icons.
    return (f'<style>@media(prefers-reduced-motion:no-preference){{.vi-svg-{name}{{'
            f'transform-origin:12px 12px;animation:vi-svg-{name} 2.4s ease-in-out infinite}}'
            f'@keyframes vi-svg-{name}{{50%{{transform:{transform};color:#8BE9FD}}}}}}</style>'
            f'<g class="vi-svg-{name}">')


PULSE = motion_group('pulse', 'scale(.9)')
LIFT = motion_group('lift', 'translateY(-1px)')


def outline(nodes):
    parts = []
    for i, (tag, attrs) in enumerate(nodes):
        props = ' '.join(f'{k}="{escape(str(v))}"' for k, v in attrs.items())
        if i and i == len(nodes) - 1 and 'stroke' not in attrs:
            props += ' stroke="#FF79C6"'
        parts.append(f'<{tag} {props}/>')
    return ''.join(parts)


def shapes():
    for filename, family in [('signatures', 'Signature'), ('workbench', 'Workbench'), ('nocturne', 'Nocturne')]:
        for line in (source / f'{filename}.txt').read_text().splitlines():
            name, *tags, base, accent = line.split('|')
            keywords = ' '.join(tags) or 'vampire blood night'
            yield name, family, keywords, f'<path d="{base}"/><path stroke="#FF79C6" d="{accent}"/>'
        if family == 'Signature':
            for name, tags in MARKS.items():
                yield name, family, tags, (source / 'marks' / f'{name}.svg').read_text()
    for file in sorted((brand / 'icons').glob('*.svg')):
        yield file.stem, 'Framework', 'developer', file.read_text().split('</title>')[1].split('</svg>')[0]
    originals = {p.stem for p in (brand / 'icons').glob('*.svg')}
    originals.update(line.split('|')[0] for line in (source / 'signatures.txt').read_text().splitlines())
    for name, (tags, nodes) in json.loads((source / 'lucide.json').read_text()).items():
        # Preserve every public name from the first gallery.
        yield ('lucide-' if name in originals else '') + name, 'Lucide', tags, outline(nodes)
    with (source / 'tabler.jsonl').open() as rows:
        for line in rows:
            name, tags, nodes = json.loads(line)
            yield 'tabler-' + name, 'Tabler', tags, outline(nodes)
    with (source / 'mdi.jsonl').open() as rows:
        for line in rows:
            name, tags, path = json.loads(line)
            yield 'mdi-' + name, 'Material', tags, f'<path stroke="none" fill="currentColor" d="{path}"/>'


def notices():
    intro = '''Vampiric Icons
Originals (Signature, Workbench, Nocturne and Framework) — MIT
Lucide 1.96.0 including Feather, Tabler Icons 3.64.0 (tabler-),
and Material Design Icons 7.4.47 (mdi-) adapted for the Vampiric
palette, line weights and motion. Original licenses follow.\n'''
    return intro + '\n\n'.join(p.read_text() for p in [
        site.parent / 'LICENSE', source / 'LUCIDE.txt', source / 'TABLER.txt',
        source / 'MDI.txt', source / 'APACHE-2.0.txt'])


def offline_picker(picker, data):
    css = '\n'.join(f.read_text() for f in [
        brand / 'tokens.css', site / 'assets/site.css', site / 'assets/highlight.css'])
    js = '\n'.join((site / 'assets' / name).read_text() for name in ['highlight.js', 'library.js'])
    return ('<!doctype html><html lang="en"><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            '<title>Vampiric Icons</title><style>' + css + '</style><main class="wrap offline">'
            '<h1>Vampiric Icons</h1><p>Open an SVG or copy its HTML. See README.md for setup.</p>'
            + picker.replace('/assets/', '') + '</main><script type="application/json" id="offline-data">'
            + data.replace('<', r'\u003c') + '</script><script>' + js + '</script></html>')


def build(out, picker):
    catalog = []
    used = set()
    css = [(source / 'vampiric.css').read_text()]
    picker = picker.replace('@pulse', escape(PULSE))
    (out / 'still').mkdir()
    (out / 'motion').mkdir()
    with ZipFile(out / 'vampiric.zip', 'w') as kit, \
            GzipFile(out / PACKAGE, 'wb', mtime=0, compresslevel=6) as gzip, \
            TarFile(fileobj=gzip, mode='w') as npm:
        # Fixed timestamps make the downloadable artifacts reproducible.
        def add(path, text, *, web=True, package=True):
            data = text.encode()
            kit.writestr(ZipInfo(path), data, compress_type=ZIP_DEFLATED)
            if web:
                (out / path).write_bytes(data)
            if package:
                info = TarInfo('package/' + path)
                info.size = len(data)
                npm.addfile(info, BytesIO(data))

        add('package.json', json.dumps(dict(name='vampiric-icons', version=VERSION,
            style='vampiric.css', license='SEE LICENSE IN NOTICES.txt')), web=False)
        add('NOTICES.txt', notices())
        add('README.md', (source / 'README.md').read_text(), web=False)
        add('tokens.css', (brand / 'tokens.css').read_text(), web=False)
        for name, family, tags, drawing in shapes():
            if name in used or not re.fullmatch('[a-z0-9-]+', name) or name == 'motion':
                raise ValueError(f'Invalid or duplicate icon name: {name}')
            used.add(name)
            catalog.append((name, family, tags))
            if name in MARKS:
                # Preserve the mark's own motion, including its reduced-motion fallback.
                still = re.sub(r'<style>.*?</style>\n?', '', drawing, flags=re.S)
                # Motion-only paths such as the Keep lights need a separate resting drawing.
                resting = source / 'marks' / 'still' / f'{name}.svg'
                if resting.is_file():
                    still = resting.read_text()
                elif name in {'vampiric-cloud', 'vampiric-cloud-icon', 'vampiriccloud-site'}:
                    # The animated cutout has its own SVG timeline. Only the
                    # resting path belongs in the static download.
                    still = re.sub(r'<path class="vi-svg-vcs?-flight".*?</path>\n?', '', still, flags=re.S)
                    still = re.sub(r' class="vi-svg-vcs?-rest"', '', still)
                add(f'still/{name}.svg', still)
                add(f'motion/{name}.svg', drawing)
                css.append(f'.vi-{name}{{background-image:url(still/{name}.svg)}}')
                css.append('@media (prefers-reduced-motion: no-preference) {'
                           f'.vi-{name}.vi-motion{{animation:none;background-image:url(motion/{name}.svg)}}}}')
                continue
            svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" '
                   'color="#BD93F9" fill="none" stroke="currentColor" stroke-width="1.75" '
                   'stroke-linecap="round" stroke-linejoin="round">'
                   f'<title>{name}</title><g>{drawing}</g></svg>')
            lift = ';--vi-transform:translateY(-4%)' if family == 'Signature' else ''
            css.append(f'.vi-{name}{{background-image:url(still/{name}.svg){lift}}}')
            add(f'still/{name}.svg', svg)
            # Keep old motion URLs. The gallery assembles the two larger families
            # on demand to stay within the hosting plan's static file budget.
            group = LIFT if family == 'Signature' else PULSE
            add(f'motion/{name}.svg', svg.replace('<g>', group, 1),
                web=family not in {'Tabler', 'Material'}, package=False)
        data = json.dumps(catalog, separators=(',', ':'))
        add('vampiric.css', '\n'.join(css))
        add('catalog.json', data)
        add('index.html', offline_picker(picker, data), web=False, package=False)
    return len(catalog), picker


if __name__ == '__main__':
    with TemporaryDirectory() as temp:
        out = Path(temp)
        count, _ = build(out, (site / 'pages/picker.html').read_text())
        for filename in ('vampiric.zip', PACKAGE, 'NOTICES.txt'):
            copyfile(out / filename, source / 'releases' / filename)
        print(f'Built Vampiric Icons {VERSION} with {count:,} icons')
