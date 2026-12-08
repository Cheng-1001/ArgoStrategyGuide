"""S15-B1 T01–T14 and additional isolated checks; no browser."""
import json
import subprocess
from collections import Counter
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from registry_schema import validate
from registry_sources import inventory
from build_registry import build_report, build_edges, pair
from jsonschema import ValidationError


# S15-B3 fixed expectations transcribed from owner-approved input SHA-256
# 968183f6c3a19ee7b64d45cdde445b6e9f54f4ca1be4068423a271b4e2f36dab.
# These literals never read external input or derive targets from registry files.
F1_DIRECT_EXPECTED = {'ITEMS:Allium Flower': 'it:allium_flower',
 'ITEMS:Amulet of the Nepenthes': 'it:amulet_of_the_nepenthes',
 'ITEMS:Ancestral Root': 'it:ancestral_root',
 "ITEMS:Archer's Scroll": 'it:archers_scroll',
 "ITEMS:Bandit's Dagger": 'it:bandits_dagger',
 'ITEMS:Birch Log': 'it:birch_log',
 'ITEMS:Boar Hide': 'it:boar_hide',
 'ITEMS:Boar Meat': 'it:boar_meat',
 'ITEMS:Bone Dust': 'it:bone_dust',
 'ITEMS:Bracelet of the Nepenthes': 'it:bracelet_of_the_nepenthes',
 'ITEMS:Bracelet of the Shark': 'it:bracelet_of_the_shark',
 'ITEMS:Christmas Mittens (2)': 'it:christmas_mittens_yellow',
 'ITEMS:Christmas Mittens (3)': 'it:christmas_mittens_red',
 'ITEMS:Colossus Pavise': 'it:colossus_pavise',
 'ITEMS:Copper Ingot': 'it:copper_ingot',
 'ITEMS:Corrupted Crystal': 'it:corrupted_crystal',
 'ITEMS:Corrupted Spore': 'it:corrupted_spore',
 'ITEMS:Crossbow of the Bandits': 'it:crossbow_of_the_bandits',
 'ITEMS:Cursed Cloth': 'it:cursed_cloth',
 'ITEMS:Cursed Hoof Shard': 'it:shard_of_the_cursed_hoof',
 'ITEMS:Dagger of Albal': 'it:dagger_of_albal',
 'ITEMS:Elite Amulet': 'it:elite_amulet',
 'ITEMS:Elite Bracelet': 'it:elite_bracelet',
 'ITEMS:Elite Carapace': 'it:elite_carapace',
 'ITEMS:Elite Gloves': 'it:elite_gloves',
 'ITEMS:Enchanted Metal Piece': 'it:enchanted_metal_piece',
 'ITEMS:Enchanted Twig': 'it:enchanted_twig',
 'ITEMS:Essence of Gorbel': 'it:essence_of_gorbel',
 'ITEMS:Fallen Artifact': 'it:artifact_of_the_fallens',
 'ITEMS:Fangs of Albal': 'it:fangs_of_albal',
 'ITEMS:Flower of a Nepenthes': 'it:flower_of_a_nepenthes',
 'ITEMS:Forgotten Shield': 'it:forgotten_shield',
 'ITEMS:Four-Armed Halberd': 'it:four_armed_halberd',
 "ITEMS:Fragment of the Bear's Soul": 'it:fragment_of_the_bears_soul',
 'ITEMS:Frost Dust': 'it:frost_dust',
 'ITEMS:Frozen Amulet': 'it:frozen_amulet',
 'ITEMS:Frozen Bracelet': 'it:frozen_bracelet',
 'ITEMS:Frozen Gloves': 'it:frozen_gloves',
 'ITEMS:Frozen Ring': 'it:frozen_ring',
 "ITEMS:Galiath's Axe": 'it:galiaths_axe',
 'ITEMS:Glacial Amulet': 'it:glacial_amulet',
 'ITEMS:Glacial Antenna': 'it:glacial_antenna',
 'ITEMS:Glacial Essence': 'it:glacial_essence',
 'ITEMS:Glacial Magic Shard': 'it:glacial_magic_shard',
 'ITEMS:Glacial Ring': 'it:glacial_ring',
 'ITEMS:Halberd of the Warden': 'it:halberd_of_the_warden',
 'ITEMS:Hammer of the Colossus': 'it:hammer_of_the_colossus',
 'ITEMS:Hard Glacial Hide': 'it:hard_glacial_hide',
 'ITEMS:Heart of Nymbrea': 'it:heart_of_nymbrea',
 "ITEMS:Hunter's Quiver": 'it:hunters_quiver',
 'ITEMS:Ika Shell': 'it:ika_carapace',
 'ITEMS:Iron Ore': 'it:iron_ore',
 'ITEMS:Iron Quiver': 'it:iron_quiver',
 'ITEMS:Leaf Fragments': 'it:leaf_fragments',
 'ITEMS:Leg of a Spider': 'it:leg_of_a_spider',
 'ITEMS:Lostvayne': 'it:lostvayne',
 "ITEMS:Mage's Scroll": 'it:mages_scroll',
 'ITEMS:Magic Mycelium': 'it:magic_mycelium',
 'ITEMS:Magic Staff of the Revenants': 'it:magic_staff_of_the_revenants',
 'ITEMS:Magic Staff of the Ruins': 'it:magic_staff_of_the_ruins',
 'ITEMS:Magic Wood Shard': 'it:magic_wood_shard',
 'ITEMS:Metal Soul Piece': 'it:metal_soul_piece',
 'ITEMS:Mountain Stag Hide': 'it:mountain_stag_hide',
 'ITEMS:Nodachi Bow ★★': 'it:nodachi_bow_stars_2',
 'ITEMS:Nodachi Bow ★★★': 'it:nodachi_bow_stars_3',
 'ITEMS:Nodachi Bow ★★★★': 'it:nodachi_bow_stars_4',
 'ITEMS:Nodachi Bow ★★★★★': 'it:nodachi_bow_stars_5',
 'ITEMS:Nodachi Staff': 'it:nodachi_staff',
 'ITEMS:Nodachi ★★': 'it:nodachi_stars_2',
 'ITEMS:Nodachi ★★★': 'it:nodachi_stars_3',
 'ITEMS:Nodachi ★★★★': 'it:nodachi_stars_4',
 'ITEMS:Nodachi ★★★★★': 'it:nodachi_stars_5',
 'ITEMS:Oak Log': 'it:oak_log',
 'ITEMS:Piece of Spectral Mane': 'it:piece_of_spectral_mane',
 'ITEMS:Putrefied Heart': 'it:putrefied_heart',
 'ITEMS:Reinforced Skeleton Bone': 'it:reinforced_skeleton_bone',
 'ITEMS:Rhitta': 'it:rhitta',
 'ITEMS:Ring of Narax': 'it:ring_of_narax',
 'ITEMS:Ring of Pumba': 'it:ring_of_pumba',
 'ITEMS:Ring of the Fallen': 'it:ring_of_the_fallen',
 'ITEMS:Ring of the Nepenthes': 'it:ring_of_the_nepenthes',
 'ITEMS:Ring of the Shark': 'it:ring_of_the_shark',
 "ITEMS:Sentinel's Mace": 'it:mace_of_the_sentinels',
 'ITEMS:Shark Amulet': 'it:shark_amulet',
 'ITEMS:Shark Carapace': 'it:shark_carapace',
 'ITEMS:Shark Fang': 'it:shark_fang',
 'ITEMS:Skeletal Sword': 'it:skeletal_sword',
 'ITEMS:Skeleton Bone': 'it:skeleton_bone',
 'ITEMS:Skull of a Wolf': 'it:skull_of_a_wolf',
 'ITEMS:Slime Core': 'it:slime_core',
 'ITEMS:Slime Jelly': 'it:slime_jelly',
 'ITEMS:Small Purse': 'it:small_purse',
 'ITEMS:Soul of the Herald': 'it:soul_of_the_herald',
 'ITEMS:Soul of the Reaper': 'it:soul_of_the_reaper',
 'ITEMS:Soul of the Ruins': 'it:soul_of_the_ruins',
 'ITEMS:Soul of the Warden': 'it:soul_of_the_warden',
 'ITEMS:Spectral Cloth': 'it:spectral_cloth',
 'ITEMS:Spider Cloak': 'it:spider_cloak',
 'ITEMS:Spider Cloth': 'it:spider_cloth',
 'ITEMS:Spider Gloves': 'it:spider_gloves',
 'ITEMS:Spider Ring': 'it:spider_ring',
 'ITEMS:Spider Thread': 'it:spider_thread',
 "ITEMS:Swordsman's Scroll": 'it:swordsmans_scroll',
 'ITEMS:Sylvan Bark': 'it:sylvan_bark',
 'ITEMS:Sylvan Bow': 'it:sylvan_bow',
 'ITEMS:Sylvan Bowstring': 'it:sylvan_bowstring',
 'ITEMS:Sylvan Pavise': 'it:sylvan_pavise',
 'ITEMS:Sylvan Staff': 'it:sylvan_staff',
 'ITEMS:Sylve Sprout': 'it:sylve_sprout',
 'ITEMS:Titan Bark': 'it:titan_bark',
 'ITEMS:Wheat': 'it:wheat',
 'ITEMS:Wheat Seeds': 'it:wheat_seeds',
 'ITEMS:Wolf Fangs': 'it:wolf_fangs',
 'ITEMS:Wolf Fur': 'it:wolf_fur',
 'ITEMS:Wood Heart': 'it:wood_heart',
 'ITEMS:Worn Leather': 'it:worn_leather',
 'ITEMS:紫紅球花種子': 'it:allium_seed'}

