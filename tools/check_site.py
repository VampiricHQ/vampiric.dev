"""Verify a complete _site build with Python's standard library."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree
from zipfile import ZipFile
import json
import re
import tarfile

root = Path(__file__).resolve().parents[1] / '_site'
assets = root / 'assets'


class Links(HTMLParser):
    def __init__(self, page):
        super().__init__()
        self.ids = set()
        self.links = []
        self.feed(page.read_text())

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key == 'id':
                self.ids.add(value)
            if key in {'href', 'src', 'poster', 'data-scene'} and value:
                self.links.append(value)


def check_pages():
    pages = {file: Links(file) for file in root.rglob('*.html')}
    for page, html in pages.items():
        for link in html.links:
            url = urlsplit(urljoin('/' + str(page.relative_to(root)), link))
            if url.scheme or url.netloc:
                continue
            target = root / url.path.lstrip('/')
            if target.is_dir():
                target /= 'index.html'
            assert target.is_file(), (page, link)
            if url.fragment and target in pages:
                assert url.fragment in pages[target].ids, (page, link)
    print(f'Checked internal links on {len(pages)} pages')


def current_package(kit):
    version = json.loads(kit.read('package.json'))['version']
    return tarfile.open(assets / f'vampiric-icons-{version}.tgz')


def check_icons():
    assert (assets / 'favicon.svg').read_bytes() == (root.parent / 'site/assets/favicon.svg').read_bytes()
    rows = json.loads((assets / 'catalog.json').read_text())
    names = {name for name, family, tags in rows}
    marks = {'hemocortex', 'hemocortex-icon', 'vampiric-tech', 'vampiric-tech-icon', 'vampiric-cli', 'vampiric-cli-icon',
             'vampiric-site', 'vampiriccloud-site', 'hemocortex-site', 'ship-it',
             'original-hemocortex-tidepool', 'original-hemocortex-tidepool-icon', 'original-hemocortex-tidepool-site',
             'original-hemocortex-skim', 'original-hemocortex-skim-icon', 'original-hemocortex-skim-site',
             'vampiric-cloud', 'vampiric-cloud-icon',
             'vampiric-cloud-site', 'vampiric-cloud-static', 'vampiric-cloud-hosting',
             'vampiric-cloud-embedded', 'vampiric-cloud-backend', 'vampiric-cloud-storage',
             'vampiric-web', 'vampiric-web-icon', 'original-vampiric', 'original-vampiric-icon',
             'original-hemocortex', 'original-hemocortex-icon', 'original-vampiric-cloud', 'original-vampiric-cloud-icon',
             'original-vampiric-cloud-sky', 'original-vampiric-cloud-sky-icon',
             'original-vampiric-tech', 'original-vampiric-tech-icon'}
    assert len(rows) == len(names) and {'bat', 'night-journal', 'vamp-cli', 'mdi-bat', 'tabler-bat', *marks} <= names
    assert any(name == 'ship-it' and family == 'Signature' and 'ship it!' in tags and 'nightliner' in tags
               for name, family, tags in rows)
    css = (assets / 'vampiric.css').read_text()
    references = re.findall(r'\.vi-([\w-]+)\{background-image:url\((.*?)\)', css)
    assert dict(references) == {name: f'still/{name}.svg' for name in names}
    with ZipFile(assets / 'vampiric.zip') as kit, current_package(kit) as npm:
        members = {item.name for item in npm}
        for file in ['catalog.json', 'vampiric.css', 'NOTICES.txt']:
            assert kit.read(file) == (assets / file).read_bytes() == npm.extractfile('package/' + file).read()
        assert b'id="offline-data"' in kit.read('index.html')
        for name, family, _ in rows:
            still, motion = f'still/{name}.svg', f'motion/{name}.svg'
            assert 'package/' + still in members, name
            assert kit.read(still) == (assets / still).read_bytes(), name
            if name in marks:
                source = root.parent / 'brand/library/marks' / f'{name}.svg'
                assert source.read_bytes() == kit.read(motion) == npm.extractfile('package/' + motion).read(), name
                assert f'url({motion})' in css, name
            if family not in ('Material', 'Tabler'):
                assert kit.read(motion) == (assets / motion).read_bytes(), name
            for file in [still, motion]:
                data = kit.read(file)
                assert ElementTree.fromstring(data).get('viewBox') == '0 0 24 24', file
                assert (b'prefers-reduced-motion' in data) == (file == motion), file
                if file == still:
                    assert b'<animate' not in data, file
                elif name in {'hemocortex', 'hemocortex-icon', 'hemocortex-site'}:
                    assert b'lamp0 4s' in data and b'lamp1 4s' in data and b'star 4s' in data and b'drop 4s' in data, file
                elif name in {'original-hemocortex-skim', 'original-hemocortex-skim-icon', 'original-hemocortex-skim-site'}:
                    assert b'storage2 4s' in data and b'tray 4s' in data, file
                elif name in {'original-hemocortex-tidepool', 'original-hemocortex-tidepool-icon'}:
                    assert b'vi-svg-hc-drip 4s' in data and b'vi-svg-hc-signal 4s' in data, file
                elif name in {'vampiric-cloud', 'vampiric-cloud-icon', 'vampiriccloud-site'}:
                    assert b'<animate attributeName="d"' in data and re.search(rb'vi-svg-vcs?-rest', data), file
    print(f'Checked {len(rows):,} icons, static and animated SVGs, CSS, ZIP and npm package')


if __name__ == '__main__':
    check_pages()
    check_icons()
