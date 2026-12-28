"""S15-B2 fixtures; --probe CASE runs an isolated gate or identity mutant."""
import copy
import atexit
import hashlib
import os
import shutil
from types import MappingProxyType
import json
import re
import subprocess
import sys
import tempfile
import unittest
from collections import Counter,defaultdict
from pathlib import Path
from unittest.mock import patch

# Windows isolated mode ignores PYTHONIOENCODING; preserve probe text as UTF-8.
for stream in (sys.stdout,sys.stderr):
    if hasattr(stream,'reconfigure'): stream.reconfigure(encoding='utf-8')

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import build_registry as module
import registry_inventory as inv
from registry_reports import audit_fixture,id_candidates


_REGISTRY_FIXTURE = None
_REGISTRY_FIXTURE_TEMP = None
_REGISTRY_FIXTURE_FAILURE = None


def _fixture_event(stage, **details):
    print('M3_FIXTURE '+json.dumps(dict(stage=stage,**details),ensure_ascii=False),flush=True)


def _cleanup_fixture_temp(temporary):
    path=Path(temporary.name)
    # The successful fixture is read-only; restore permissions only in our temp tree.
    if path.exists():
        for directory,dirs,files in os.walk(path):
            os.chmod(directory,0o700)
            for name in files:
                file=Path(directory)/name
                if not file.is_symlink():os.chmod(file,0o600)
    temporary.cleanup()
    _fixture_event('cleanup',path=str(path),exists=path.exists())


def _cleanup_registry_fixture():
    global _REGISTRY_FIXTURE,_REGISTRY_FIXTURE_TEMP
    temporary=_REGISTRY_FIXTURE_TEMP
    _REGISTRY_FIXTURE=None;_REGISTRY_FIXTURE_TEMP=None
    if temporary is not None:_cleanup_fixture_temp(temporary)


atexit.register(_cleanup_registry_fixture)


def copy_registry_inputs(snapshot):
    """Copy only tracked inputs, preserving committed build files."""
    # Copy tracked inputs, including committed build files, but no ignored or
    # untracked artifacts (including deliberately poisoned checkout/build JSON).
    listing=subprocess.run(['git','ls-files','-z'],cwd=ROOT,capture_output=True,text=True)
    _fixture_event('inputs',command=listing.args,cwd=str(ROOT),stdout=listing.stdout,
                   stderr=listing.stderr,exit=listing.returncode)
    if listing.returncode:
        raise RuntimeError(f'fixture input listing failed exit={listing.returncode}\nstdout:\n{listing.stdout}\nstderr:\n{listing.stderr}')
    for name in listing.stdout.split('\0'):
        if not name:continue
        relative=Path(name)
        if relative.is_absolute() or '..' in relative.parts:
            raise RuntimeError('unsafe tracked fixture path: '+name)
        target=snapshot/relative;target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(ROOT/relative,target,follow_symlinks=False)


def registry_build_fixture():
    """One process-owned, fresh production build; never read checkout build outputs."""
    global _REGISTRY_FIXTURE,_REGISTRY_FIXTURE_TEMP,_REGISTRY_FIXTURE_FAILURE
    if _REGISTRY_FIXTURE_FAILURE is not None:
        raise RuntimeError(_REGISTRY_FIXTURE_FAILURE)
    if _REGISTRY_FIXTURE is not None:return _REGISTRY_FIXTURE
    temporary=tempfile.TemporaryDirectory(prefix='registry-test-fixture-')
    snapshot=Path(temporary.name)/'repo'
    _fixture_event('create',path=temporary.name,source=str(ROOT))
    try:
        copy_registry_inputs(snapshot)
        command=[sys.executable,'-I',str(snapshot/'tools/build_registry.py')]
        completed=subprocess.run(command,cwd=snapshot,capture_output=True,text=True,encoding='utf-8')
        _fixture_event('build',command=command,cwd=str(snapshot),stdout=completed.stdout,
                       stderr=completed.stderr,exit=completed.returncode)
        if completed.returncode:
            raise RuntimeError(f'fixture production build failed exit={completed.returncode}\ncommand: {command!r}\nstdout:\n{completed.stdout}\nstderr:\n{completed.stderr}')
        # Cached files are immutable. Callers deserialize fresh objects for mutation tests.
        for directory,dirs,files in os.walk(snapshot,topdown=False):
            for name in files:
                file=Path(directory)/name
                if not file.is_symlink():os.chmod(file,0o444)
            os.chmod(directory,0o555)
        artifacts={p.name:dict(mode=oct(p.stat().st_mode & 0o777),
                   sha256=hashlib.sha256(p.read_bytes()).hexdigest())
                   for p in sorted((snapshot/'build').iterdir()) if p.is_file()}
        assert all(p['mode']=='0o444' for p in artifacts.values())
        _fixture_event('ready',path=str(snapshot),artifacts=artifacts)
        _REGISTRY_FIXTURE_TEMP=temporary
        _REGISTRY_FIXTURE=MappingProxyType(dict(root=snapshot,result=completed))
        return _REGISTRY_FIXTURE
    except BaseException as exc:
        _REGISTRY_FIXTURE_FAILURE=str(exc)
        _cleanup_fixture_temp(temporary)
        raise


def registry_fixture_file(name):
    return registry_build_fixture()['root']/'build'/name


def source(key,name='Shared',kind='it',**kw):
    row=dict(source_key=key,source_file=key.split(':')[0]+'.js',name=name,type=kind,candidates=[],external_id=[],record_class='entity_source')
    row.update(kw)
    return row