F1_EXTERNAL_EXPECTED = {'equip:1449': 'it:ring_of_narax',
 'equip:1569': 'it:sylvan_bow',
 'equip:1730': 'it:crossbow_of_the_bandits',
 'equip:1770': 'it:bandits_dagger',
 'equip:2476': 'it:ring_of_pumba',
 'equip:2484': 'it:ring_of_the_fallen',
 'equip:2540': 'it:sylvan_pavise',
 'equip:2545': 'it:forgotten_shield',
 'equip:2570': 'it:sylvan_staff',
 'equip:2572': 'it:magic_staff_of_the_ruins',
 'equip:2605': 'it:skeletal_sword',
 'equip:2606': 'it:hammer_of_the_colossus',
 'equip:2616': 'it:halberd_of_the_warden',
 'equip:2618': 'it:mace_of_the_sentinels',
 'props:1834': 'it:wheat',
 'props:1838': 'it:allium_flower',
 'props:1957': 'it:boar_meat',
 'props:2119': 'it:oak_log',
 'props:2125': 'it:birch_log',
 'props:2156': 'it:small_purse',
 'props:2157': 'it:soul_of_the_ruins',
 'props:2158': 'it:spider_thread',
 'props:2166': 'it:cursed_cloth',
 'props:2170': 'it:putrefied_heart',
 'props:2172': 'it:corrupted_spore',
 'props:2173': 'it:corrupted_crystal',
 'props:2174': 'it:boar_hide',
 'props:2176': 'it:wolf_fangs',
 'props:2177': 'it:fangs_of_albal',
 'props:2179': 'it:slime_jelly',
 'props:2180': 'it:slime_core',
 'props:2181': 'it:essence_of_gorbel',
 'props:2182': 'it:mountain_stag_hide',
 'props:2183': 'it:worn_leather',
 'props:2186': 'it:heart_of_nymbrea',
 'props:2187': 'it:frost_dust',
 'props:2188': 'it:glacial_magic_shard',
 'props:2189': 'it:hard_glacial_hide',
 'props:2190': 'it:fragment_of_the_bears_soul',
 'props:2191': 'it:magic_wood_shard',
 'props:2192': 'it:skeleton_bone',
 'props:2194': 'it:bone_dust',
 'props:2195': 'it:reinforced_skeleton_bone',
 'props:2196': 'it:magic_mycelium',
 'props:2197': 'it:sylve_sprout',
 'props:2198': 'it:enchanted_twig',
 'props:2199': 'it:wood_heart',
 'props:2200': 'it:sylvan_bowstring',
 'props:2201': 'it:sylvan_bark',
 'props:2202': 'it:ancestral_root',
 'props:2203': 'it:titan_bark',
 'props:2204': 'it:shark_carapace',
 'props:2205': 'it:spider_cloth',
 'props:2206': 'it:piece_of_spectral_mane',
 'props:2207': 'it:shard_of_the_cursed_hoof',
 'props:2208': 'it:spectral_cloth',
 'props:2209': 'it:leaf_fragments',
 'props:2210': 'it:artifact_of_the_fallens',
 'props:2214': 'it:soul_of_the_reaper',
 'props:2215': 'it:soul_of_the_herald',
 'props:2216': 'it:soul_of_the_warden',
 'props:2218': 'it:metal_soul_piece',
 'props:2220': 'it:enchanted_metal_piece',
 'props:2224': 'it:ika_carapace',
 'props:2392': 'it:iron_ore',
 'props:2399': 'it:copper_ingot'}


