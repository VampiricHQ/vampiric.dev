"""Refresh local icon sources from unpacked npm package directories.

Use @tabler/icons 3.64.0 and @mdi/svg 7.4.47. Normal site builds run offline.
"""
from pathlib import Path
from xml.etree import ElementTree
import json
import sys


destination = Path(__file__).resolve().parents[1] / "brand/library"


def package(path, name, version):
    info = json.loads((path / 'package.json').read_text())
    if (info['name'], info['version']) != (name, version):
        raise ValueError(f'Expected {name}@{version}')


def save(name, path, drawings):
    # Coalesce identical glyphs, retaining the alternate names for search.
    unique = {}
    for slug, words, nodes in drawings:
        key = json.dumps(nodes, separators=(',', ':'))
        if key in unique:
            unique[key][1].append(slug)
        else:
            unique[key] = (slug, words)
    with (destination / f'{name}.jsonl').open('w') as output:
        for geometry, (slug, words) in unique.items():
            tags = ' '.join(dict.fromkeys(' '.join(map(str, words)).lower().split()))
            output.write(f'["{slug}",{json.dumps(tags)},{geometry}]\n')
    (destination / f'{name.upper()}.txt').write_text((path / 'LICENSE').read_text())


def tabler_icons(path):
    package(path, '@tabler/icons', '3.64.0')
    nodes = json.loads((path / 'tabler-nodes-outline.json').read_text())
    for slug, record in json.loads((path / 'icons.json').read_text()).items():
        yield slug, [record.get('category') or '', *record['tags']], nodes[slug]


def material_icons(path):
    package(path, '@mdi/svg', '7.4.47')
    for record in json.loads((path / 'meta.json').read_text()):
        if record['deprecated']:
            continue
        slug = record['name']
        svg = ElementTree.parse(path / f'svg/{slug}.svg').getroot()
        assert len(svg) == 1 and svg[0].tag == '{http://www.w3.org/2000/svg}path'
        yield slug, record['tags'] + record['aliases'], svg[0].attrib['d']


if __name__ == '__main__':
    tabler, material = map(Path, sys.argv[1:])
    save('tabler', tabler, tabler_icons(tabler))
    save('mdi', material, material_icons(material))
