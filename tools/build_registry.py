"""S15-B1 batch2c: read-only identity report, never creates permanent IDs.

Candidate edges are undirected; decisions override an edge, not entire
connected components. No transitive inference or merge is performed.
R0.5 confirmed 第 3 種依據（獨立證據）本批未實作；T09、T10 只驗證不會自動升級。
"""
import json
import hashlib
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from registry_sources import norm
from registry_schema import validate
import re
from registry_inventory import fingerprint, apply_review_controls
from registry_reports import augment, write_reports


def pair(a, b):
    return tuple(sorted((a, b)))


HELD_SCOPE = {
    'owner-2026-12-08-f1-held-provisional-review':
    'ed19fb876efc7c735e838fa33f21b71e65aabbc58c9311036170593e5db2de46'
}


def held_scope_hashes(decisions):
    """Return (object count, aggregate hash), retaining duplicate triples."""
    groups = defaultdict(list)
    counts = Counter()
    for decision in decisions:
        if decision['id'] in HELD_SCOPE:
            counts[decision['id']] += 1
            groups[decision['id']].extend(
                [r['a'], r['b'], r['relation']] for r in decision['relations'])
    return {key: (counts[key], hashlib.sha256(json.dumps(sorted(triples), ensure_ascii=False,
                sort_keys=True, separators=(',', ':')).encode('utf-8')).hexdigest())
            for key, triples in groups.items()}


def decision_invalid(rows, decision, relation, placeholder_keys=(), scope_hashes=None):
    """One fail-closed predicate shared by E4 and edge formation."""
    index = {r['source_key']: r for r in rows}
    counts = Counter(r['source_key'] for r in rows)
    a, b = relation['a'], relation['b']
    invalid = []
    decision_id = decision['id']
    if decision_id in HELD_SCOPE:
        object_count, actual_scope = (scope_hashes or {}).get(decision_id, (0, None))
        if object_count != 1 or actual_scope != HELD_SCOPE[decision_id]:
            # A missing aggregate context cannot grant held authorization.
            invalid.append(('held_scope_mismatch', decision_id,
                            HELD_SCOPE[decision_id], str(actual_scope)))
    for label, key in (('a', a), ('b', b)):
        row = index.get(key, {})
        expected = relation.get('fingerprints', {}).get(label)
        actual = row.get('content_fingerprint')
        if key in placeholder_keys:
            invalid.append(('placeholder_decision_conflict', key, '', ''))
        reason = None
        if counts[key] != 1:
            reason = 'missing_or_duplicate_source'
        elif expected is not None and (not re.fullmatch('[0-9a-f]{64}', str(expected)) or expected != actual):
            reason = 'fingerprint_mismatch'
        elif row.get('key_kind') == 'name_provisional':
            if (decision_id not in HELD_SCOPE or label != 'b' or not key.startswith('gameinfo:name:')
                    or not all(isinstance(decision.get(k), str) and decision[k].strip()
                               for k in ('date', 'decided_by', 'origin'))
                    or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', decision.get('date', ''))
                    or not any(str(v).strip() for v in decision.get('evidence', []))):
                reason = 'provisional_decision_source'
            elif not expected or expected != actual:
                reason = 'missing_or_invalid_fingerprint'
        if reason:
            invalid.append((reason, key, str(expected), str(actual)))
    if a == b or (a in index and b in index and index[a].get('type', 'it') != index[b].get('type', 'it')):
        invalid.append(('cross_type_or_self_decision', a, b, ''))
    return invalid


def build_edges(rows, decisions, placeholder_keys=(), scope_hashes=None):
    if scope_hashes is None:
        scope_hashes = held_scope_hashes(decisions)
    keys = {r['source_key'] for r in rows}
    index = {r['source_key']: r for r in rows}
    reasons = defaultdict(set)
    evidence = defaultdict(list)
    for row in rows:
        a = row['source_key']
        for candidate in row['candidates']:
            b = candidate['source_key']
            if (row.get('id_eligibility')=='excluded_placeholder' or index.get(b,{}).get('id_eligibility')=='excluded_placeholder'): continue
            if b in keys and a != b and row.get('type', 'it') == index[b].get('type', 'it'):
                reasons[pair(a, b)].update(candidate['reasons'])
    for decision in decisions:
        for relation in decision['relations']:
            a, b = relation['a'], relation['b']
            if index.get(a,{}).get('id_eligibility')=='excluded_placeholder' or index.get(b,{}).get('id_eligibility')=='excluded_placeholder': continue
            if a not in keys or b not in keys or a == b:
                # Invalid endpoints are reported by check_errors.
                continue
            if decision_invalid(rows, decision, relation, placeholder_keys, scope_hashes):
                continue
            key = pair(a, b)
            reasons[key].add('decision')
            evidence[key].append((decision['id'], relation['relation'],
                                  any(s.strip() for s in decision['evidence'])))
    result = []
    for (a, b), why in sorted(reasons.items()):
        records = evidence[(a, b)]
        # Explicit negative decisions take precedence, including conflicting
        # positive decisions. Conflicts are also reported as E4.
        if any(rel == 'different' for _, rel, _ in records):
            status = 'rejected'
        elif any(rel == 'same' and has_evidence for _, rel, has_evidence in records):
            status = 'confirmed'
        else:
            status = 'candidate'
        result.append(dict(a=a, b=b, status=status, reasons=sorted(why),
                           decision_ids=sorted({d for d, _, _ in records})))
    return result