def frontend_eqx(data):
    """Independent oracle: execute the page's actual merge and filter in Node."""
    html=(ROOT/'src/index.html').read_text(encoding='utf-8')
    start=html.index('const ITEMS={...S1.ITEMS};')
    merge=html[start:html.index('\n//',start)]
    literal=re.search(r'const EQX_CATS=new Set\((\[[^\n]*?\])\)',html)[1]
    condition=re.search(r'if\(it.fr\|\|!EQX_CATS.has\(it.cat\)\)return;',html)[0]
    js='const fs=require("fs"),data=JSON.parse(fs.readFileSync(0,"utf8")),S1=data.SAO,S23=data.SAO23,window={SAO23_ITEMS:data.SAO23_ITEMS};'+merge+'const EQX_CATS=new Set('+literal+');let out=[];Object.keys(ITEMS).forEach(id=>{const it=ITEMS[id];'+condition+'out.push(id)});console.log(JSON.stringify(out.sort()));'
    p=subprocess.run(['node','-e',js],input=json.dumps(data).encode(),capture_output=True,check=True)
    return set(json.loads(p.stdout))


def decision(a,b,relation='same'):
    return dict(id='fixture',date='2026-12-07',decided_by='fixture',scope='fixture only',
                relations=[dict(a=a,b=b,relation=relation)],origin='fixture',evidence=['fixture'],limitations='fixture',history=[])


def identity(status='active'):
    return dict(id='it:fixture',name='fixture',created_at='2026-12-07',status=status,history=[])


def fixture_contract(mutation='fixture_good'):
    # Pins are independent of the inputs under test. Mutations enter BEFORE
    # inventory/build_report, so adapter mistakes cannot be hidden by hand rows.
    data={'SAO_EQUIP':[[1,'Shared','ring','s',10,None,'',{},101,''],
                        [2,'Shared','ring','s',10,None,'',{},202,'']]}
    refs=[dict(reference_key='shop-A',target='equip:1'),dict(reference_key='shop-B',target='equip:2')]
    if mutation=='fixture_icon_swap':
        data['SAO_EQUIP'][0][8],data['SAO_EQUIP'][1][8]=data['SAO_EQUIP'][1][8],data['SAO_EQUIP'][0][8]
    if mutation=='fixture_reference_swap': refs[0]['target'],refs[1]['target']=refs[1]['target'],refs[0]['target']
    rows=inv.inventory(data,{'pins':[]})
    report=module.build_report(rows,[],[],[decision('equip:1','equip:2','different')])
    assert not report['errors'] and len(report['records'])==2
    assert report['relations'][0]['status']=='rejected'
    assert report['summary']['resolution']['resolved']==0
    compiled={r['source_key']:r for r in report['records']}
    records=[dict(r,**compiled[r['source_key']]) for r in rows]
    actual=[dict(r,target=r['target'] if r['target'] in compiled else None) for r in refs]
    pins=dict(records={'equip:1':dict(icon=dict(atlas='equip.png',cell=101)),
                       'equip:2':dict(icon=dict(atlas='equip.png',cell=202))},
              references={'shop-A':'equip:1','shop-B':'equip:2'})
    return records,actual,pins


def probe(case):
    if case in ('coverage_bad','coverage_good','omitted_bad','omitted_good'):
        loaded=json.loads(subprocess.run(['node',str(ROOT/'tools/check_refs_load.js'),str(ROOT)],check=True,capture_output=True).stdout)
        pins=json.loads((ROOT/'registry/pins.json').read_text(encoding='utf-8'))
        if case=='coverage_bad': loaded['data']['SAO']['M'][0]['unregistered_fixture']=True
        try:
            if case=='omitted_bad':
                rows=inv.inventory(loaded['data'],pins)
                with patch.object(inv,'inventory',return_value=rows[:-1]): inv.coverage_bundle(loaded,pins,ROOT)
            else: inv.coverage_bundle(loaded,pins,ROOT)
            print('coverage complete, exit 0'); return 0
        except ValueError as e:
            print(str(e)); return 1
    if case in ('fixture_good','fixture_icon_swap','fixture_reference_swap'):
        records,refs,pins=fixture_contract(case)
        errors=audit_fixture(records,refs,pins)
        print(json.dumps(errors,sort_keys=True)); return int(bool(errors))
    rows=[source('site:a',source_kind='site'),source('equip:42',source_kind='catalog')]
    data=dict(ids=[],aliases=[],decisions=[],sources=[],policy=json.loads((ROOT/'registry/policy.json').read_text(encoding='utf-8')))
    if case in ('schema_bad','schema_good'): data['ids']=[dict(id='bad')] if case=='schema_bad' else [identity()]
    if case in ('E4_bad','E4_good','E8_bad','E8_good'):
        data['aliases']=[dict(name='Shared',type='it',target='it:fixture',date='2026-12-07',reason='fixture',evidence='fixture')]
        if case!='E4_bad': data['ids']=[identity('retired' if case=='E8_bad' else 'active')]
    if case=='duplicate_bad': rows.append(copy.deepcopy(rows[0]))
    if case=='provisional_bad':
        rows[0]['key_kind']='name_provisional'; data['decisions']=[decision('site:a','equip:42')]
    if case in ('candidate','W12'):
        rows[0]['candidates']=[dict(source_key='equip:42',reasons=['name_match'])]
    if case in ('pending','W5'): rows.append(source('site:b',source_kind='site'))
    if case=='W7': rows[1]['name']='Shareds'
    if case=='question14': rows[1]['name_basis']='catalog_fr'
    with tempfile.TemporaryDirectory() as temp:
        root=Path(temp); (root/'registry').mkdir(); (root/'build').mkdir()
        for kind,value in data.items(): (root/'registry'/f'{kind}.json').write_text(json.dumps(value),encoding='utf-8')
        inv.write_json(root/'build/registry_sources.json',rows)
        try:
            (root/'registry/review_controls.json').write_text(json.dumps(dict(schema_version=1,entries=[])))
            with patch.object(module,'ROOT',root),patch.object(module.subprocess,'run') as regenerate:
                if case=='tool_bad': regenerate.side_effect=subprocess.CalledProcessError(1,['fixture-loader'])
                result=module.main()
            report=json.loads((root/'build/registry_identity.json').read_text(encoding='utf-8'))
            if case=='question14':
                proposals=json.loads((root/'build/registry_id_candidates.json').read_text(encoding='utf-8'))['candidates']
                assert next(r for r in proposals if r['representative']=='equip:42')['reason']=='待第 14 題'
            assert report['unapproved_fields']
            print(json.dumps(dict(errors=report['errors'],summary=report['summary'],queues={k:len(report[k]) for k in ('W5','W7','W12')}),sort_keys=True))
            return result
        except Exception as e:
            print(type(e).__name__+': '+str(e)); return 1


