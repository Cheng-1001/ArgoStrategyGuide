"""B1-02 schema and uniqueness validation (requires jsonschema)."""
import json
from pathlib import Path
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1] / 'registry'


def validate(kind, data, root=ROOT):
    schema = json.loads((root / 'schema' / (kind + '.schema.json')).read_text(encoding='utf-8'))
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema).validate(data)
    key = {'ids': 'id', 'decisions': 'id', 'sources': 'sid'}.get(kind)
    if key:
        keys = [record[key] for record in data]
        if len(keys) != len(set(keys)):
            raise ValueError(f'duplicate {kind} {key}')

    if kind == 'review_controls':
        keys=[(r['kind'], r['source_key']) for r in data['entries']]
        if len(keys)!=len(set(keys)):
            raise ValueError('E4 duplicate effective review control')
        # An entry cannot simultaneously be a placeholder and deferred.
        eligibility=[r['source_key'] for r in data['entries'] if r['kind']!='catalog_absence']
        if len(eligibility)!=len(set(eligibility)):
            raise ValueError('E4 conflicting review controls')
