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