class RegistryIdentity(unittest.TestCase):
    def test_T01_duplicate_id(self):
        row = dict(id='it:test', name='test', created_at='2026-12-07', status='active', history=[])
        validate('ids', [row])
        with self.assertRaises(ValueError):
            validate('ids', [row, dict(row, name='different')])


    def test_B3_f1_approved_183_mappings(self):
        # Run the production CLI; do not validate a cached report or create
        # expected mappings from the registry that is being checked.
        completed = subprocess.run([sys.executable, '-B', str(ROOT / 'tools/build_registry.py')],
                                   cwd=ROOT, capture_output=True, text=True, encoding='utf-8')
        print('B3 production build stdout:\n' + completed.stdout)
        print('B3 production build stderr:\n' + completed.stderr)
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        report = json.loads((ROOT / 'build/registry_identity.json').read_text(encoding='utf-8'))
        records = {r['source_key']: r for r in report['records']}
        self.assertEqual(len(F1_DIRECT_EXPECTED), 117)
        self.assertEqual(len(F1_EXTERNAL_EXPECTED), 66)
        for group in (F1_DIRECT_EXPECTED, F1_EXTERNAL_EXPECTED):
            for source_key, expected_id in group.items():
                with self.subTest(source_key=source_key, expected_id=expected_id):
                    self.assertIn(source_key, records)
                    self.assertEqual(records[source_key]['status'], 'resolved')
                    self.assertEqual(records[source_key]['target'], expected_id)
        self.assertEqual(report['errors'], [])

    def test_schema(self):
        for kind in ('ids', 'aliases', 'decisions', 'sources', 'policy'):
            validate(kind, json.loads((ROOT / 'registry' / (kind + '.json')).read_text(encoding='utf-8')))
        with self.assertRaises(ValidationError):
            validate('ids', [dict(id='bad')])
        with self.assertRaises(ValidationError):
            validate('policy', {})

    def test_same_name_separate_candidates(self):
        data = {'SAO_EQUIP': [[1, 'Same'], [2, 'Same']], 'SAO_PROPS': [],
                'SAO': {'ITEMS': {'Same': {}}}, 'SAO23_ITEMS': {'Same': [None]},
                'SAO_GAMESTATS': {'items': {}}, 'SAO_GAMEINFO': {'items': []},
                'SAO_ZHNAMES': {'items': []}}
        rows = inventory(data, {'pins': []})
        self.assertEqual([r['source_key'] for r in rows], ['ITEMS:Same', 'SAO23_ITEMS:Same', 'equip:1', 'equip:2'])
        for row in rows:
            self.assertEqual(len(row['candidates']), 3)
            self.assertTrue(all(c['status'] == 'candidate' for c in row['candidates']))


    # 建議追加：batch2a schema 與決策轉錄回歸，非正式 T02～T14。
    def test_batch2a_news_kind(self):
        row = json.loads((ROOT / 'registry/sources.json').read_text(encoding='utf-8'))[0]
        validate('sources', [dict(row, kind='news', effective_status='pending',
                                  effective_event='next maintenance', covers=['item'],
                                  before=['old'], after=['new'], supersedes=['older'])])
        with self.assertRaises(ValidationError):
            validate('sources', [dict(row, kind='mixed')])

    def test_batch2a_status_requires_target(self):
        row = dict(id='it:test', name='test', created_at='2026-12-07', status='merged', history=[])
        with self.assertRaises(ValidationError):
            validate('ids', [row])
        validate('ids', [dict(row, merged_into='it:other')])
        with self.assertRaises(ValidationError):
            validate('ids', [dict(row, status='split')])
        validate('ids', [dict(row, status='split', split_into=['it:other', 'it:third'])])

    def test_batch2a_decisions_exact_relations(self):
        rows = json.loads((ROOT / 'registry/decisions.json').read_text(encoding='utf-8'))
        validate('decisions', rows)
        review = [r for r in rows if r['id'] == 'owner-2026-12-08-f1-items-review']
        self.assertEqual(len(review), 1)
        self.assertEqual(Counter(p['relation'] for p in review[0]['relations']),
                         {'same': 268, 'different': 15, 'unconfirmed': 3})
        rows = [r for r in rows if r['id'] in
                {'owner-2026-11-18-occult', 'owner-2026-11-12-occult-amulet-floor2'}]
        self.assertEqual(len(rows), 2)
        self.assertEqual({r['id'] for r in rows}, {'owner-2026-11-18-occult',
                                                 'owner-2026-11-12-occult-amulet-floor2'})
        pairs = [p for r in rows for p in r['relations']]
        self.assertEqual(len(pairs), 3)
        self.assertEqual({(p['a'], p['b'], p['relation']) for p in pairs}, {
            ('SAO23_ITEMS:Occult Ring', 'equip:2486', 'different'),
            ('SAO23_ITEMS:Occult Amulet', 'equip:1298', 'different'),
            ('SAO23_ITEMS:Occult Amulet (2)', 'SAO23_ITEMS:Occult Amulet', 'different')})

    def test_batch2a_no_unapproved_relation(self):
        rows = json.loads((ROOT / 'registry/decisions.json').read_text(encoding='utf-8'))
        forbidden = {'SAO23_ITEMS:Occult Amulet (2)', 'equip:1298'}
        for row in rows:
            for pair in row['relations']:
                self.assertNotEqual({pair['a'], pair['b']}, forbidden)


    @staticmethod
    def source(key, name, external=(), candidates=(), **scope):
        return dict(source_key=key, source_file=key.split(':')[0] + '.js',
                    name=name, external_id=list(external), candidates=list(candidates), **scope)

    @staticmethod
    def identity(key, name, external=(), status='active'):
        return dict(id=key, name=name, external=list(external), status=status,
                    created_at='2026-12-07', history=[])

    @staticmethod
    def edge(target, *reasons):
        return dict(source_key=target, status='candidate', reasons=list(reasons))

    @staticmethod
    def decision(a, b, relation, evidence):
        return dict(id='fixture-decision', date='2026-12-07', decided_by='fixture-owner',
                    scope='fixture', relations=[dict(a=a, b=b, relation=relation)],
                    origin='fixture', evidence=evidence, limitations='fixture only', history=[])

    def test_T04_same_name_without_scope(self):
        rows = [self.source('ITEMS:one', 'Same'), self.source('ITEMS:two', 'Same')]
        ids = [self.identity('it:one', 'Same'), self.identity('it:two', 'Same')]
        aliases = [dict(name='Same', type='it', target='it:one', floor=1),
                   dict(name='Same', type='it', target='it:two', floor=2)]
        report = build_report(rows, ids, aliases, [])
        for record in report['records']:
            self.assertEqual(record['status'], 'ambiguous')
            self.assertIsNone(record['target'])
            self.assertEqual(record['id_candidates'], ['it:one', 'it:two'])
        scoped = build_report([dict(rows[0], floor=1)], ids, aliases, [])
        self.assertEqual(scoped['records'][0]['target'], 'it:one')

    def test_T05_unique_active_external(self):
        rows = [self.source('equip:42', 'Old name', [42])]
        ext = [dict(kind='equip', id='42', sid='fixture')]
        ids = [self.identity('it:one', 'Different name', ext),
               self.identity('it:two', 'Old name'),
               self.identity('it:retired', 'Retired', ext, 'retired')]
        record = build_report(rows, ids, [], [])['records'][0]
        self.assertEqual((record['status'], record['target'], record['method']),
                         ('resolved', 'it:one', 'external'))
        ids.append(self.identity('it:three', 'Third', ext))
        self.assertEqual(build_report(rows, ids, [], [])['records'][0]['status'], 'ambiguous')

    def test_T06_normalized_collision(self):
        rows = [self.source('ITEMS:one', '  KING’S Ring ')]
        ids = [self.identity('it:one', "King's Ring"), self.identity('it:two', 'king’s ring')]
        self.assertEqual(build_report(rows, ids, [], [])['records'][0]['status'], 'ambiguous')

    def test_T07_legacy_only_candidate(self):
        for reason in ('legacy_oid', 'legacy_fr', 'legacy_e', 'legacy_p', 'legacy_i'):
            with self.subTest(reason=reason):
                rows = [self.source('gameinfo:0', 'A', [42], [self.edge('equip:42', reason)]),
                        self.source('equip:42', 'B', [42])]
                ids = [self.identity('it:one', 'B', [dict(kind='equip', id='42', sid='fixture')])]
                report = build_report(rows, ids, [], [])
                self.assertEqual(report['relations'][0]['status'], 'candidate')
                self.assertEqual(next(r for r in report['records'] if r['source_key'] == 'gameinfo:0')['status'], 'unresolved')

    def test_T08_approved_same_with_evidence(self):
        rows = [self.source('ITEMS:a', 'A'), self.source('equip:42', 'B', [42])]
        d = self.decision('equip:42', 'ITEMS:a', 'same', ['fixture screenshot'])
        validate('decisions', [d])
        report = build_report(rows, [], [], [d])
        self.assertEqual(report['relations'][0]['status'], 'confirmed')
        self.assertEqual(report['summary']['resolution']['resolved'], 0)

    def test_T09_shared_origin_not_confirmed(self):
        rows = [self.source('ITEMS:a', 'A', candidates=[self.edge('equip:42', 'legacy_oid', 'legacy_fr')]),
                self.source('equip:42', 'B', [42])]
        self.assertEqual(build_edges(rows, [])[0]['status'], 'candidate')

    def test_T10_no_distinguishing_feature(self):
        rows = [self.source('ITEMS:a', 'Same', candidates=[self.edge('equip:42', 'name_match', 'independent_level_match')]),
                self.source('equip:42', 'Same', [42])]
        self.assertEqual(build_edges(rows, [])[0]['status'], 'candidate')

    def test_T13_formal_occult_decisions(self):
        decisions = json.loads((ROOT / 'registry/decisions.json').read_text(encoding='utf-8'))
        decisions = [d for d in decisions if d['id'] in
                     {'owner-2026-11-18-occult', 'owner-2026-11-12-occult-amulet-floor2'}]
        keys = {p[k] for d in decisions for p in d['relations'] for k in ('a', 'b')}
        rows = [self.source(k, k, candidates=[self.edge(other, 'name_match', 'legacy_oid')
                 for other in sorted(keys - {k})]) for k in sorted(keys)]
        report = build_report(rows, [], [], decisions)
        statuses = {pair(e['a'], e['b']): e['status'] for e in report['relations']}
        self.assertEqual({k for k, v in statuses.items() if v == 'rejected'}, {
            pair('SAO23_ITEMS:Occult Ring', 'equip:2486'),
            pair('SAO23_ITEMS:Occult Amulet', 'equip:1298'),
            pair('SAO23_ITEMS:Occult Amulet (2)', 'SAO23_ITEMS:Occult Amulet')})
        self.assertEqual(statuses[pair('SAO23_ITEMS:Occult Amulet (2)', 'equip:1298')], 'candidate')
        self.assertEqual(report['summary']['resolution']['resolved'], 0)
        # A positive decision cannot override an explicit negative decision.
        conflict = self.decision('equip:1298', 'SAO23_ITEMS:Occult Amulet', 'same', ['fixture'])
        edges = build_edges(rows, decisions + [conflict])
        self.assertEqual(next(e['status'] for e in edges if pair(e['a'], e['b']) ==
                              pair('equip:1298', 'SAO23_ITEMS:Occult Amulet')), 'rejected')

    # 建議追加：same without evidence cannot confirm.
    def test_additional_same_without_evidence(self):
        rows = [self.source('ITEMS:a', 'A'), self.source('equip:42', 'B')]
        for evidence in ([], ['   ']):
            d = self.decision('ITEMS:a', 'equip:42', 'same', evidence)
            self.assertEqual(build_edges(rows, [d])[0]['status'], 'candidate')


    # 建議追加：來源紀錄同名不等於本站身份撞名。
    def test_additional_source_peers_without_ids(self):
        rows = [self.source('ITEMS:a', 'Same'), self.source('ITEMS:b', 'Same')]
        records = build_report(rows, [], [], [])['records']
        self.assertEqual([(r['status'], r['source_candidates'], r['id_candidates']) for r in records],
                         [('unresolved', ['ITEMS:b'], []), ('unresolved', ['ITEMS:a'], [])])

    def test_additional_unscoped_alias_collision(self):
        ids = [self.identity('it:a', 'Same'), self.identity('it:b', 'Same')]
        aliases = [dict(name='Same', type='it', target='it:a')]
        report = build_report([self.source('ITEMS:a', 'Same')], ids, aliases, [])
        self.assertEqual(report['records'][0]['status'], 'ambiguous')
        self.assertEqual(report['records'][0]['id_candidates'], ['it:a', 'it:b'])
        self.assertEqual([(e['code'], e['reason']) for e in report['errors']],
                         [('E4', 'unscoped_ambiguous_alias')])
        # A same-name source peer alone must not suppress a unique alias.
        report = build_report([self.source('ITEMS:a', 'Same'), self.source('ITEMS:b', 'Same')],
                              ids[:1], aliases, [])
        self.assertEqual([r['target'] for r in report['records']], ['it:a', 'it:a'])
        self.assertEqual(report['errors'], [])

    def test_additional_alias_specificity_and_source_kind(self):
        ids = [self.identity('it:' + k, k) for k in ('generic', 'source', 'floor', 'context', 'wrong')]
        row = self.source('ITEMS:a', 'Alias', floor=2, context='shop', locale='en')
        sources = [dict(ref=row['source_file'], kind='site', sid='fixture')]
        aliases = [dict(name='Alias', type='it', target='it:generic'),
                   dict(name='Alias', type='it', target='it:source', source='site', locale='en'),
                   dict(name='Alias', type='it', target='it:floor', floor=2),
                   dict(name='Alias', type='it', target='it:context', context='shop'),
                   dict(name='Alias', type='it', target='it:wrong', context='shop', source=row['source_file'])]
        for n, expected in ((2, 'source'), (3, 'floor'), (4, 'context'), (5, 'context')):
            with self.subTest(n=n):
                report = build_report([row], ids, aliases[:n], [], sources=sources)
                self.assertEqual(report['records'][0]['target'], 'it:' + expected)
                self.assertEqual(report['errors'], [])

    def test_T02_missing_alias_target(self):
        alias = dict(name='Alias', type='it', target='it:a')
        self.assertEqual(build_report([], [], [alias], [])['errors'][0]['code'], 'E4')
        self.assertEqual(build_report([], [self.identity('it:a', 'A')], [alias], [])['errors'], [])

    def test_T03_conflicting_alias_scope(self):
        ids = [self.identity('it:a', 'A'), self.identity('it:b', 'B')]
        aliases = [dict(name='Alias', type='it', target='it:a', floor=1),
                   dict(name=' alias ', type='it', target='it:b', floor=1)]
        self.assertEqual(build_report([], ids, aliases, [])['errors'][0]['reason'], 'conflicting_alias_scope')
        self.assertEqual(build_report([], ids, [aliases[0], dict(aliases[1], floor=2)], [])['errors'], [])

    def test_T11_merged_chain_and_cycle(self):
        active = self.identity('it:c', 'C')
        b = dict(self.identity('it:b', 'B', status='merged'), merged_into='it:c')
        a = dict(self.identity('it:a', 'A', status='merged'), merged_into='it:b')
        for records in ([a, b, active], [a, dict(b, merged_into='it:a'), active],
                        [dict(a, merged_into='it:a'), b, active]):
            with self.subTest(records=records):
                self.assertTrue(any(e['code'] == 'E4' and e['reason'] == 'merged_chain_or_cycle'
                                    for e in build_report([], records, [], [])['errors']))
        self.assertEqual(build_report([], [dict(a, merged_into='it:c'), b, active], [], [])['errors'], [])

    def test_T12_split_retired_references(self):
        for state in ('split', 'retired'):
            target = self.identity('it:a', 'A', status=state)
            if state == 'split':
                target['split_into'] = ['it:c', 'it:d']
            merged = dict(self.identity('it:b', 'B', status='merged'), merged_into='it:a')
            alias = dict(name='Alias', type='it', target='it:a')
            for ids, aliases in (([target], [alias]), ([target, merged], [])):
                with self.subTest(state=state, aliases=aliases):
                    self.assertEqual([e['code'] for e in build_report([], ids, aliases, [])['errors']], ['E8'])
        target = self.identity('it:a', 'A')
        self.assertEqual(build_report([], [target, merged], [alias], [])['errors'], [])

    def test_additional_news_effective_status(self):
        news = dict(ref='news.json', kind='news', sid='news:fixture')
        self.assertEqual(build_report([], [], [], [], sources=[news])['errors'][0]['reason'],
                         'missing_effective_status')
        for state in ('known', 'pending', 'unknown'):
            self.assertEqual(build_report([], [], [], [], sources=[dict(news, effective_status=state)])['errors'], [])

    def test_additional_missing_decision_source(self):
        rows = [self.source('ITEMS:a', 'A')]
        d = self.decision('ITEMS:a', 'ITEMS:b', 'same', ['fixture'])
        report = build_report(rows, [], [], [d])
        self.assertEqual(report['errors'][0]['reason'], 'missing_decision_source')
        self.assertEqual(report['relations'], [])
        self.assertEqual(build_report(rows + [self.source('ITEMS:b', 'B')], [], [], [d])['errors'], [])

    def test_additional_conflicting_decisions(self):
        rows = [self.source('ITEMS:a', 'A'), self.source('ITEMS:b', 'B')]
        d = self.decision('ITEMS:a', 'ITEMS:b', 'same', ['fixture'])
        negative = dict(self.decision('ITEMS:b', 'ITEMS:a', 'different', ['fixture']), id='fixture-negative')
        report = build_report(rows, [], [], [d, negative])
        self.assertEqual(report['errors'][0]['reason'], 'conflicting_decisions')
        self.assertEqual(report['relations'][0]['status'], 'rejected')
        self.assertEqual(build_report(rows, [], [], [d])['errors'], [])

    def test_T14_unapproved_policy(self):
        policy = json.loads((ROOT / 'registry/policy.json').read_text(encoding='utf-8'))
        validate('policy', policy)
        report = build_report([self.source('ITEMS:a', 'A', level=9)], [], [], [], policy=policy)
        self.assertEqual(report['unapproved_fields'], sorted(policy))
        self.assertEqual(report['adopted_values'], {})
        self.assertNotIn('level', report['records'][0])
        with self.assertRaises(ValidationError):
            validate('policy', dict(policy, level=dict(status='unapproved', rule='choose', approved_by=None)))

    # 建議追加：CLI exit 1 與 errors 報告寫出，使用隔離 fixture，不改正式檔。
    def test_additional_main_reports_errors_and_returns_one(self):
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        import build_registry as module
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'registry').mkdir()
            (root / 'build').mkdir()
            rows = [self.source('ITEMS:a', 'A')]
            alias = dict(name='A', type='it', target='it:absent', date='2026-12-07',
                         reason='fixture', evidence='fixture')
            for kind, data in dict(ids=[], aliases=[alias], decisions=[], sources=[],
                                   policy=json.loads((ROOT / 'registry/policy.json').read_text(encoding='utf-8'))).items():
                (root / 'registry' / (kind + '.json')).write_text(json.dumps(data), encoding='utf-8', newline='\n')
            (root / 'build/registry_sources.json').write_text(json.dumps(rows), encoding='utf-8', newline='\n')
            with patch.object(module, 'ROOT', root), patch.object(module.subprocess, 'run'), \
                 patch('builtins.print'):
                self.assertEqual(module.main(), 1)
            report = json.loads((root / 'build/registry_identity.json').read_text(encoding='utf-8'))
            self.assertEqual(report['errors'][0]['code'], 'E4')



