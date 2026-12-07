"""B1-01 read-only item source inventory (no identity decisions).
Legacy e|N -> equip:N, p|N -> props:N; i|name can refer to ITEMS:name
or SAO23_ITEMS:name (retain both if present). g|name is a name lookup,
not an external ID. Array indices are snapshot-local source keys, not IDs.
Only item collections are inventoried in this batch; other entity types later.
"""
import json
import subprocess
import unicodedata
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def norm(value):
    return ' '.join(unicodedata.normalize('NFKC', value).replace('’', "'").casefold().split())


def inventory(data, pins):
    rows = {}
    names = defaultdict(set)
    explicit = []

    def add(file, key, name, ids=(), extra_names=()):
        if key in rows:
            raise ValueError(f'duplicate source key: {key}')
        rows[key] = dict(source_file=file, source_key=key, external_id=list(ids),
                         name=name, candidates=[])
        for n in [name, *extra_names]:
            if isinstance(n, str) and norm(n):
                names[norm(n)].add(key)

    for prefix, glob in [('equip', 'SAO_EQUIP'), ('props', 'SAO_PROPS')]:
        for v in data[glob]:
            add(prefix + '.js', f'{prefix}:{v[0]}', v[1], [v[0]])
    for key, v in data['SAO']['ITEMS'].items():
        add('data.js', 'ITEMS:' + key, key, extra_names=[v.get('fr')])
    for key, v in data['SAO23_ITEMS'].items():
        add('data23.js', 'SAO23_ITEMS:' + key, key, extra_names=[v[0]])
    for key, v in data['SAO_GAMESTATS']['items'].items():
        src = 'gamestats:' + key
        add('gamestats.js', src, v.get('en') or key, [key])
        explicit.append((src, 'oid', key))
    for i, v in enumerate(data['SAO_GAMEINFO']['items']):
        src = f'gameinfo:{i}'
        add('gameinfo.js', src, v.get('en') or v.get('site'), v.get('oid') or [])
        explicit.extend((src, 'oid', str(k)) for k in v.get('oid') or [])
        if v.get('site'):
            explicit.append((src, 'i', v['site']))
    for i, v in enumerate(data['SAO_ZHNAMES']['items']):
        src = f'zhnames:items:{i}'
        ids = v.get('ids') or []
        add('zhnames.js', src, v['zh'], [k for k in ids if k.startswith(('e|', 'p|'))], [v.get('en'), v.get('fr')])
        explicit.extend((src, *k.split('|', 1)) for k in ids)
    for v in pins['pins']:
        src = 'pins:' + v['id']
        add('registry/pins.json', src, v['id'], [v['oid']] if 'oid' in v else [], v.get('names', []))
        if 'oid' in v:
            explicit.append((src, 'oid', str(v['oid'])))
    links = defaultdict(lambda: defaultdict(set))

    def link(a, b, reason):
        if a != b and b in rows:
            links[a][b].add(reason)
            links[b][a].add(reason)

    for keys in names.values():
        for a in keys:
            for b in keys:
                link(a, b, 'name_match')
    for a, kind, value in explicit:
        targets = {'e': ['equip:' + value], 'p': ['props:' + value],
                   'i': ['ITEMS:' + value, 'SAO23_ITEMS:' + value],
                   'oid': ['equip:' + value, 'props:' + value]}.get(kind, [])
        if kind == 'g':
            targets = names.get(norm(value), set())
        for b in targets:
            link(a, b, 'legacy_' + kind)
    for a, row in rows.items():
        row['candidates'] = [dict(source_key=b, status='candidate', reasons=sorted(reasons))
                             for b, reasons in sorted(links[a].items())]
    return [rows[k] for k in sorted(rows)]


def main():
    loaded = json.loads(subprocess.run(['node', str(ROOT / 'tools/check_refs_load.js'), str(ROOT)],
                                       check=True, capture_output=True, encoding='utf-8').stdout)
    if loaded['errors']:
        raise ValueError(loaded['errors'])
    pins = json.loads((ROOT / 'registry/pins.json').read_text(encoding='utf-8'))
    rows = inventory(loaded['data'], pins)
    target = ROOT / 'build/registry_sources.json'
    target.parent.mkdir(exist_ok=True)
    with target.open('w', encoding='utf-8', newline='\n') as f:
        json.dump(rows, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print(f'registry_sources: {len(rows)} source records')


if __name__ == '__main__':
    main()