def external_keys(row):
    """Only direct catalog record keys are authoritative external identifiers.

    gameinfo oid, zhnames e|/p| and pins oid are legacy cross references;
    they remain candidate edges, never authoritative identifiers. gamestats
    also remains a separate observation until its identity is approved.
    catalog is an optional shared namespace; equip/props are typed namespaces.
    """
    kind, _, ident = row['source_key'].partition(':')
    if kind in ('equip', 'props') and ident in {str(x) for x in row['external_id']}:
        return {(kind, ident), ('catalog', ident)}
    # A non-catalog entity is bound by its exact source key, never by its name.
    if row.get('record_class') == 'entity_source':
        return {('source', row['source_key'])}
    return set()


def alias_matches(alias, row):
    if alias['type'] != row.get('type', 'it'):
        return False
    if norm(alias['name']) != norm(row['name']):
        return False
    # A scope must be positively supplied, never inferred from a name.
    return all(alias[field] == row.get('source_kind' if field == 'source' else field)
               for field in ('source', 'locale', 'floor', 'context') if field in alias)


def specificity(alias):
    return ('context' in alias, 'floor' in alias,
            int('source' in alias) + int('locale' in alias))


def resolve(row, ids, aliases, name_peers):
    active = {r['id']: r for r in ids if r['status'] == 'active'}
    kind = row.get('type', 'it')
    active = {k: v for k, v in active.items() if k.split(':', 1)[0] == kind}

    def result(matches, method):
        matches = sorted(set(matches))
        state = ('ambiguous' if len(matches) > 1 else
                 'resolved' if len(matches) == 1 else 'unresolved')
        return dict(status=state, method=method, target=matches[0] if state == 'resolved' else None,
                    id_candidates=matches, source_candidates=sorted(name_peers))

    ext = external_keys(row)
    matches = [k for k, v in active.items() if any(
        (e['kind'], e['id']) in ext for e in v.get('external', []))]
    if matches:
        return result(matches, 'external')
    by_name = [k for k, v in active.items() if norm(v['name']) == norm(row['name'])]
    applicable = [a for a in aliases if alias_matches(a, row) and a['target'] in active]
    if applicable:
        best = max(map(specificity, applicable))
        targets = {a['target'] for a in applicable if specificity(a) == best}
        # An unscoped alias must not hide a known collision.
        if best == (False, False, 0) and len(by_name) > 1:
            return result(targets | set(by_name), 'alias')
        return result(targets, 'alias')
    return result(by_name, 'name')