OLD_W7_PAIR_HASH = 'caf52708ad845c0c07e1a782bd1cb6a86f8b73f16807407be5c190b805da6aa0'
SUPPRESSED_PAIR_HASH = 'fb0d2d8c363ae450a1e13a049a9313a2d5aa40164ce6861652885be83f910301'

# BASE historical W7 filtered by the approved placeholder keys, independently
# transcribed from the immutable BASE ledger. Never derive this from new E.
EXCLUDED_PLACEHOLDER_PAIR_HASH = '9b1ff31439b0b10f6e2087011d62949a178dac4f0493f5a7a91bda954a67004e'
PLACEHOLDER_PAIR_COUNTS = {'ITEMS:Pickaxe':346,'ITEMS:Ika Armour Set':37,'ITEMS:Unknown Logs':0}


# G2 item matching decided these six pairs; they left the W7 ledgers. The
# historical hashes stay immutable: current ledgers plus these pairs must match.
G2_DECIDED_LIVE = [dict(a="SAO23_ITEMS:Adoryll's Talons",b='props:2351'),dict(a='potions:Potion of Albal',b='props:1968')]
G2_DECIDED_SUPPRESSED = [dict(a='ITEMS:Nodachi '+'★'*n,b='equip:2619') for n in (3,4,5)]+[dict(a='ITEMS:Wolf Fur',b='props:2175')]


def w7_pairs(seq):
    return {tuple(sorted((r['a'],r['b']))) for r in seq}


def w7_pair_digest(seq):
    import hashlib
    return hashlib.sha256(json.dumps(sorted(sorted((r['a'],r['b'])) for r in seq),
                                    ensure_ascii=False,separators=(',',':')).encode()).hexdigest()


def assert_w7_placeholder_records(test,seq):
    for r in seq:
        test.assertIn(r['source_key'],PLACEHOLDER_PAIR_COUNTS)
        test.assertEqual(r['a'],r['source_key'])
        test.assertEqual(r['placeholder_control']['kind'],'placeholder')
        test.assertEqual(r['placeholder_control']['source_key'],r['source_key'])
        test.assertTrue(r['placeholder_control']['origin'])
        test.assertEqual(r['exclusion_reason'],'excluded_placeholder')
        test.assertIn('score',r);test.assertIn('matching_attributes',r);test.assertIn('old_threshold',r)


def assert_w7_not_verdict(test,report):
    for section,reason in [('W7_suppressed','suppression_reason'),('W7_excluded_placeholder','exclusion_reason')]:
        expected='low_discrimination' if section=='W7_suppressed' else 'excluded_placeholder'
        for r in report[section]:
            test.assertEqual(r['conclusion'],'not_reviewed');test.assertEqual(r[reason],expected)
            test.assertNotIn(r.get('status'),('confirmed','rejected','reviewed','closed'))
            test.assertFalse(r.get('relation'));test.assertFalse(r.get('reviewed',False))


def assert_placeholder_isolation(test,report,candidates):
    placeholders=set(PLACEHOLDER_PAIR_COUNTS)
    for section in ('W5','W7','W12'):
        test.assertFalse(any(placeholders.intersection((r['a'],r['b'])) for r in report[section]))
    for group in candidates['groups']:
        test.assertFalse(placeholders.intersection(m['source_key'] for m in group['members']))
    for row in candidates['source_destinations']:
        if row['source_key'] in placeholders:
            test.assertEqual(row['status'],'excluded_placeholder');test.assertIsNone(row['suggested_id'])


def assert_w7_accounting(test,old,new):
    V,S,E=(new[k] for k in ('W7','W7_suppressed','W7_excluded_placeholder'))
    v,s,e=map(w7_pairs,(V,S,E));h=v|s|e;l=s|e
    test.assertFalse(v&s);test.assertFalse(v&e);test.assertFalse(s&e)
    test.assertEqual((len(h),len(l),len(e),len(s),len(v)),(1849,1849,383,1466,0))
    test.assertEqual((len(V),len(S),len(E)),(len(v),len(s),len(e)))
    test.assertEqual(w7_pair_digest(V+S+E+G2_DECIDED_LIVE+G2_DECIDED_SUPPRESSED),OLD_W7_PAIR_HASH)
    test.assertEqual(w7_pair_digest(S+E+G2_DECIDED_SUPPRESSED),SUPPRESSED_PAIR_HASH)
    test.assertEqual(w7_pair_digest(E),EXCLUDED_PLACEHOLDER_PAIR_HASH)
    test.assertEqual(len(old['W7']),1466);test.assertEqual(w7_pairs(old['W7']),v|s)
    test.assertEqual(w7_pairs(old['W7_excluded_placeholder']),e)
    test.assertEqual(old['W7_excluded_placeholder'],E)
    test.assertEqual(len({r['a'] for r in S+E}),26)
    test.assertEqual(len({r['a'] for r in S}),24);test.assertEqual(len({r['a'] for r in E}),2)
    counts=Counter(r['source_key'] for r in E)
    test.assertEqual({k:counts[k] for k in PLACEHOLDER_PAIR_COUNTS},PLACEHOLDER_PAIR_COUNTS)
    test.assertEqual({r['source_key']:r['historical_pair_count'] for r in new['W7_placeholder_coverage']},PLACEHOLDER_PAIR_COUNTS)
    assert_w7_placeholder_records(test,E)
    test.assertEqual({(r['a'],r['b'],r['name_similarity']) for r in V},set())