# Fixed BASE fingerprints transcribed once; never generated at test runtime.
B4_HELD = [('ITEMS:Amulet of the Nepenthes', 'gameinfo:name:Amulet of the Nepenthes', '5d0f64f54395906b6989053ddd3fc9ef4df70095e8a4bea559db86f2d74de365'), ('ITEMS:Bracelet of the Nepenthes', 'gameinfo:name:Bracelet of the Nepenthes', '0c7e441c5e468881eb6fb5c936524e407d0aaa3c639f4b0062c94a881142ae39'), ('ITEMS:Bracelet of the Shark', 'gameinfo:name:Bracelet of the Shark', '77b94858926d1e3e811744a18e80b5d4ed0043c820b1e0e4c66dfe277d0022c1'), ('ITEMS:Colossus Pavise', 'gameinfo:name:Colossus Pavise', '4f4ad79a783bf0fd040f33aa2c03da6979a6b0209c1e55c8ca1719a1e6f2bc62'), ('ITEMS:Dagger of Albal', 'gameinfo:name:Dagger of Albal', '00eb7b57834f313e431fcc3b5fdcf22d3609a724778e7756820dfe0eff231b28'), ('ITEMS:Dague glacé', 'gameinfo:name:Dague glacé', '29c19787f3b1dc8f6a429fa5d91292447ef5af3a3ced1e5d986c4df474f381eb'), ('ITEMS:Elite Bracelet', 'gameinfo:name:Elite Bracelet', '48b7e9ba89e9fabb1324a041cb1f7720237ef598d472705088e3e34992912a0f'), ('ITEMS:Elite Carapace', 'gameinfo:name:Elite Carapace', '5933b91c7daf1e78c8d45626d30083a578c68e6cf86f0d1eed8e9aa388f8e877'), ('ITEMS:Elite Gloves', 'gameinfo:name:Elite Gloves', 'db104b0985c31d4687b946c0d251b2dcbb179a26cd7ff4df5284cecd77d53133'), ('ITEMS:Four-Armed Halberd', 'gameinfo:name:Four-Armed Halberd', 'c4b005b96b920cb393f4c8e39f0c2e9a2c9386137c55873f5d6f85a00bbfbc08'), ('ITEMS:Frozen Amulet', 'gameinfo:name:Frozen Amulet', '17a93e741d939a0ac118671f0445ca2347feaa7dbb7340984082cbeb557466e3'), ('ITEMS:Frozen Bracelet', 'gameinfo:name:Frozen Bracelet', '851e4af182dc97e30ad5b60f40bdd3f1bf1035ccb440058ba740168d9049aeaf'), ('ITEMS:Frozen Gloves', 'gameinfo:name:Frozen Gloves', 'e170e7d24b8a5aaace014b096705239b768275318a6c0db3bcea90551402a8ae'), ('ITEMS:Frozen Ring', 'gameinfo:name:Frozen Ring', 'b2e643a419c4aebdb1cf6b110da03bbd34133484f6ea92989217707ec1d78084'), ("ITEMS:Galiath's Axe", "gameinfo:name:Galiath's Axe", 'df0c3546a833a3cca3f1c3f7616abb3c17b1b124866333d945df28b5385f42b1'), ('ITEMS:Glacial Amulet', 'gameinfo:name:Glacial Amulet', '803878ceb4cd62ba66f6165b6267eebdcdd2d7a30c614ac96986b3f28b157594'), ('ITEMS:Glacial Antenna', 'gameinfo:name:Glacial Antenna', '290b0f097358f6415edb49ae0a5c56c52002446165106b26e67225c19574841a'), ('ITEMS:Glacial Essence', 'gameinfo:name:Glacial Essence', '290e8bf5344ef68ecafb66ede4d1398df00196c201eb8c616765a5a890457657'), ('ITEMS:Glacial Ring', 'gameinfo:name:Glacial Ring', '9164b2166a111bd49050bbcf53580283de0b58087cf8397ac9e1fe63197a509a'), ("ITEMS:Hunter's Quiver", "gameinfo:name:Hunter's Quiver", '4c1ed6bf566c238904cdc8e27ce16c5bad003781834549e156e0386781842a6b'), ('ITEMS:Iron Quiver', 'gameinfo:name:Iron Quiver', '0cfb97f2b0066068ccf90ccd1ca58797050f40bfb2fa9414f310124c2edb8f56'), ('ITEMS:Lostvayne', 'gameinfo:name:Lostvayne', '7d571ee31aa7c9cc4461ca08a15f2166e09cb9cf55a5761d5e03b8294fa431d5'), ('ITEMS:Nodachi Staff', 'gameinfo:name:Nodachi Staff', '50cc3e5c3429af8bc0fc3fb0a60185c008fd1179e857de2bc282afc356ee2516'), ('ITEMS:Rhitta', 'gameinfo:name:Rhitta', '4bc385554fb80a17357c3cb05e2fbe6507b160c5b6df47b8b6f8feeeeb9026b5'), ('ITEMS:Ring of the Shark', 'gameinfo:name:Ring of the Shark', '6a68e3736e61461ca9270968b1156fbad8fd0ca771c779a4152911ea46fffb30'), ('ITEMS:Shark Amulet', 'gameinfo:name:Shark Amulet', 'b524e2e1757017a530f003a872a8df14ba4543945b667395ab023632de3de6f3'), ('ITEMS:Shark Fang', 'gameinfo:name:Shark Fang', '2757005625177b779bac3b7e936492bf38d4cf11018214afd8b9036d3282da62')]