def check_errors(rows, ids, aliases, decisions, sources, scope_hashes=None):
    """Check identity references and decision consistency without changing inputs."""
    if scope_hashes is None:
        scope_hashes = held_scope_hashes(decisions)
    errors = set()

    def error(code, reason, *refs):
        errors.add((code, reason, tuple(str(ref) for ref in refs)))

    counts = Counter(r['source_key'] for r in rows)
    for key, n in counts.items():
        if n > 1:
            error('E9', 'duplicate_source_key', key)
    row_index = {r['source_key']: r for r in rows}
    for row in rows:
        for candidate in row['candidates']:
            target = row_index.get(candidate['source_key'])
            if target is None:
                error('E9', 'missing_candidate_source', row['source_key'], candidate['source_key'])
            elif row.get('type', 'it') != target.get('type', 'it'):
                error('E4', 'cross_type_candidate', row['source_key'], candidate['source_key'])

    identities = {r['id']: r for r in ids}
    names = defaultdict(set)
    for r in ids:
        if r['status'] == 'active':
            names[(r['id'].split(':', 1)[0], norm(r['name']))].add(r['id'])

    def check_target(target, origin):
        if target not in identities:
            error('E4', 'missing_target', origin, target)
        elif identities[target]['status'] in ('split', 'retired'):
            error('E8', 'inactive_target', origin, target)

    scopes = defaultdict(set)
    for alias in aliases:
        name = (alias['type'], norm(alias['name']))
        scope = tuple(alias.get(field) for field in ('source', 'locale', 'floor', 'context'))
        label = json.dumps([*name, *scope], ensure_ascii=False)
        check_target(alias['target'], label)
        scopes[(*name, *scope)].add(alias['target'])
        if not any(value is not None for value in scope) and len(names[name]) > 1:
            error('E4', 'unscoped_ambiguous_alias', label, *sorted(names[name]))
    for scope, targets in scopes.items():
        if len(targets) > 1:
            error('E4', 'conflicting_alias_scope', json.dumps(scope, ensure_ascii=False), *sorted(targets))

    for r in ids:
        if r['status'] == 'merged':
            target = r['merged_into']
            check_target(target, r['id'])
            # Every chain or cycle has a merged -> merged edge, including self-loops.
            if identities.get(target, {}).get('status') == 'merged':
                error('E4', 'merged_chain_or_cycle', r['id'], target)

    for source in sources:
        if source['kind'] == 'news' and 'effective_status' not in source:
            error('E4', 'missing_effective_status', source['sid'])

    keys = {r['source_key'] for r in rows}
    relations = defaultdict(set)
    for decision in decisions:
        for relation in decision['relations']:
            a, b = relation['a'], relation['b']
            for reason, key, expected, actual in decision_invalid(rows, decision, relation, scope_hashes=scope_hashes):
                if reason == 'held_scope_mismatch':
                    error('E4', reason, decision['id'], 'expected='+expected, 'actual='+actual)
                else:
                    error('E4', reason, decision['id'], key, 'expected='+expected, 'actual='+actual)
            if a in row_index and b in row_index and row_index[a].get('type', 'it') != row_index[b].get('type', 'it'):
                error('E4', 'cross_type_decision', decision['id'], a, b)
            for key in sorted({a, b} - keys):
                error('E4', 'missing_decision_source', decision['id'], key)
            relations[pair(a, b)].add(relation['relation'])
    for (a, b), kinds in relations.items():
        if {'same', 'different'} <= kinds:
            error('E4', 'conflicting_decisions', a, b)

    return [dict(code=code, reason=reason, refs=list(refs))
            for code, reason, refs in sorted(errors)]


def contested_names(records, rows, edges):
    """A display name alone must not pick between different identities.

    An observation resolved only by name becomes ambiguous when a linked,
    non-rejected entity source has another identity. A confirmed link to the
    chosen identity keeps the result.
    """
    index = {r['source_key']: r for r in rows}
    targets = {r['source_key']: r['target'] for r in records if r['target']
               and index[r['source_key']].get('record_class', 'entity_source') == 'entity_source'}
    linked = defaultdict(set)
    confirmed = defaultdict(set)
    for edge in edges:
        if edge['status'] == 'rejected':
            continue
        for a, b in ((edge['a'], edge['b']), (edge['b'], edge['a'])):
            if b in targets:
                linked[a].add(targets[b])
                if edge['status'] == 'confirmed':
                    confirmed[a].add(targets[b])
    for record in records:
        key = record['source_key']
        if (index[key].get('record_class', 'entity_source') == 'entity_source'
                or record['status'] != 'resolved' or record['method'] != 'name'
                or confirmed[key] == {record['target']}):
            continue
        found = linked[key] | {record['target']}
        if len(found) > 1:
            record.update(status='ambiguous', target=None, id_candidates=sorted(found))


def binding_errors(rows, ids):
    """Full-inventory check: every active source binding points at one existing row.

    Moving or renaming a source changes its key, so the binding must follow.
    Not part of build_report, which is also run on isolated subsets of rows.
    """
    keys = {r['source_key'] for r in rows}
    bound = defaultdict(set)
    for r in ids:
        for e in r.get('external', []):
            if r['status'] == 'active' and e['kind'] == 'source':
                bound[e['id']].add(r['id'])
    result = []
    for key, targets in sorted(bound.items()):
        if key not in keys:
            result.append(dict(code='E9', reason='missing_bound_source', refs=[key, *sorted(targets)]))
        if len(targets) > 1:
            result.append(dict(code='E4', reason='conflicting_source_binding', refs=[key, *sorted(targets)]))
    return result