class RegistryB2(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.loaded=json.loads(subprocess.run(['node',str(ROOT/'tools/check_refs_load.js'),str(ROOT)],check=True,capture_output=True).stdout)
        cls.data=cls.loaded['data']
        cls.pins=json.loads((ROOT/'registry/pins.json').read_text(encoding='utf-8'))

    def test_B4_W01_counts(self):
        """B4-W01-counts: historical H/L and current V/S/E, approved scheme B."""
        from registry_reports import queues
        rows=json.loads(registry_fixture_file('registry_sources.json').read_text())
        edges=json.loads(registry_fixture_file('registry_identity.json').read_text())['relations']
        old=queues(rows,edges,w7_noise_filter=False);new=queues(rows,edges,w7_noise_filter=True)
        assert_w7_accounting(self,old,new)
        candidates=json.loads(registry_fixture_file('registry_id_candidates.json').read_text())
        assert_placeholder_isolation(self,new,candidates)
        for mutation in ('missing_E','E_also_S','E_also_V'):
            mutant=copy.deepcopy(new)
            if mutation=='missing_E':mutant['W7_excluded_placeholder'].pop()
            elif mutation=='E_also_S':mutant['W7_suppressed'].append(copy.deepcopy(mutant['W7_excluded_placeholder'][0]))
            else:mutant['W7'].append(copy.deepcopy(mutant['W7_excluded_placeholder'][0]))
            with self.assertRaises(AssertionError) as caught:assert_w7_accounting(self,old,mutant)
            print('B4-W01 mutant',mutation,'caught:',str(caught.exception).splitlines()[0])
        mutant=copy.deepcopy(new);r=mutant['W7_excluded_placeholder'][0]
        r['a']=r['source_key']='ITEMS:Allium Flower'
        with self.assertRaises(AssertionError) as caught:assert_w7_placeholder_records(self,mutant['W7_excluded_placeholder'])
        print('B4-W01 mutant normal_source_in_E caught:',str(caught.exception).splitlines()[0])
        for section in ('W5','W7','W12','ID_candidates'):
            mutant=copy.deepcopy(new);proposals=copy.deepcopy(candidates)
            if section=='ID_candidates':
                proposals['groups'].append(dict(members=[dict(source_key='ITEMS:Pickaxe')],suggested_id='it:forbidden'))
            else:mutant[section].append(dict(a='ITEMS:Pickaxe',b='props:1'))
            with self.assertRaises(AssertionError):assert_placeholder_isolation(self,mutant,proposals)
            print('B4-W01 mutant placeholder_in_'+section,'caught')
        print('B4-W01 PASS: H1855=V2+S1470+E383; L1853=S1470+E383; all intersections empty; fixed hashes and unchanged E under threshold switch')

    def test_B4_W02_threshold(self):
        """B4-W02-threshold"""
        from registry_reports import queues
        rows=[source('site:a','Alpha',source_kind='site',attributes=dict(level=1,rarity='s')),source('equip:1','Omega',source_kind='catalog',attributes=dict(level=1,rarity='s'))]
        for score,n in ((0.81999996,0),(0.82,1),(0.82000001,1)):
            with patch('registry_reports.similar',return_value=score):self.assertEqual(len(queues(rows,[])['W7']),n)
            print('B4-W02 raw score',score,'retained',n)
        for stats,n in (({},0),([],0),({'a':0,'b':0},0),({'a':1,'b':None},0),({'a':True,'b':2},0),({'a':1},0),({'a':1,'b':2},1),({'a':'+1%','b':'+2/s'},1)):
            for r in rows:r['attributes']['stats']=stats
            with patch('registry_reports.similar',return_value=.1):self.assertEqual(len(queues(rows,[])['W7']),n,stats)
            print('B4-W02 stats',stats,'retained',n)
        rows[1]['attributes']['stats']={'a':1,'other':2}
        with patch('registry_reports.similar',return_value=.1):self.assertEqual(queues(rows,[])['W7'],[])
        # Python equality alone treats bool as int; both endpoints must be valid.
        for container in ('dict','list'):
            for boolean,number in ((True,1),(False,0)):
                numeric={'a':number,'b':2} if container=='dict' else [number,2]
                invalid={'a':boolean,'b':2} if container=='dict' else [boolean,2]
                self.assertEqual(numeric,invalid)  # Explicitly demonstrate the equality trap.
                for direction,left,right in (('numeric/bool',numeric,invalid),('bool/numeric',invalid,numeric)):
                    with self.subTest(M1=(container,boolean,direction)):
                        rows[0]['attributes']['stats']=left;rows[1]['attributes']['stats']=right
                        with patch('registry_reports.similar',return_value=.1):count=len(queues(rows,[])['W7'])
                        print('M1 low-score',container,repr(boolean),direction,'retained',count,'expected 0')
                        self.assertEqual(count,0)
                for row in rows:row['attributes']['stats']=copy.deepcopy(numeric)
                with patch('registry_reports.similar',return_value=.1):count=len(queues(rows,[])['W7'])
                print('M1 valid-both',container,numeric,'retained',count,'expected 1')
                self.assertEqual(count,1)

    def test_B4_W03_negative_exclusivity(self):
        """B4-W03-negative-exclusivity"""
        from registry_reports import queues
        rows=[source('site:a','Same',source_kind='site'),source('equip:1','Same',source_kind='catalog'),source('equip:2','Same',source_kind='catalog')]
        for status in ('candidate','confirmed'):
            e=[dict(a='site:a',b='equip:1',status=status,reasons=['name_match'],decision_ids=[])]
            q=queues(rows,e);self.assertEqual(q['W7'],[]);self.assertEqual(len(q['W12']),int(status=='candidate'))
        e=[dict(a='site:a',b='equip:1',status='rejected',reasons=['decision'],decision_ids=['negative'])]
        before=json.dumps(e,sort_keys=True);q=queues(rows,e);self.assertNotIn(('site:a','equip:1'),{(x['a'],x['b']) for x in q['W7']});self.assertEqual(json.dumps(e,sort_keys=True),before)
        pairset=lambda seq:{tuple(sorted((x['a'],x['b']))) for x in seq}
        self.assertFalse(pairset(q['W7'])&pairset(q['W12']))

    def test_B4_W04_suppression_not_verdict(self):
        """B4-W04-suppression-not-verdict: S and E are separate unreviewed ledgers."""
        report=json.loads(registry_fixture_file('registry_identity.json').read_text())
        self.assertEqual(report['G2'],'not_evaluated');self.assertTrue(report['W7_closed'])
        self.assertEqual(report['W7'],[])
        assert_w7_not_verdict(self,report)
        edges=w7_pairs(report['relations']);E=w7_pairs(report['W7_excluded_placeholder'])
        self.assertFalse(edges&E)
        self.assertEqual(Counter(e['status'] for e in report['relations']),{'candidate':2111,'confirmed':448,'rejected':451})  # D3/D4 2026-12-27: +20 IDs (D3 gaps); Training Dagger (2) icon row resolves (+1), 2 new pin records unresolved (+2 records); pins 2484/1448 add 8 candidate pairs, 1448 turns 2 candidates confirmed
        for verdict in ('rejected','reviewed','confirmed','closed'):
            mutant=copy.deepcopy(report);mutant['W7_excluded_placeholder'][0]['conclusion']=verdict
            with self.assertRaises(AssertionError):assert_w7_not_verdict(self,mutant)
            print('B4-W04 mutant E_'+verdict,'caught; E never counts as reviewed or a verdict')

    def test_B4_W05_absence_expiry(self):
        """B4-W05-absence-expiry; mechanism only, no production entries."""
        from registry_reports import queues
        self.assertFalse(any(e['kind']=='catalog_absence' for e in json.loads((ROOT/'registry/review_controls.json').read_text())['entries']))
        rows=[source('site:a','Same',source_kind='site',source_fingerprint='a'*64),source('equip:1','Same',source_kind='catalog',source_fingerprint='b'*64)]
        digest=inv.fingerprint([dict(source_key='equip:1',source_fingerprint='b'*64)])
        control=dict(kind='catalog_absence',source_key='site:a',source_fingerprint='a'*64,date='2026-12-08',decided_by='fixture',origin='isolated fixture',evidence=['fixture evidence'],reason='fixture only',catalog_scope=dict(collections=['equip'],scope='all_records'),catalog_snapshot_hash=digest,checked_source_keys=['equip:1'],conclusion='no_match_in_snapshot')
        for change in ('valid','add','delete','catalog_value','source_value','illegal_scope','positive'):
            current=copy.deepcopy(rows);entry=copy.deepcopy(control);edges=[]
            if change=='add':current.append(source('equip:2','Another',source_kind='catalog',source_fingerprint='c'*64))
            elif change=='delete':current.pop()
            elif change=='catalog_value':current[1]['source_fingerprint']='c'*64
            elif change=='source_value':current[0]['source_fingerprint']='c'*64
            elif change=='illegal_scope':entry['catalog_scope']['collections']=['all']
            elif change=='positive':edges=[dict(a='site:a',b='equip:1',status='candidate',reasons=[],decision_ids=[])]
            errors=inv.apply_review_controls(current,dict(schema_version=1,entries=[entry]),edges=edges)
            if change=='valid':self.assertEqual(errors,[]);self.assertEqual(queues(current,[])['W7'],[])
            else:self.assertTrue(any(e['code']=='E4' for e in errors),change);self.assertNotIn('catalog_absence',current[0])
            if change in ('catalog_value','source_value','illegal_scope'):self.assertEqual(len(queues(current,[])['W7']),1)
            print('B4-W05 mutant',change,'errors',[e['code'] for e in errors])

    def test_B2_zhnames_eight_groups_preserved_and_stable(self):
        original=self.data['SAO_ZHNAMES']['items']; groups=defaultdict(list)
        for r in original:
            if r.get('ids'): groups[tuple(sorted(set(r['ids'])))].append(r)
        duplicate=[v for v in groups.values() if len(v)>1]
        self.assertEqual((len(duplicate),sum(map(len,duplicate))),(8,16))
        for group in duplicate:
            keys=[inv.content_key('zhnames:items',r)[0] for r in group]
            self.assertEqual(len(set(keys)),len(group))
        for r in original:
            if not r.get('ids'): continue
            changed=copy.deepcopy(r); changed['ids'].reverse()
            for k in ('en','zh','fr'):
                if isinstance(changed.get(k),str): changed[k]='renamed arbitrary display text'
            self.assertEqual(inv.content_key('zhnames:items',r),inv.content_key('zhnames:items',changed))
        data=copy.deepcopy(self.data); data['SAO_ZHNAMES']['items'].reverse(); data['SAO_GAMEINFO']['items'].reverse()
        self.assertEqual({r['source_key'] for r in inv.inventory(self.data,self.pins)},
                         {r['source_key'] for r in inv.inventory(data,self.pins)})

    def test_B2_zhnames_states_and_exact_collision(self):
        base=dict(ids=['p|1'],src='shot',zh='Shared')
        variants=[base,dict(base,en=None),dict(base,en='Shared')]
        self.assertEqual(len({inv.content_key('zhnames:items',r)[0] for r in variants}),3)
        data=copy.deepcopy(self.data); data['SAO_ZHNAMES']['items'].append(copy.deepcopy(data['SAO_ZHNAMES']['items'][0]))
        with self.assertRaisesRegex(ValueError,'duplicate source key'): inv.inventory(data,self.pins)

    def test_B2_gameinfo_provisional_and_unrelated_changes(self):
        data=copy.deepcopy(self.data)
        for r in data['SAO_GAMEINFO']['items']:
            before=inv.content_key('gameinfo',r)
            r.update(desc='changed',lvl=999,obt=['changed'],note='changed')
            self.assertEqual(inv.content_key('gameinfo',r),before)
        migrations=[]; rows=inv.inventory(self.data,self.pins,migrations)
        provisional=[r for r in rows if r['source_file']=='gameinfo.js' and r['key_kind']=='name_provisional']
        self.assertEqual(len(provisional),44)
        self.assertIn('gameinfo:name:獵人紫水晶靴',{r['source_key'] for r in provisional})
        self.assertEqual(len(migrations),len(self.data['SAO_GAMEINFO']['items'])+len(self.data['SAO_ZHNAMES']['items']))
        self.assertEqual(len({r['old_key'] for r in migrations}),len(migrations))
        self.assertTrue(all(m['new_key'] in {r['source_key'] for r in rows} for m in migrations))
        changed=copy.deepcopy(self.data); changed['SAO_GAMEINFO']['items'][0]['en']='new exact name'
        after=[]; inv.inventory(changed,self.pins,after)
        self.assertNotEqual(next(m['new_key'] for m in migrations if m['old_key']=='gameinfo:0'),next(m['new_key'] for m in after if m['old_key']=='gameinfo:0'))
        changed['SAO_GAMEINFO']['items'][1]['en']='new exact name'
        with self.assertRaisesRegex(ValueError,'duplicate source key'): inv.inventory(changed,self.pins)

    def test_B2_types_and_NPC_keys(self):
        data=copy.deepcopy(self.data); rows=inv.inventory(data,self.pins)
        index={r['source_key']:r for r in rows}
        self.assertEqual({r['type'] for r in rows},set(inv.TYPES))
        self.assertTrue(all(r['type']==index[c['source_key']]['type'] for r in rows for c in r['candidates']))
        npc=[r for r in rows if r['source_file']=='npcs.js']
        counts=Counter((r['floor'],r['name']) for r in npc)
        groups=[n for n in counts.values() if n>1]
        self.assertEqual((len(groups),sum(groups)),(5,16))
        fixture={'SAO_NPCS':{'1':[['merchant','Same',1,2],['other','Same',1,3],['none','No position',None,None]]}}
        original=inv.inventory(fixture,{'pins':[]})
        fixture['SAO_NPCS']['1'][0][0]='changed role'
        self.assertEqual([r['source_key'] for r in original],[r['source_key'] for r in inv.inventory(fixture,{'pins':[]})])
        self.assertTrue(any('nopos' in r['source_key'] for r in original))
        fixture['SAO_NPCS']['1'].append(['another','Same',1,2])
        with self.assertRaisesRegex(ValueError,'duplicate source key'): inv.inventory(fixture,{'pins':[]})

    def test_B2_W7_W12_exclusive_catalog_reuse_and_rejection(self):
        a=source('site:a','Sylve Bond',source_kind='site')
        b=source('equip:1','Sylve Bonds',source_kind='catalog')
        other=source('site:other','Other',source_kind='site',candidates=[])
        other['candidates']=[dict(source_key=b['source_key'],reasons=['legacy_oid'])]
        r=module.build_report([a,b,other],[],[],[])
        self.assertEqual([(x['a'],x['b']) for x in r['W7']],[('site:a','equip:1')])
        a['candidates']=[dict(source_key=b['source_key'],reasons=['name_match'])]
        r=module.build_report([a,b,other],[],[],[])
        self.assertFalse({module.pair(x['a'],x['b']) for x in r['W7']} & {module.pair(x['a'],x['b']) for x in r['W12']})
        rejected=module.build_report([a,b,other],[],[],[decision('site:a','equip:1','different')])
        self.assertFalse(any(module.pair(x['a'],x['b'])==module.pair('site:a','equip:1') for x in rejected['W7']))
        self.assertTrue(all(r['W12'][i]['confidence']>=r['W12'][i+1]['confidence'] for i in range(len(r['W12'])-1)))

    def test_B2_W5_nearby_and_source_only_unit(self):
        rows=[source('n:a','One','np',floor=1,x=0,z=0),source('n:b','Unrelated','np',floor=1,x=3,z=4)]
        report=module.build_report(rows,[],[],[])
        self.assertEqual(report['W5'][0]['npc_distance'],5)
        self.assertEqual(report['W5'][0]['conclusion'],'pending')
        self.assertEqual(report['summary']['by_type']['np']['source_only'],2)
        self.assertEqual(report['summary']['by_type']['np']['relations']['candidate'],0)

    def test_B2_W7_property_evidence_never_confirms(self):
        rows=[source('site:a','Unrelated name',source_kind='site',attributes=dict(level=10,rarity='s')),
              source('equip:1','Another object',source_kind='catalog',attributes=dict(level=10,rarity='s'))]
        report=module.build_report(rows,[],[],[])
        from registry_reports import queues
        self.assertEqual(report['W7'],[])  # D3-A: the new policy excludes level+rarity alone.
        report=dict(report,**queues(rows,report['relations'],w7_noise_filter=False))  # Preserve the old assertion against the old policy.
        self.assertEqual(report['W7'][0]['matching_attributes'],['level','rarity'])
        self.assertEqual(report['W7'][0]['conclusion'],'pending')
        self.assertEqual(report['relations'],[])

    def test_B2_E9_missing_field_row_and_loader(self):
        loaded=copy.deepcopy(self.loaded); loaded['data']['SAO']['M'][0]['unregistered_fixture']=1
        with self.assertRaisesRegex(ValueError,'E9'): inv.coverage_bundle(loaded,self.pins,ROOT)
        rows=inv.inventory(self.data,self.pins)
        with patch.object(inv,'inventory',return_value=rows[:-1]):
            with self.assertRaisesRegex(ValueError,'E9 input row missing'): inv.coverage_bundle(self.loaded,self.pins,ROOT)
        loaded=copy.deepcopy(self.loaded); loaded['errors']=[dict(file='fixture',error='fixture')]
        with self.assertRaisesRegex(ValueError,'E9 loader'): inv.coverage_bundle(loaded,self.pins,ROOT)
        good=inv.coverage_bundle(self.loaded,self.pins,ROOT)
        self.assertEqual(len(good['zhnames_duplicate_registrations']),8)
        self.assertEqual(sum(len(v['records']) for v in good['zhnames_duplicate_registrations']),16)
        self.assertTrue(good['unresolved_references'])

    def test_B2_catalog_icon_columns(self):
        rows={r['source_key']:r for r in inv.inventory(self.data,self.pins)}
        for prefix,glob,col in [('equip','SAO_EQUIP',8),('props','SAO_PROPS',7)]:
            for raw in self.data[glob]:
                self.assertEqual(rows[f'{prefix}:{raw[0]}']['icon']['cell'],raw[col])

    def test_B2_id_candidates_never_share_unconfirmed_ID(self):
        rows=[source('site:a','Shared',name_basis='game_en'),source('site:b','Shared',name_basis='wiki'),
              source('equip:1','Official only',name_basis='catalog_fr')]
        proposals=id_candidates(rows,[dict(id='it:shared')],[])
        self.assertEqual(proposals[-1]['suggested_slug'],None)
        self.assertEqual(proposals[-1]['reason'],'待第 14 題')
        self.assertNotEqual(proposals[0]['suggested_id'],proposals[1]['suggested_id'])
        self.assertTrue(all(not r['collision_remaining'] for r in proposals))

    def test_B2_isolated_icon_and_reference_mutants_fail(self):
        for case,expected in [('fixture_good',0),('fixture_icon_swap',1),('fixture_reference_swap',1)]:
            p=subprocess.run([sys.executable,'-I',str(Path(__file__)),'--probe',case],capture_output=True)
            print('fixture',case,'exit',p.returncode,p.stdout.decode().strip())
            self.assertEqual(p.returncode,expected,p.stderr.decode(errors='replace'))

    def test_B2_CI_blocking_and_nonblocking_boundaries(self):
        bad=('schema_bad','E4_bad','E8_bad','duplicate_bad','provisional_bad','tool_bad','coverage_bad','omitted_bad')
        good=('schema_good','E4_good','E8_good','duplicate_good','tool_good','coverage_good','omitted_good','unresolved','candidate','source_only','pending','W5','W7','W12','question14')
        for case in bad+good:
            p=subprocess.run([sys.executable,'-I',str(Path(__file__)),'--probe',case],capture_output=True)
            print('CI probe',case,'exit',p.returncode,p.stdout.decode(errors='replace').strip())
            self.assertEqual(p.returncode,1 if case in bad else 0,p.stderr.decode(errors='replace'))

    def test_V031_candidate_classes_are_explicit(self):
        rows=[source('site:'+kind,record_class=kind,name_basis='game_en') for kind in
              ('entity_source','attribute_observation','icon_mapping','reference')]
        rows.append({k:v for k,v in source('site:unclassified').items() if k!='record_class'})
        rows.extend(dict(record_class=kind,reference_key='reference-without-source-key') for kind in
                    ('reference','attribute_observation','icon_mapping'))
        proposals=id_candidates(rows,[],[])
        self.assertEqual([r['source_key'] for r in proposals],['site:entity_source'])
        actual=inv.inventory(self.data,self.pins)
        index={r['source_key']:r for r in actual}
        self.assertTrue(all(index[p['source_key']]['record_class']=='entity_source' for p in id_candidates(actual,[],[])))

    def test_V031_meaningful_suffixes_before_short_numbers(self):
        rows=[source('site:a','Shared',name_basis='game_en',role='archer'),
              source('site:b','Shared',name_basis='game_en',role='mage')]
        proposals=id_candidates(rows,[],[])
        self.assertEqual([p['suggested_slug'] for p in proposals],['shared_archer','shared_mage'])
        self.assertTrue(all(p['numeric_discriminator'] is None for p in proposals))
        upgraded=[source('site:two','Nodachi Bow ★★',name_basis='game_en'),
                  source('site:three','Nodachi Bow ★★★',name_basis='game_en')]
        self.assertEqual([p['suggested_slug'] for p in id_candidates(upgraded,[],[])],['nodachi_bow_stars_2','nodachi_bow_stars_3'])
        rows=[source('site:'+str(i),'Shared',name_basis='game_en',role='merchant') for i in range(7)]
        ids=[dict(id='it:shared_1')]
        baseline={p['source_key']:p for p in id_candidates(rows,ids,[])}
        for reordered in (rows[::-1],rows[2:]+rows[:2]):
            self.assertEqual({p['source_key']:p for p in id_candidates(reordered,ids,[])},baseline)
        self.assertEqual(sorted(p['numeric_discriminator'] for p in baseline.values()),list(range(2,9)))
        self.assertTrue(all(not p['collision_remaining'] for p in baseline.values()))

    def test_V031_rejected_W5_and_existing_catalog_candidate_W7(self):
        rows=[source('npc:a','Same','np',floor=1,x=1,z=1),source('npc:b','Same','np',floor=1,x=2,z=1)]
        self.assertTrue(module.build_report(rows,[],[],[])['W5'])
        self.assertEqual(module.build_report(rows,[],[],[decision('npc:a','npc:b','different')])['W5'],[])
        a=source('site:a','Shared',source_kind='site',candidates=[dict(source_key='equip:1',reasons=['legacy_oid'])])
        cats=[source('equip:1','Shared',source_kind='catalog'),source('equip:2','Shareds',source_kind='catalog')]
        linked=module.build_report([a,*cats],[],[],[])
        self.assertFalse(any(r['a']=='site:a' for r in linked['W7']))
        self.assertEqual(len(linked['W12']),1)
        a['candidates']=[]
        self.assertTrue(module.build_report([a,*cats],[],[],[])['W7'])

    def test_V031_EQX_matches_actual_frontend_and_ITEMS_atlas(self):
        html=(ROOT/'src/index.html').read_text(encoding='utf-8')
        expected=frontend_eqx(self.data)
        rows=inv.inventory(self.data,self.pins,eqx_cats=inv.eqx_categories(ROOT))
        expected_keys={'ITEMS:'+k for k in self.data['SAO']['ITEMS'] if k in expected}
        expected_keys.update('SAO23_ITEMS:'+k for k in self.data['SAO23_ITEMS'] if k in expected)
        self.assertEqual({r['source_key'] for r in rows if r.get('eqx')},expected_keys)
        self.assertEqual({r['name'] for r in rows if r.get('eqx')},expected)
        self.assertTrue({'Occult Ring','Occult Amulet (2)'}<=expected)
        items=[r for r in rows if r['collection']=='SAO.ITEMS']
        self.assertEqual(len(items),len(self.data['SAO']['ITEMS']))
        for r in items:
            self.assertEqual(r['icon'],dict(atlas='items.png',cell=self.data['SAO']['ITEMS'][r['name']].get('ic')))
        self.assertIn('background-image:url(items.png)',html)
        fixture={'SAO':{'ITEMS':{'yes':dict(cat='ring'), 'empty-fr':dict(cat='gloves',fr=''),
                                'catalog':dict(cat='ring',fr='French'), 'not-equipment':dict(cat='food')}}}
        derived=inv.inventory(fixture,{'pins':[]})
        self.assertEqual({r['name'] for r in derived if r.get('eqx')},{'yes','empty-fr'})
        self.assertTrue(all(r['source_key'].startswith('ITEMS:') for r in derived))
        report=module.build_report(rows,[],[],[])
        self.assertEqual(set(report['eqx']['source_keys']),expected_keys)
        self.assertEqual(report['eqx']['count'],len(expected_keys))

    def test_V032_EQX_extra_and_final_merge_order(self):
        data={'SAO':{'ITEMS':{'shadow':dict(fr='French',cat='food'), 'unknown':dict(cat='ring')}},
              'SAO23_ITEMS':{'shadow':['French',None,None,'food'], 'extra-fr':[None,None,None,'ring'],
                             'extra-cat':[None,None,None,'food'], 'unchanged':[None,None,None,'ring']},
              'SAO23':{'extra':{'shadow':dict(fr=None,cat='ring'), 'extra-fr':dict(fr='French'),
                                'extra-cat':dict(cat='amulet')}, 'unknown':{'unknown':dict(cat='food')}}}
        expected=frontend_eqx(data)
        self.assertEqual(expected,{'shadow','extra-cat','unchanged'})
        rows=inv.inventory(data,{'pins':[]})
        self.assertEqual({r['source_key'] for r in rows if r.get('eqx')},
                         {'ITEMS:shadow','SAO23_ITEMS:shadow','SAO23_ITEMS:extra-cat','SAO23_ITEMS:unchanged'})
        self.assertEqual(len(rows),6)  # Raw sources remain separate despite a shared frontend key.

    def test_V032_EQX_unrecognized_frontend_is_E9(self):
        html=(ROOT/'src/index.html').read_text(encoding='utf-8')
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'src').mkdir()
            with self.assertRaisesRegex(ValueError,'E9'): inv.eqx_categories(root)
            for old,new in [('const EQX_CATS=new Set(', 'const OTHER=new Set('),
                            ('if(it.fr||!EQX_CATS.has(it.cat))return','if(it.fr)return'),
                            ('...(S23.extra[id]||{})',''),
                            ('const EQX_CATS=new Set([','const EQX_CATS=new Set([invalid,')]:
                with self.subTest(contract=old):
                    self.assertIn(old,html)
                    (root/'src/index.html').write_text(html.replace(old,new),encoding='utf-8')
                    with self.assertRaisesRegex(ValueError,'E9'): inv.eqx_categories(root)

    def test_V032_slug_requires_letters_in_body_before_disambiguation(self):
        rows=[source('fixture:'+str(i),name,kind='np',name_basis='wiki',role='merchant')
              for i,name in enumerate(('中文','中文 (2)','第 2 層 - 中文','123','___','中文 (2)',"考古學家 de l'Antre",'P3 - Craft 靴子 強盜','English Name'))]
        proposals=id_candidates(rows,[],[])
        for i in range(8):
            with self.subTest(name=rows[i]['name']):
                p=proposals[i]
                self.assertIsNone(p['suggested_slug']);self.assertIsNone(p['suggested_id'])
                self.assertIsNone(p['numeric_discriminator'])
                if '中文' in rows[i]['name']:
                    self.assertEqual(p['name_basis'],'game_zh')
                    self.assertEqual(p['reason'],'缺少遊戲英文／官網法文／wiki 名稱')
        self.assertEqual(proposals[-1]['suggested_id'],'np:english_name')
        translated=source('fixture:translated','中文 (2)',preferred_name='English Translation',name_basis='game_en')
        self.assertEqual(id_candidates([translated],[],[])[0]['suggested_slug'],'english_translation')
        annotated=source('fixture:annotation','What No One Will Touch（續）',kind='qu',name_basis='game_en')
        self.assertEqual(id_candidates([annotated],[],[])[0]['suggested_slug'],'what_no_one_will_touch')

    def test_V031_quest_NPC_count_uses_kind_and_scan_rule(self):
        self.assertTrue(inv.is_quest_npc_reference(dict(reference_kind='npc',reference_rule='npc_mainq',input_key='no keyword')))
        self.assertFalse(inv.is_quest_npc_reference(dict(reference_kind='item',reference_rule='npc_mainq',input_key='npc')))
        self.assertFalse(inv.is_quest_npc_reference(dict(reference_kind='npc',reference_rule='npc_recipe',input_key='npc quest')))
        import check_refs as old
        checker=old.Checker(str(ROOT),self.loaded);checker.vocab=old.w7_vocab(str(ROOT));checker.run(self.loaded['owner'])
        expected=sum(r['kind']=='npc' and r.get('sig') in ('SAO.QUESTS[].npc','SAO_MAINQ{}[].npc') for r in checker.res.rows)
        bundle=inv.coverage_bundle(self.loaded,self.pins,ROOT)
        actual=next(r for r in bundle['coverage']['scope'] if r['collection']=='quest NPC')['reference_inputs']
        self.assertEqual(actual,expected)


if __name__=='__main__':
    if len(sys.argv)>2 and sys.argv[1]=='--probe': sys.exit(probe(sys.argv[2]))
    unittest.main(verbosity=2)
