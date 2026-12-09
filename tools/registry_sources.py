"""S15-B2 read-only full-kind source inventory (no identity decisions).
Legacy e|N -> equip:N, p|N -> props:N; i|name can refer to ITEMS:name
or SAO23_ITEMS:name (retain both if present). g|name is a name lookup,
not an external ID. Old positional keys appear only in the migration report.
All six kinds are inventoried; recipe and icon references remain references.
"""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


import sys
sys.path.insert(0, str(ROOT / 'tools'))
from registry_inventory import inventory, norm, coverage_bundle, write_json, apply_review_controls
from registry_schema import validate


def main():
    loaded = json.loads(subprocess.run(['node', str(ROOT / 'tools/check_refs_load.js'), str(ROOT)],
                                       check=True, capture_output=True, encoding='utf-8').stdout)
    if loaded['errors']:
        raise ValueError(loaded['errors'])
    pins = json.loads((ROOT / 'registry/pins.json').read_text(encoding='utf-8'))
    bundle = coverage_bundle(loaded, pins, ROOT)
    rows = bundle['records']
    try:
        controls=json.loads((ROOT/'registry/review_controls.json').read_text(encoding='utf-8'))
        validate('review_controls',controls)
    except Exception as exc:
        raise ValueError('E4 required review_controls unavailable or invalid: '+str(exc)) from exc
    control_errors=apply_review_controls(rows,controls)
    if control_errors:raise ValueError('E4 '+json.dumps(control_errors,ensure_ascii=False))
    bundle['coverage']['identity_controls']=controls
    excluded={r['source_key'] for r in rows if r.get('id_eligibility')=='excluded_placeholder'}
    for ref in bundle['references']:
        exact=['ITEMS:'+v[2:] for v in ref.get('legacy_targets',[]) if v.startswith('I:')]
        matches=sorted(excluded.intersection(exact))
        if matches:ref['identity_destination']=dict(status='excluded_placeholder',source_keys=matches)


    for filename, content in [('registry_source_coverage.json', bundle['coverage']),
                              ('registry_source_key_migrations.json', bundle['key_migrations']),
                              ('registry_references.json', bundle['references']),
                              ('registry_zhnames_duplicates.json', bundle['zhnames_duplicate_registrations']),
                              ('registry_unresolved_references.json', bundle['unresolved_references'])]:
        write_json(ROOT / 'build' / filename, content)
    target = ROOT / 'build/registry_sources.json'
    target.parent.mkdir(exist_ok=True)
    with target.open('w', encoding='utf-8', newline='\n') as f:
        json.dump(rows, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print(f'registry_sources: {len(rows)} source records')


if __name__ == '__main__':
    main()