def build_report(rows, ids, aliases, decisions, sources=(), policy=None, review_controls=None):
    rows=[dict(r) for r in rows]
    source_kinds = defaultdict(set)
    for source in sources:
        source_kinds[source['ref']].add(source['kind'])
    scope_hashes = held_scope_hashes(decisions)
    errors = check_errors(rows, ids, aliases, decisions, sources, scope_hashes)
    unapproved = sorted(k for k, v in (policy or {}).items() if v['status'] == 'unapproved')
    edges = build_edges(rows, decisions, scope_hashes=scope_hashes)
    name_index = defaultdict(set)
    peers = defaultdict(set)
    for row in rows:
        name_index[(row.get('type', 'it'), norm(row['name']))].add(row['source_key'])
    for edge in edges:
        if 'name_match' in edge['reasons']:
            peers[edge['a']].add(edge['b'])
            peers[edge['b']].add(edge['a'])
    records = []
    for row in sorted(rows, key=lambda r: r['source_key']):
        key = row['source_key']
        same_name = (name_index[(row.get('type', 'it'), norm(row['name']))] | peers[key]) - {key}
        kinds = source_kinds[row['source_file']]
        scoped_row = dict(row, source_kind=row.get('source_kind', next(iter(kinds)) if len(kinds) == 1 else None))
        records.append(dict(source_key=key, source_file=row['source_file'],
                            name=row['name'], **resolve(scoped_row, ids, aliases, same_name)))
    contested_names(records, rows, edges)
    placeholder_keys = set()
    if review_controls is not None:
        errors.extend(apply_review_controls(rows,review_controls,records,edges))
        placeholder_keys = {r['source_key'] for r in rows
                            if r.get('id_eligibility') == 'excluded_placeholder'}
        for decision in decisions:
            for relation in decision['relations']:
                for reason, key, _, _ in decision_invalid(rows, decision, relation, placeholder_keys, scope_hashes):
                    if reason == 'placeholder_decision_conflict':
                        errors.append(dict(code='E4', reason=reason,
                            refs=[decision['id'], relation['a'], relation['b'], key]))
        edges=build_edges(rows,decisions,placeholder_keys,scope_hashes)

    rc = Counter(r['status'] for r in records)
    ec = Counter(e['status'] for e in edges)
    report = dict(summary=dict(resolution={k: rc[k] for k in ('resolved', 'ambiguous', 'unresolved')},
                             relations={k: ec[k] for k in ('candidate', 'confirmed', 'rejected')}),
                records=records, relations=edges, errors=errors,
                unapproved_fields=unapproved, adopted_values={})
    confirmed = {pair(e['a'], e['b']): set(e['decision_ids'])
                 for e in edges if e['status'] == 'confirmed'}
    report['manual_pair_evidence'] = [dict(decision_id=d['id'], a=r['a'], b=r['b'],
        fingerprints=r.get('fingerprints', {}), evidence=d['evidence'])
        for d in decisions for r in d['relations']
        if not decision_invalid(rows, d, r, placeholder_keys, scope_hashes) and r['relation']=='same' and d.get('evidence')
        and d['id'] in confirmed.get(pair(r['a'], r['b']), set())]
    return augment(report, rows, ids, edges)


def main():
    # Regenerate inventory from the current inputs; never trust a stale build file.
    subprocess.run([sys.executable, '-I', str(ROOT / 'tools/registry_sources.py')],
                   check=True, capture_output=True, encoding='utf-8')
    rows = json.loads((ROOT / 'build/registry_sources.json').read_text(encoding='utf-8'))
    data = {}
    for kind in ('ids', 'aliases', 'decisions', 'sources', 'policy'):
        data[kind] = json.loads((ROOT / 'registry' / (kind + '.json')).read_text(encoding='utf-8'))
        validate(kind, data[kind])
    data['review_controls']=json.loads((ROOT/'registry/review_controls.json').read_text(encoding='utf-8'))
    report = build_report(rows, **data)
    report['errors'].extend(binding_errors(rows, data['ids']))
    def optional(name, default):
        p = ROOT / 'build' / name
        return json.loads(p.read_text(encoding='utf-8')) if p.exists() else default
    references = optional('registry_references.json', [])
    coverage = optional('registry_source_coverage.json', None)
    duplicates = optional('registry_zhnames_duplicates.json', [])
    augment(report, rows, data['ids'], report['relations'], references, coverage, duplicates)
    write_reports(ROOT, report, rows, data['ids'], coverage)
    print('registry_identity: ' + ' '.join(f'{k}={v}' for counts in report['summary'].values()
                                          for k, v in counts.items() if isinstance(v, int)) + f" errors={len(report['errors'])}")
    return 1 if report['errors'] else 0


if __name__ == '__main__':
    sys.exit(main())