class RegistryB4Provisional(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import registry_inventory as inv
        loaded=json.loads(subprocess.run(['node',str(ROOT/'tools/check_refs_load.js'),str(ROOT)],capture_output=True,check=True).stdout)
        cls.raw=loaded['data']
        cls.rows=inv.inventory(cls.raw,json.loads((ROOT/'registry/pins.json').read_text()))
        cls.decisions=json.loads((ROOT/'registry/decisions.json').read_text())
        cls.held=cls.decisions[-1]

    def checked(self, rows, decisions):
        from build_registry import check_errors
        errors=check_errors(rows,[],[],decisions,[])
        return errors,build_edges(rows,decisions)

    def test_B4_P01_held_exact(self):
        """B4-P01-held-exact"""
        self.assertEqual([(x['a'],x['b'],x['fingerprints']['b']) for x in self.held['relations']],B4_HELD)
        self.assertEqual([x['id'] for x in self.decisions[:3]],['owner-2026-11-18-occult','owner-2026-11-12-occult-amulet-floor2','owner-2026-12-08-f1-items-review'])
        errors,edges=self.checked(self.rows,[self.held]);self.assertEqual(errors,[])
        index={pair(x['a'],x['b']):x for x in edges}
        for a,b,h in B4_HELD:self.assertEqual(index[pair(a,b)]['status'],'confirmed')
        self.assertEqual((len(json.loads((ROOT/'registry/ids.json').read_text())),len(json.loads((ROOT/'registry/aliases.json').read_text()))),(117,5))

    def test_B4_P02_fingerprint_stability(self):
        """B4-P02-fingerprint-stability"""
        import copy
        from registry_inventory import fingerprint
        raw=next(x for x in self.raw['SAO_GAMEINFO']['items'] if x.get('en')=='Amulet of the Nepenthes')
        self.assertEqual(fingerprint(raw),B4_HELD[0][2])
        self.assertEqual(fingerprint(dict(reversed(list(raw.items())))),B4_HELD[0][2])
        self.assertEqual(fingerprint(json.loads(json.dumps(raw,indent=4))),B4_HELD[0][2])
        for field in ('desc','obt','en','note','date'):
            changed=copy.deepcopy(raw);changed[field]='mutated value'
            rows=copy.deepcopy(self.rows);next(r for r in rows if r['source_key']==B4_HELD[0][1])['content_fingerprint']=fingerprint(changed)
            errors,edges=self.checked(rows,[self.held]);self.assertTrue(any(e['code']=='E4' for e in errors))
            self.assertNotEqual(next(e for e in edges if pair(e['a'],e['b'])==pair(*B4_HELD[0][:2]))['status'],'confirmed')
            print('B4-P02 mutant',field,'caught E4; confirmed denied')

    def test_B4_P03_provisional_deny(self):
        """B4-P03-provisional-deny"""
        import copy
        for mutation in ('missing','hash','unknown','type','other','zhnames'):
            rows=copy.deepcopy(self.rows);d=copy.deepcopy(self.held);d['relations']=d['relations'][:1];r=d['relations'][0]
            if mutation=='missing':r.pop('fingerprints')
            elif mutation=='hash':r['fingerprints']['b']='0'*64
            elif mutation=='unknown':r['b']='gameinfo:name:unknown'
            elif mutation=='type':next(x for x in rows if x['source_key']==r['b'])['type']='np'
            else:r['b']=next(x['source_key'] for x in rows if x.get('key_kind')=='name_provisional' and x['source_key'].startswith('gameinfo:' if mutation=='other' else 'zhnames:') and x['source_key'] not in {b for a,b,h in B4_HELD})
            errors,edges=self.checked(rows,[d]);self.assertTrue(any(x['code']=='E4' for x in errors));self.assertFalse(any(x['status']=='confirmed' for x in edges));print('B4-P03 mutant',mutation,'caught E4')
        for f in ({'b':'A'*64},{'c':'0'*64},{'b':'bad'}):
            d=copy.deepcopy(self.held);d['relations'][0]['fingerprints']=f
            with self.assertRaises(ValidationError):validate('decisions',[d])

    def test_B4_P04_no_inference(self):
        """B4-P04-no-inference"""
        from build_registry import resolve
        ids=json.loads((ROOT/'registry/ids.json').read_text());aliases=json.loads((ROOT/'registry/aliases.json').read_text())
        for a,b,h in B4_HELD:
            row=next(x for x in self.rows if x['source_key']==b);v=resolve(row,ids,aliases,[])
            self.assertEqual(v['method'],'name')
            if b.endswith(':Dague glacé'):self.assertEqual((v['status'],v['target']),('unresolved',None))
            else:self.assertEqual(v['target'],F1_DIRECT_EXPECTED[a])
        a,b,h=B4_HELD[0];extra=dict(next(x for x in self.rows if x['source_key']==a),source_key='ITEMS:third',candidates=[])
        _,edges=self.checked(self.rows+[extra],[self.held]);self.assertFalse(any('ITEMS:third' in (e['a'],e['b']) for e in edges))

    def test_B4_P05_conflict(self):
        """B4-P05-conflict"""
        import copy
        d=copy.deepcopy(self.held);d['id']='negative-fixture';d['relations']=d['relations'][:1];d['relations'][0]['relation']='different'
        errors,edges=self.checked(self.rows,[self.held,d]);self.assertTrue(any(e['reason']=='conflicting_decisions' for e in errors))
        self.assertEqual(next(e for e in edges if pair(e['a'],e['b'])==pair(*B4_HELD[0][:2]))['status'],'rejected')

    def test_B4_P06_D4b_R083_N025(self):
        """B4-P06-D4b-R083-N025; deferred assertion added at D1."""
        _,edges=self.checked(self.rows,[self.held]);a='ITEMS:Dague glacé';b='gameinfo:name:Dague glacé'
        self.assertEqual(next(e for e in edges if pair(e['a'],e['b'])==pair(a,b))['status'],'confirmed')
        self.assertEqual(sum(x['a']==a and x['b']==b for x in self.held['relations']),1)
        self.assertEqual(len(self.held['relations']),27)

if __name__ == '__main__':
    sys.path.insert(0, str(ROOT / 'tests'))
    from registry_b2_test import RegistryB2
    unittest.main(verbosity=2)
