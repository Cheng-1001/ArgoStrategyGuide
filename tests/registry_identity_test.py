"""S15-B1 T01–T14 and additional isolated checks; no browser."""
import json
import subprocess
from collections import Counter
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
sys.path.insert(0, str(ROOT / 'tests'))
from registry_b2_test import registry_build_fixture, registry_fixture_file, copy_registry_inputs
from registry_schema import validate
from registry_sources import inventory, norm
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
        # Share this process's fresh production CLI build in an isolated copy.
        # Fixed expectations remain independent of the registry under test.
        completed = registry_build_fixture()['result']
        print('B3 production build stdout:\n' + completed.stdout)
        print('B3 production build stderr:\n' + completed.stderr)
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        report = json.loads(registry_fixture_file('registry_identity.json').read_text(encoding='utf-8'))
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
            (root / 'registry/review_controls.json').write_text(json.dumps(dict(schema_version=1,entries=[])))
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
        cls.held=next(d for d in cls.decisions if d['id']=='owner-2026-12-08-f1-held-provisional-review')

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
        self.assertEqual((len(json.loads((ROOT/'registry/ids.json').read_text())),len(json.loads((ROOT/'registry/aliases.json').read_text()))),(2246,5))  # D3/D4 2026-12-27: +20 IDs (D3 gaps); Training Dagger (2) icon row resolves (+1), 2 new pin records unresolved (+2 records); pins 2484/1448 add 8 candidate pairs, 1448 turns 2 candidates confirmed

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
        self.assertTrue(any(e['code']=='E4' and e['reason']=='provisional_decision_source' and 'negative-fixture' in e['refs'] for e in errors))
        self.assertEqual(next(e for e in edges if pair(e['a'],e['b'])==pair(*B4_HELD[0][:2]))['status'],'confirmed')
        self.assertEqual(next(e for e in edges if pair(e['a'],e['b'])==pair(*B4_HELD[0][:2]))['decision_ids'],['owner-2026-12-08-f1-held-provisional-review'])
        self.assertNotIn('negative-fixture',next(e for e in edges if pair(e['a'],e['b'])==pair(*B4_HELD[0][:2]))['decision_ids'])

    def test_B4_P06_D4b_R083_N025(self):
        """B4-P06-D4b-R083-N025; deferred assertion added at D1."""
        _,edges=self.checked(self.rows,[self.held]);a='ITEMS:Dague glacé';b='gameinfo:name:Dague glacé'
        self.assertEqual(next(e for e in edges if pair(e['a'],e['b'])==pair(a,b))['status'],'confirmed')
        self.assertEqual(sum(x['a']==a and x['b']==b for x in self.held['relations']),1)
        self.assertEqual(len(self.held['relations']),27)
        controls=json.loads((ROOT/'registry/review_controls.json').read_text())
        self.assertIn(a,[e['source_key'] for e in controls['entries'] if e['kind']=='deferred'])


B4_EXISTING184 = [{'method': 'name', 'source_key': 'ITEMS:Allium Flower', 'target': 'it:allium_flower'}, {'method': 'name', 'source_key': 'ITEMS:Amulet of the Nepenthes', 'target': 'it:amulet_of_the_nepenthes'}, {'method': 'name', 'source_key': 'ITEMS:Ancestral Root', 'target': 'it:ancestral_root'}, {'method': 'name', 'source_key': "ITEMS:Archer's Scroll", 'target': 'it:archers_scroll'}, {'method': 'name', 'source_key': "ITEMS:Bandit's Dagger", 'target': 'it:bandits_dagger'}, {'method': 'name', 'source_key': 'ITEMS:Birch Log', 'target': 'it:birch_log'}, {'method': 'name', 'source_key': 'ITEMS:Boar Hide', 'target': 'it:boar_hide'}, {'method': 'name', 'source_key': 'ITEMS:Boar Meat', 'target': 'it:boar_meat'}, {'method': 'name', 'source_key': 'ITEMS:Bone Dust', 'target': 'it:bone_dust'}, {'method': 'name', 'source_key': 'ITEMS:Bracelet of the Nepenthes', 'target': 'it:bracelet_of_the_nepenthes'}, {'method': 'name', 'source_key': 'ITEMS:Bracelet of the Shark', 'target': 'it:bracelet_of_the_shark'}, {'method': 'name', 'source_key': 'ITEMS:Christmas Mittens (2)', 'target': 'it:christmas_mittens_yellow'}, {'method': 'name', 'source_key': 'ITEMS:Christmas Mittens (3)', 'target': 'it:christmas_mittens_red'}, {'method': 'name', 'source_key': 'ITEMS:Colossus Pavise', 'target': 'it:colossus_pavise'}, {'method': 'name', 'source_key': 'ITEMS:Copper Ingot', 'target': 'it:copper_ingot'}, {'method': 'name', 'source_key': 'ITEMS:Corrupted Crystal', 'target': 'it:corrupted_crystal'}, {'method': 'name', 'source_key': 'ITEMS:Corrupted Spore', 'target': 'it:corrupted_spore'}, {'method': 'name', 'source_key': 'ITEMS:Crossbow of the Bandits', 'target': 'it:crossbow_of_the_bandits'}, {'method': 'name', 'source_key': 'ITEMS:Cursed Cloth', 'target': 'it:cursed_cloth'}, {'method': 'alias', 'source_key': 'ITEMS:Cursed Hoof Shard', 'target': 'it:shard_of_the_cursed_hoof'}, {'method': 'name', 'source_key': 'ITEMS:Dagger of Albal', 'target': 'it:dagger_of_albal'}, {'method': 'name', 'source_key': 'ITEMS:Elite Amulet', 'target': 'it:elite_amulet'}, {'method': 'name', 'source_key': 'ITEMS:Elite Bracelet', 'target': 'it:elite_bracelet'}, {'method': 'name', 'source_key': 'ITEMS:Elite Carapace', 'target': 'it:elite_carapace'}, {'method': 'name', 'source_key': 'ITEMS:Elite Gloves', 'target': 'it:elite_gloves'}, {'method': 'name', 'source_key': 'ITEMS:Enchanted Metal Piece', 'target': 'it:enchanted_metal_piece'}, {'method': 'name', 'source_key': 'ITEMS:Enchanted Twig', 'target': 'it:enchanted_twig'}, {'method': 'name', 'source_key': 'ITEMS:Essence of Gorbel', 'target': 'it:essence_of_gorbel'}, {'method': 'alias', 'source_key': 'ITEMS:Fallen Artifact', 'target': 'it:artifact_of_the_fallens'}, {'method': 'name', 'source_key': 'ITEMS:Fangs of Albal', 'target': 'it:fangs_of_albal'}, {'method': 'name', 'source_key': 'ITEMS:Flower of a Nepenthes', 'target': 'it:flower_of_a_nepenthes'}, {'method': 'name', 'source_key': 'ITEMS:Forgotten Shield', 'target': 'it:forgotten_shield'}, {'method': 'name', 'source_key': 'ITEMS:Four-Armed Halberd', 'target': 'it:four_armed_halberd'}, {'method': 'name', 'source_key': "ITEMS:Fragment of the Bear's Soul", 'target': 'it:fragment_of_the_bears_soul'}, {'method': 'name', 'source_key': 'ITEMS:Frost Dust', 'target': 'it:frost_dust'}, {'method': 'name', 'source_key': 'ITEMS:Frozen Amulet', 'target': 'it:frozen_amulet'}, {'method': 'name', 'source_key': 'ITEMS:Frozen Bracelet', 'target': 'it:frozen_bracelet'}, {'method': 'name', 'source_key': 'ITEMS:Frozen Gloves', 'target': 'it:frozen_gloves'}, {'method': 'name', 'source_key': 'ITEMS:Frozen Ring', 'target': 'it:frozen_ring'}, {'method': 'name', 'source_key': "ITEMS:Galiath's Axe", 'target': 'it:galiaths_axe'}, {'method': 'name', 'source_key': 'ITEMS:Glacial Amulet', 'target': 'it:glacial_amulet'}, {'method': 'name', 'source_key': 'ITEMS:Glacial Antenna', 'target': 'it:glacial_antenna'}, {'method': 'name', 'source_key': 'ITEMS:Glacial Essence', 'target': 'it:glacial_essence'}, {'method': 'name', 'source_key': 'ITEMS:Glacial Magic Shard', 'target': 'it:glacial_magic_shard'}, {'method': 'name', 'source_key': 'ITEMS:Glacial Ring', 'target': 'it:glacial_ring'}, {'method': 'name', 'source_key': 'ITEMS:Halberd of the Warden', 'target': 'it:halberd_of_the_warden'}, {'method': 'name', 'source_key': 'ITEMS:Hammer of the Colossus', 'target': 'it:hammer_of_the_colossus'}, {'method': 'name', 'source_key': 'ITEMS:Hard Glacial Hide', 'target': 'it:hard_glacial_hide'}, {'method': 'name', 'source_key': 'ITEMS:Heart of Nymbrea', 'target': 'it:heart_of_nymbrea'}, {'method': 'name', 'source_key': "ITEMS:Hunter's Quiver", 'target': 'it:hunters_quiver'}, {'method': 'alias', 'source_key': 'ITEMS:Ika Shell', 'target': 'it:ika_carapace'}, {'method': 'name', 'source_key': 'ITEMS:Iron Ore', 'target': 'it:iron_ore'}, {'method': 'name', 'source_key': 'ITEMS:Iron Quiver', 'target': 'it:iron_quiver'}, {'method': 'name', 'source_key': 'ITEMS:Leaf Fragments', 'target': 'it:leaf_fragments'}, {'method': 'name', 'source_key': 'ITEMS:Leg of a Spider', 'target': 'it:leg_of_a_spider'}, {'method': 'name', 'source_key': 'ITEMS:Lostvayne', 'target': 'it:lostvayne'}, {'method': 'name', 'source_key': "ITEMS:Mage's Scroll", 'target': 'it:mages_scroll'}, {'method': 'name', 'source_key': 'ITEMS:Magic Mycelium', 'target': 'it:magic_mycelium'}, {'method': 'name', 'source_key': 'ITEMS:Magic Staff of the Revenants', 'target': 'it:magic_staff_of_the_revenants'}, {'method': 'name', 'source_key': 'ITEMS:Magic Staff of the Ruins', 'target': 'it:magic_staff_of_the_ruins'}, {'method': 'name', 'source_key': 'ITEMS:Magic Wood Shard', 'target': 'it:magic_wood_shard'}, {'method': 'name', 'source_key': 'ITEMS:Metal Soul Piece', 'target': 'it:metal_soul_piece'}, {'method': 'name', 'source_key': 'ITEMS:Mountain Stag Hide', 'target': 'it:mountain_stag_hide'}, {'method': 'name', 'source_key': 'ITEMS:Nodachi Bow ★★', 'target': 'it:nodachi_bow_stars_2'}, {'method': 'name', 'source_key': 'ITEMS:Nodachi Bow ★★★', 'target': 'it:nodachi_bow_stars_3'}, {'method': 'name', 'source_key': 'ITEMS:Nodachi Bow ★★★★', 'target': 'it:nodachi_bow_stars_4'}, {'method': 'name', 'source_key': 'ITEMS:Nodachi Bow ★★★★★', 'target': 'it:nodachi_bow_stars_5'}, {'method': 'name', 'source_key': 'ITEMS:Nodachi Staff', 'target': 'it:nodachi_staff'}, {'method': 'name', 'source_key': 'ITEMS:Nodachi ★★', 'target': 'it:nodachi_stars_2'}, {'method': 'name', 'source_key': 'ITEMS:Nodachi ★★★', 'target': 'it:nodachi_stars_3'}, {'method': 'name', 'source_key': 'ITEMS:Nodachi ★★★★', 'target': 'it:nodachi_stars_4'}, {'method': 'name', 'source_key': 'ITEMS:Nodachi ★★★★★', 'target': 'it:nodachi_stars_5'}, {'method': 'name', 'source_key': 'ITEMS:Oak Log', 'target': 'it:oak_log'}, {'method': 'name', 'source_key': 'ITEMS:Piece of Spectral Mane', 'target': 'it:piece_of_spectral_mane'}, {'method': 'name', 'source_key': 'ITEMS:Putrefied Heart', 'target': 'it:putrefied_heart'}, {'method': 'name', 'source_key': 'ITEMS:Reinforced Skeleton Bone', 'target': 'it:reinforced_skeleton_bone'}, {'method': 'name', 'source_key': 'ITEMS:Rhitta', 'target': 'it:rhitta'}, {'method': 'name', 'source_key': 'ITEMS:Ring of Narax', 'target': 'it:ring_of_narax'}, {'method': 'name', 'source_key': 'ITEMS:Ring of Pumba', 'target': 'it:ring_of_pumba'}, {'method': 'name', 'source_key': 'ITEMS:Ring of the Fallen', 'target': 'it:ring_of_the_fallen'}, {'method': 'name', 'source_key': 'ITEMS:Ring of the Nepenthes', 'target': 'it:ring_of_the_nepenthes'}, {'method': 'name', 'source_key': 'ITEMS:Ring of the Shark', 'target': 'it:ring_of_the_shark'}, {'method': 'alias', 'source_key': "ITEMS:Sentinel's Mace", 'target': 'it:mace_of_the_sentinels'}, {'method': 'name', 'source_key': 'ITEMS:Shark Amulet', 'target': 'it:shark_amulet'}, {'method': 'name', 'source_key': 'ITEMS:Shark Carapace', 'target': 'it:shark_carapace'}, {'method': 'name', 'source_key': 'ITEMS:Shark Fang', 'target': 'it:shark_fang'}, {'method': 'name', 'source_key': 'ITEMS:Skeletal Sword', 'target': 'it:skeletal_sword'}, {'method': 'name', 'source_key': 'ITEMS:Skeleton Bone', 'target': 'it:skeleton_bone'}, {'method': 'name', 'source_key': 'ITEMS:Skull of a Wolf', 'target': 'it:skull_of_a_wolf'}, {'method': 'name', 'source_key': 'ITEMS:Slime Core', 'target': 'it:slime_core'}, {'method': 'name', 'source_key': 'ITEMS:Slime Jelly', 'target': 'it:slime_jelly'}, {'method': 'name', 'source_key': 'ITEMS:Small Purse', 'target': 'it:small_purse'}, {'method': 'name', 'source_key': 'ITEMS:Soul of the Herald', 'target': 'it:soul_of_the_herald'}, {'method': 'name', 'source_key': 'ITEMS:Soul of the Reaper', 'target': 'it:soul_of_the_reaper'}, {'method': 'name', 'source_key': 'ITEMS:Soul of the Ruins', 'target': 'it:soul_of_the_ruins'}, {'method': 'name', 'source_key': 'ITEMS:Soul of the Warden', 'target': 'it:soul_of_the_warden'}, {'method': 'name', 'source_key': 'ITEMS:Spectral Cloth', 'target': 'it:spectral_cloth'}, {'method': 'name', 'source_key': 'ITEMS:Spider Cloak', 'target': 'it:spider_cloak'}, {'method': 'name', 'source_key': 'ITEMS:Spider Cloth', 'target': 'it:spider_cloth'}, {'method': 'name', 'source_key': 'ITEMS:Spider Gloves', 'target': 'it:spider_gloves'}, {'method': 'name', 'source_key': 'ITEMS:Spider Ring', 'target': 'it:spider_ring'}, {'method': 'name', 'source_key': 'ITEMS:Spider Thread', 'target': 'it:spider_thread'}, {'method': 'name', 'source_key': "ITEMS:Swordsman's Scroll", 'target': 'it:swordsmans_scroll'}, {'method': 'name', 'source_key': 'ITEMS:Sylvan Bark', 'target': 'it:sylvan_bark'}, {'method': 'name', 'source_key': 'ITEMS:Sylvan Bow', 'target': 'it:sylvan_bow'}, {'method': 'name', 'source_key': 'ITEMS:Sylvan Bowstring', 'target': 'it:sylvan_bowstring'}, {'method': 'name', 'source_key': 'ITEMS:Sylvan Pavise', 'target': 'it:sylvan_pavise'}, {'method': 'name', 'source_key': 'ITEMS:Sylvan Staff', 'target': 'it:sylvan_staff'}, {'method': 'name', 'source_key': 'ITEMS:Sylve Sprout', 'target': 'it:sylve_sprout'}, {'method': 'name', 'source_key': 'ITEMS:Titan Bark', 'target': 'it:titan_bark'}, {'method': 'name', 'source_key': 'ITEMS:Wheat', 'target': 'it:wheat'}, {'method': 'name', 'source_key': 'ITEMS:Wheat Seeds', 'target': 'it:wheat_seeds'}, {'method': 'name', 'source_key': 'ITEMS:Wolf Fangs', 'target': 'it:wolf_fangs'}, {'method': 'name', 'source_key': 'ITEMS:Wolf Fur', 'target': 'it:wolf_fur'}, {'method': 'name', 'source_key': 'ITEMS:Wood Heart', 'target': 'it:wood_heart'}, {'method': 'name', 'source_key': 'ITEMS:Worn Leather', 'target': 'it:worn_leather'}, {'method': 'alias', 'source_key': 'ITEMS:紫紅球花種子', 'target': 'it:allium_seed'}, {'method': 'external', 'source_key': 'equip:1449', 'target': 'it:ring_of_narax'}, {'method': 'external', 'source_key': 'equip:1569', 'target': 'it:sylvan_bow'}, {'method': 'external', 'source_key': 'equip:1730', 'target': 'it:crossbow_of_the_bandits'}, {'method': 'external', 'source_key': 'equip:1770', 'target': 'it:bandits_dagger'}, {'method': 'external', 'source_key': 'equip:2476', 'target': 'it:ring_of_pumba'}, {'method': 'external', 'source_key': 'equip:2484', 'target': 'it:ring_of_the_fallen'}, {'method': 'external', 'source_key': 'equip:2540', 'target': 'it:sylvan_pavise'}, {'method': 'external', 'source_key': 'equip:2545', 'target': 'it:forgotten_shield'}, {'method': 'external', 'source_key': 'equip:2570', 'target': 'it:sylvan_staff'}, {'method': 'external', 'source_key': 'equip:2572', 'target': 'it:magic_staff_of_the_ruins'}, {'method': 'external', 'source_key': 'equip:2605', 'target': 'it:skeletal_sword'}, {'method': 'external', 'source_key': 'equip:2606', 'target': 'it:hammer_of_the_colossus'}, {'method': 'external', 'source_key': 'equip:2616', 'target': 'it:halberd_of_the_warden'}, {'method': 'external', 'source_key': 'equip:2618', 'target': 'it:mace_of_the_sentinels'}, {'method': 'name', 'source_key': 'potions:Boar Meat', 'target': 'it:boar_meat'}, {'method': 'external', 'source_key': 'props:1834', 'target': 'it:wheat'}, {'method': 'external', 'source_key': 'props:1838', 'target': 'it:allium_flower'}, {'method': 'external', 'source_key': 'props:1957', 'target': 'it:boar_meat'}, {'method': 'external', 'source_key': 'props:2119', 'target': 'it:oak_log'}, {'method': 'external', 'source_key': 'props:2125', 'target': 'it:birch_log'}, {'method': 'external', 'source_key': 'props:2156', 'target': 'it:small_purse'}, {'method': 'external', 'source_key': 'props:2157', 'target': 'it:soul_of_the_ruins'}, {'method': 'external', 'source_key': 'props:2158', 'target': 'it:spider_thread'}, {'method': 'external', 'source_key': 'props:2166', 'target': 'it:cursed_cloth'}, {'method': 'external', 'source_key': 'props:2170', 'target': 'it:putrefied_heart'}, {'method': 'external', 'source_key': 'props:2172', 'target': 'it:corrupted_spore'}, {'method': 'external', 'source_key': 'props:2173', 'target': 'it:corrupted_crystal'}, {'method': 'external', 'source_key': 'props:2174', 'target': 'it:boar_hide'}, {'method': 'external', 'source_key': 'props:2176', 'target': 'it:wolf_fangs'}, {'method': 'external', 'source_key': 'props:2177', 'target': 'it:fangs_of_albal'}, {'method': 'external', 'source_key': 'props:2179', 'target': 'it:slime_jelly'}, {'method': 'external', 'source_key': 'props:2180', 'target': 'it:slime_core'}, {'method': 'external', 'source_key': 'props:2181', 'target': 'it:essence_of_gorbel'}, {'method': 'external', 'source_key': 'props:2182', 'target': 'it:mountain_stag_hide'}, {'method': 'external', 'source_key': 'props:2183', 'target': 'it:worn_leather'}, {'method': 'external', 'source_key': 'props:2186', 'target': 'it:heart_of_nymbrea'}, {'method': 'external', 'source_key': 'props:2187', 'target': 'it:frost_dust'}, {'method': 'external', 'source_key': 'props:2188', 'target': 'it:glacial_magic_shard'}, {'method': 'external', 'source_key': 'props:2189', 'target': 'it:hard_glacial_hide'}, {'method': 'external', 'source_key': 'props:2190', 'target': 'it:fragment_of_the_bears_soul'}, {'method': 'external', 'source_key': 'props:2191', 'target': 'it:magic_wood_shard'}, {'method': 'external', 'source_key': 'props:2192', 'target': 'it:skeleton_bone'}, {'method': 'external', 'source_key': 'props:2194', 'target': 'it:bone_dust'}, {'method': 'external', 'source_key': 'props:2195', 'target': 'it:reinforced_skeleton_bone'}, {'method': 'external', 'source_key': 'props:2196', 'target': 'it:magic_mycelium'}, {'method': 'external', 'source_key': 'props:2197', 'target': 'it:sylve_sprout'}, {'method': 'external', 'source_key': 'props:2198', 'target': 'it:enchanted_twig'}, {'method': 'external', 'source_key': 'props:2199', 'target': 'it:wood_heart'}, {'method': 'external', 'source_key': 'props:2200', 'target': 'it:sylvan_bowstring'}, {'method': 'external', 'source_key': 'props:2201', 'target': 'it:sylvan_bark'}, {'method': 'external', 'source_key': 'props:2202', 'target': 'it:ancestral_root'}, {'method': 'external', 'source_key': 'props:2203', 'target': 'it:titan_bark'}, {'method': 'external', 'source_key': 'props:2204', 'target': 'it:shark_carapace'}, {'method': 'external', 'source_key': 'props:2205', 'target': 'it:spider_cloth'}, {'method': 'external', 'source_key': 'props:2206', 'target': 'it:piece_of_spectral_mane'}, {'method': 'external', 'source_key': 'props:2207', 'target': 'it:shard_of_the_cursed_hoof'}, {'method': 'external', 'source_key': 'props:2208', 'target': 'it:spectral_cloth'}, {'method': 'external', 'source_key': 'props:2209', 'target': 'it:leaf_fragments'}, {'method': 'external', 'source_key': 'props:2210', 'target': 'it:artifact_of_the_fallens'}, {'method': 'external', 'source_key': 'props:2214', 'target': 'it:soul_of_the_reaper'}, {'method': 'external', 'source_key': 'props:2215', 'target': 'it:soul_of_the_herald'}, {'method': 'external', 'source_key': 'props:2216', 'target': 'it:soul_of_the_warden'}, {'method': 'external', 'source_key': 'props:2218', 'target': 'it:metal_soul_piece'}, {'method': 'external', 'source_key': 'props:2220', 'target': 'it:enchanted_metal_piece'}, {'method': 'external', 'source_key': 'props:2224', 'target': 'it:ika_carapace'}, {'method': 'external', 'source_key': 'props:2392', 'target': 'it:iron_ore'}, {'method': 'external', 'source_key': 'props:2399', 'target': 'it:copper_ingot'}]

class RegistryB4Candidates(unittest.TestCase):
    @staticmethod
    def source(k,name='Example',**kw):
        return dict(source_key=k,name=name,type='it',candidates=[],external_id=[],record_class='entity_source',**kw)
    @staticmethod
    def edge(a,b,status='confirmed'):
        return dict(a=a,b=b,status=status,decision_ids=['fixture'],reasons=['decision'])
    def bundle(self,rows,edges=(),records=None,ids=(),errors=()):
        from registry_reports import id_candidates
        if records is None:records=[dict(source_key=r['source_key'],status='unresolved',target=None,method='name') for r in rows]
        return id_candidates(rows,ids,edges,records,errors)

    def test_B4_I01_existing_active(self):
        """B4-I01-existing-active"""
        rows=json.loads(registry_fixture_file('registry_sources.json').read_text());rep=json.loads(registry_fixture_file('registry_identity.json').read_text());ids=json.loads((ROOT/'registry/ids.json').read_text())
        b=self.bundle(rows,rep['relations'],rep['records'],ids)
        actual=[{k:x[k] for k in ('source_key','target','method')} for x in b['source_destinations'] if x['status']=='existing']
        original={x['source_key'] for x in B4_EXISTING184}
        self.assertEqual([x for x in actual if x['source_key'] in original],B4_EXISTING184)
        # G2: every other source is bound by its own key or catalog number, never by name.
        added=[x for x in actual if x['source_key'] not in original]
        self.assertEqual((len(added),{x['method'] for x in added}),(2259,{'external'}))
        external={e['kind']+':'+e['id']:v['id'] for v in ids for e in v.get('external',[])}
        for x in added:
            kind=x['source_key'].split(':',1)[0]
            key=x['source_key'] if kind in ('equip','props') else 'source:'+x['source_key']
            self.assertEqual(external[key],x['target'])
        for key in ('ITEMS:Allium Flower','ITEMS:Boar Meat','potions:Boar Meat'):self.assertIsNone(next(x for x in b['source_destinations'] if x['source_key']==key)['suggested_id'])

    def test_G2_source_binding(self):
        """Same-name sources stay separate; stale or shared bindings are errors."""
        from build_registry import binding_errors, resolve
        rows=[self.source(k,name='Same') for k in ('npcs:a','npcs:b','npcs:new')]
        ids=[dict(id='it:same_'+k,name='Same',status='active',external=[dict(kind='source',id='npcs:'+k,sid='fixture')]) for k in 'ab']
        self.assertEqual([resolve(r,ids,[],[])['target'] for r in rows],['it:same_a','it:same_b',None])
        self.assertEqual(resolve(rows[2],ids,[],[])['status'],'ambiguous')
        observation=dict(rows[0],record_class='attribute_observation')
        self.assertEqual(resolve(observation,ids,[],[])['status'],'ambiguous')
        self.assertEqual(binding_errors(rows,ids),[])
        self.assertEqual([e['reason'] for e in binding_errors(rows[1:],ids)],['missing_bound_source'])
        ids[1]['external'].append(dict(kind='source',id='npcs:a',sid='fixture'))
        self.assertEqual([e['reason'] for e in binding_errors(rows,ids)],['conflicting_source_binding'])

    def test_G2_contested_observation(self):
        """M01: an observation must not take another identity through its display name."""
        from build_registry import contested_names
        report=json.loads(registry_fixture_file('registry_identity.json').read_text())
        rows={r['source_key']:r for r in json.loads(registry_fixture_file('registry_sources.json').read_text())}
        records={r['source_key']:r for r in report['records']}
        smith='npcs:F2:["第 2 層 - 烏爾巴斯鐵匠'
        self.assertEqual((records[smith+' (2)",109,-412]']['target'],records[smith+'",76,-427]']['target']),('np:f2_zh_004','np:f2_zh_005'))
        contested={'zhnames:npcs:name:第 2 層 - 烏爾巴斯鐵匠 (2)':['np:f2_zh_004','np:f2_zh_005'],
                   'zhnames:npcs:name:Reinforced Tools Merchant':['np:f2_zh_001','np:reinforced_tools_merchant'],
                   'zhnames:quests:name:The Assault':['qu:f3_zh_013','qu:the_assault'],
                   'zhnames:sets:name:Water Harpies Set':['st:water_harpies_set','st:zh_015']}
        self.assertEqual({k:r['id_candidates'] for k,r in records.items() if r['status']=='ambiguous'},contested)
        for key in contested:self.assertIsNone(records[key]['target'])
        # Independent sweep by every recorded name, without using report relations.
        owners={}
        for key,row in rows.items():
            if row['record_class']=='entity_source' and records[key]['target']:
                for name in row['names']:owners.setdefault((row['type'],norm(name)),set()).add(records[key]['target'])
        for key,row in rows.items():
            if row['record_class']!='entity_source' and records[key]['status']=='resolved':
                found=set().union(*(owners.get((row['type'],norm(name)),set()) for name in row['names']))
                self.assertLessEqual(found,{records[key]['target']},key)
        # Entities, confirmed and rejected links keep their result; an open link does not.
        observation=dict(self.source('gamestats:1'),record_class='attribute_observation')
        items=[observation,self.source('ITEMS:a'),self.source('ITEMS:b')]
        for status,expected in (('candidate','ambiguous'),('confirmed','ambiguous'),('rejected','resolved')):
            made=[dict(source_key=k,status='resolved',method='name',target=t,id_candidates=[t]) for k,t in (('gamestats:1','it:a'),('ITEMS:a','it:a'),('ITEMS:b','it:b'))]
            contested_names(made,items,[self.edge('gamestats:1','ITEMS:b',status)])
            self.assertEqual([r['status'] for r in made],[expected,'resolved','resolved'],status)
        made=[dict(source_key=k,status='resolved',method='name',target=t,id_candidates=[t]) for k,t in (('gamestats:1','it:a'),('ITEMS:a','it:a'),('ITEMS:b','it:b'))]
        contested_names(made,items,[self.edge('gamestats:1','ITEMS:a'),self.edge('gamestats:1','ITEMS:b','candidate')])
        self.assertEqual(made[0]['status'],'resolved')

    def test_B4_I02_direct_group(self):
        """B4-I02-direct-group; held integration completed at D1."""
        from itertools import combinations
        for n in (2,3):
            rows=[self.source(str(i)) for i in range(n)];b=self.bundle(rows,[self.edge(a['source_key'],c['source_key']) for a,c in combinations(rows,2)])
            self.assertEqual(len(b['candidates']),1);self.assertEqual(len(b['candidates'][0]['members']),n)
        rows=[self.source('a'),self.source('b')];records=[dict(source_key=x['source_key'],status='resolved',target='it:example',method='name') for x in rows]
        b=self.bundle(rows,[self.edge('a','b')],records,[dict(id='it:example',status='active')]);self.assertEqual(len(b['existing']),1);self.assertEqual(b['candidates'],[])

    def test_B4_I03_no_transitivity(self):
        """B4-I03-no-transitivity"""
        rows=[self.source(x) for x in 'abc'];edges=[self.edge('a','b'),self.edge('b','c')]
        for extra in ([],[self.edge('a','c','rejected')]):
            b=self.bundle(rows,edges+extra);self.assertEqual(len(b['group_review_required']),1);self.assertEqual(b['candidates'],[])
            self.assertEqual(len(edges),2)
        b=self.bundle(rows,[self.edge('a','b','candidate')]);self.assertEqual(len(b['candidates']),3)

    def test_B4_I04_status_conflict(self):
        """B4-I04-status-conflict"""
        rows=[self.source('a'),self.source('b')];edge=[self.edge('a','b')]
        rec=[dict(source_key=k,status='resolved',target='it:'+k,method='name') for k in 'ab']
        b=self.bundle(rows,edge,rec,[dict(id='it:'+k,status='active') for k in 'ab']);self.assertEqual(len(b['group_review_required']),1);self.assertEqual(b['candidates'],[])
        for status in ('ambiguous','resolved'):
            b=self.bundle(rows,edge,[dict(source_key=k,status=status,target='it:inactive' if status=='resolved' else None) for k in 'ab'],[dict(id='it:inactive',status='retired')]);self.assertEqual(b['candidates'],[])
        rows[1]['type']='np';self.assertEqual(self.bundle(rows,edge)['candidates'],[])
        self.assertEqual(self.bundle([self.source('a')],errors=[dict(code='E4')])['candidates'],[])
        obs=self.source('b');obs['record_class']='attribute_observation'
        b=self.bundle([self.source('a'),obs,self.source('c')],[self.edge('a','b'),self.edge('b','c')]);self.assertEqual([len(g['members']) for g in b['groups']],[1,1])

    def test_B4_I05_deterministic(self):
        """B4-I05-deterministic"""
        rows=[self.source(x) for x in 'cba'];ids=[dict(id='it:example',status='retired')]
        a=self.bundle(rows,ids=ids);b=self.bundle(list(reversed(rows)),ids=list(reversed(ids)))
        self.assertEqual(json.dumps(a,sort_keys=True),json.dumps(b,sort_keys=True));proposals=[g['suggested_id'] for g in a['candidates']]
        self.assertEqual(len(proposals),len(set(proposals)));self.assertNotIn('it:example',proposals)

    def test_B4_I06_conservation(self):
        """B4-I06-conservation"""
        rows=json.loads(registry_fixture_file('registry_sources.json').read_text());rep=json.loads(registry_fixture_file('registry_identity.json').read_text());ids=json.loads((ROOT/'registry/ids.json').read_text())
        b=self.bundle(rows,rep['relations'],rep['records'],ids);expected={r['source_key'] for r in rows if r['record_class']=='entity_source'}
        keys=[r['source_key'] for r in b['source_destinations']];self.assertEqual(len(keys),len(set(keys)));self.assertEqual(set(keys),expected)
        self.assertEqual(sum(b['summary']['by_source_status'].values()),len(expected))
        # Independently decode every Markdown JSON section, not a renderer-derived subset.
        import copy,re
        complete=json.loads(registry_fixture_file('registry_id_candidates.json').read_text())
        markdown=registry_fixture_file('registry_id_candidates.md').read_text()
        section_pattern=r'^## ([^\n]+)\n\n```json\n(.*?)\n```\n'
        def assert_equivalent(text):
            sections=re.findall(section_pattern,text,re.M|re.S)
            self.assertEqual(len(sections),len({name for name,payload in sections}))
            decoded={name:json.loads(payload) for name,payload in sections}
            self.assertEqual(set(decoded),set(complete))
            # Type-sensitive full comparison also distinguishes JSON true from 1.
            self.assertTrue(json.dumps(decoded,ensure_ascii=False,sort_keys=True)==
                            json.dumps(complete,ensure_ascii=False,sort_keys=True),
                            'M2 complete recursive JSON/Markdown mismatch')
        assert_equivalent(markdown)
        held=next(g for g in complete['groups'] if set(g['group_key'])=={'ITEMS:Violet Broken Fragments','props:2211'})
        self.assertEqual(held['status'],'held_deferred');self.assertTrue(held['decision_ids']);self.assertTrue(held['name_basis'])
        self.assertEqual(len(held['members']),2)
        for member in held['members']:self.assertTrue(member['decision_ids'])
        groups_pattern=r'^## groups\n\n```json\n.*?\n```\n'
        missing_groups=re.sub(groups_pattern,'',markdown,count=1,flags=re.M|re.S)
        with self.assertRaises(AssertionError):assert_equivalent(missing_groups)
        print('M2 omitted groups section caught')
        # Every held-group field, and every member field, must survive rendering.
        for location,fields in (('group',list(held)),('member',list(held['members'][0]))):
            for field in fields:
                groups=copy.deepcopy(complete['groups'])
                target=next(g for g in groups if g['group_key']==held['group_key'])
                del (target if location=='group' else target['members'][0])[field]
                replacement='## groups\n\n```json\n'+json.dumps(groups,ensure_ascii=False,sort_keys=True,indent=2)+'\n```\n'
                mutant=re.sub(groups_pattern,lambda match:replacement,markdown,count=1,flags=re.M|re.S)
                with self.assertRaises(AssertionError):assert_equivalent(mutant)
                print('M2 omitted',location,field,'caught')


B4_CONTROLS9 = [('ITEMS:Unknown Logs', '3fbab7698420094d335ae2389d6aaeb290de9772574d0211b8dd9403edc4dd26'), ('ITEMS:Ika Armour Set', '69695a02c7a3d3c99ccd991fa73bb73229ec638705757fd42bfd6728b231da3a'), ('ITEMS:Pickaxe', 'e0ded125ea4254fef05a47039ba8e7acb2178ed8e524fc4157d8d6c0ce642721'), ('ITEMS:Cursed Skeleton Mage Staff', '4bc1cf64394685611a18eb8dd0d17bd4550fef5fa000d4c0bb2d621e5c5cf017'), ('ITEMS:Cursed Skeleton Shaman Staff', '77e00f10c22cb64c12d24e213c8294ca439485bef2ff4df570e4c607f05a3333'), ('ITEMS:Curved Bow', '8414959cd30ac28527ac01b4c14e464e7e812416fe723f6c7e1e807112745712'), ('ITEMS:Dague glacé', '6ee41c843c0580fa51dabdb0195c6cb0e2ff26de3ccaf308382297fb81656990'), ('ITEMS:Sylvan Shaman Staff', '2780b3d8eeaf01cf0907edc001463ac4d6ab5ea3d758289c235b05c91f1faac8'), ('ITEMS:Violet Broken Fragments', '9473927ec0d2bd1cafd4c28879f78d15b18bec767f39c4e8517ae055bf96f468')]

class RegistryB4Controls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import registry_inventory as inv
        loaded=json.loads(subprocess.run(['node',str(ROOT/'tools/check_refs_load.js'),str(ROOT)],capture_output=True,check=True).stdout)
        cls.rows=inv.inventory(loaded['data'],json.loads((ROOT/'registry/pins.json').read_text()))
        cls.controls=json.loads((ROOT/'registry/review_controls.json').read_text())
        cls.ids=json.loads((ROOT/'registry/ids.json').read_text());cls.aliases=json.loads((ROOT/'registry/aliases.json').read_text());cls.decisions=json.loads((ROOT/'registry/decisions.json').read_text())
    def apply(self,controls=None,rows=None,records=()):
        import copy
        from registry_inventory import apply_review_controls
        rows=copy.deepcopy(self.rows if rows is None else rows)
        return rows,apply_review_controls(rows,self.controls if controls is None else controls,records)

    def test_B4_X01_three_exact(self):
        """B4-X01-three-exact"""
        from registry_reports import id_candidates
        self.assertEqual([(e['source_key'],e['source_fingerprint']) for e in self.controls['entries']],B4_CONTROLS9)
        rows,errors=self.apply();self.assertEqual(errors,[])
        excluded={k for k,h in B4_CONTROLS9[:3]};self.assertEqual({r['source_key'] for r in rows if r.get('id_eligibility')=='excluded_placeholder'},excluded)
        records=[dict(source_key=r['source_key'],status='unresolved',target=None,method='name') for r in rows]
        b=id_candidates(rows,self.ids,[],records)
        self.assertFalse(excluded & {m['source_key'] for g in b['groups'] for m in g['members']})
        self.assertTrue(excluded<={r['source_key'] for r in rows})

    def test_B4_X02_fail_closed(self):
        """B4-X02-fail-closed"""
        import copy
        for kind in ('missing','duplicate','hash','kind','active','raw'):
            controls=copy.deepcopy(self.controls);rows=copy.deepcopy(self.rows);records=[]
            if kind=='missing':controls['entries'][0]['source_key']='ITEMS:not-present'
            elif kind=='duplicate':controls['entries'].append(copy.deepcopy(controls['entries'][0]))
            elif kind=='hash':controls['entries'][0]['source_fingerprint']='0'*64
            elif kind=='kind':controls['entries'][0]['kind']='unapproved'
            elif kind=='active':records=[dict(source_key=controls['entries'][0]['source_key'],status='resolved',target='it:any')]
            elif kind=='raw':next(x for x in rows if x['source_key']==controls['entries'][0]['source_key'])['source_fingerprint']='f'*64
            _,errors=self.apply(controls,rows,records);self.assertTrue(any(e['code']=='E4' for e in errors));print('B4-X02 mutant',kind,'caught E4')

    def test_B4_X03_no_name_filter(self):
        """B4-X03-no-name-filter"""
        from registry_reports import id_candidates
        original=next(r for r in self.rows if r['source_key']==B4_CONTROLS9[0][0]);clone=dict(original,source_key='ITEMS:real-other-key');rows,errors=self.apply(rows=[*self.rows,clone]);self.assertEqual(errors,[])
        self.assertNotIn('id_eligibility',next(r for r in rows if r['source_key']==clone['source_key']))
        records=[dict(source_key=r['source_key'],status='unresolved',target=None,method='name') for r in rows]
        b=id_candidates(rows,[],[],records);self.assertIn(clone['source_key'],{m['source_key'] for g in b['candidates'] for m in g['members']})
        controls=dict(self.controls,entries=[]);rows,errors=self.apply(controls);self.assertEqual(errors,[])
        b=id_candidates(rows,[],[],records);self.assertTrue({k for k,h in B4_CONTROLS9[:3]}<={m['source_key'] for g in b['candidates'] for m in g['members']});print('B4-X03 removed-controls mutant detected: all three return to candidates')

    def test_B4_X04_reference_coverage(self):
        """B4-X04-reference-coverage"""
        import tempfile,shutil
        # Both references and original task text remain byte-identical; isolated deletion must fail.
        with tempfile.TemporaryDirectory() as tmp:
            tmp=Path(tmp);copy=tmp/'repo';copy_registry_inputs(copy)
            cmd=[sys.executable,str(copy/'tools/check_refs.py'),'--root',str(copy),'--out',str(tmp/'base')]
            good=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(good.returncode,0,good.stderr)
            with (copy/'data.js').open('a') as f:f.write("\n;delete window.SAO.ITEMS['Unknown Logs'];\n")
            cmd[-1]=str(tmp/'mutant');bad=subprocess.run(cmd,capture_output=True,text=True);self.assertNotEqual(bad.returncode,0,bad.stdout)
            print('B4-X04 delete true quest target mutant exit',bad.returncode,bad.stdout)

    def test_B4_X05_deferred(self):
        """B4-X05-deferred"""
        from build_registry import resolve
        from registry_reports import id_candidates
        rows,errors=self.apply();self.assertEqual(errors,[])
        records=[dict(source_key=r['source_key'],**resolve(r,self.ids,self.aliases,[])) for r in rows]
        edges=build_edges(rows,self.decisions);b=id_candidates(rows,self.ids,edges,records)
        dest={r['source_key']:r for r in b['source_destinations']}
        for k,h in B4_CONTROLS9[3:]:self.assertEqual(dest[k]['status'],'held_deferred');self.assertIsNone(dest[k]['suggested_id'])
        self.assertEqual(dest['props:2211']['status'],'held_deferred')
        rec={r['source_key']:r for r in records}
        for k in ('ITEMS:Dague glacé','gameinfo:name:Dague glacé'):self.assertEqual((rec[k]['status'],rec[k]['target']),('unresolved',None))
        self.assertNotEqual(dest['ITEMS:Allium Flower']['status'],'held_deferred')



class RegistryB5(unittest.TestCase):
    """S15-B5 uses fresh production inputs; mutations never touch the cache."""
    @classmethod
    def setUpClass(cls):
        fixture = registry_build_fixture()
        cls.fixture_root = fixture['root']
        cls.rows = json.loads((cls.fixture_root/'build/registry_sources.json').read_text())
        cls.baseline = json.loads((cls.fixture_root/'build/registry_identity.json').read_text())
        cls.data = {name: json.loads((cls.fixture_root/'registry'/f'{name}.json').read_text())
                    for name in ('ids','aliases','decisions','sources','policy','review_controls')}

    def _case(self, test_id, **params):
        print('B5_SUBTEST '+json.dumps(dict(test_id=test_id, params=params), ensure_ascii=False))
        return self.subTest(test_id=test_id, **params)

    def _report(self, decisions=None, controls=None, rows=None):
        import copy
        data = copy.deepcopy(self.data)
        if decisions is not None: data['decisions'] = copy.deepcopy(decisions)
        if controls is not None: data['review_controls'] = copy.deepcopy(controls)
        validate('decisions', data['decisions'])
        return build_report(copy.deepcopy(self.rows if rows is None else rows), **data)

    def _decision(self, a, b, relation='same'):
        import copy
        d = copy.deepcopy(self.data['decisions'][0])
        d['id'] = 'b5-placeholder-conflict'
        d['relations'] = [dict(a=a, b=b, relation=relation)]
        validate('decisions', [d])
        return d

    def _evidence_consistent(self, report):
        edges = {pair(e['a'],e['b']): e for e in report['relations']}
        for ev in report['manual_pair_evidence']:
            edge = edges[pair(ev['a'],ev['b'])]
            self.assertEqual(edge['status'], 'confirmed')
            self.assertIn(ev['decision_id'], edge['decision_ids'])

    def _no_decision_evidence(self, report, decision_id):
        self.assertFalse(any(decision_id in e['decision_ids'] for e in report['relations']))
        self.assertFalse(any(ev['decision_id']==decision_id for ev in report['manual_pair_evidence']))
        self._evidence_consistent(report)

    def _conflict(self, report, decision, keys):
        errors = [e for e in report['errors'] if e['reason']=='placeholder_decision_conflict']
        expected = [dict(code='E4', reason='placeholder_decision_conflict',
                        refs=[decision['id'], decision['relations'][0]['a'],
                              decision['relations'][0]['b'], key]) for key in keys]
        self.assertEqual(sorted(errors,key=lambda e:e['refs']), sorted(expected,key=lambda e:e['refs']))
        self._no_decision_evidence(report, decision['id'])

    def _cli(self, decisions):
        import tempfile, shutil, os, hashlib
        validate('decisions', decisions)
        with tempfile.TemporaryDirectory(prefix='registry-b5-cli-') as tmp:
            root = Path(tmp)/'repo'
            # Copy the existing fixture's immutable snapshot, excluding generated outputs.
            shutil.copytree(self.fixture_root, root, copy_function=shutil.copyfile,
                            ignore=shutil.ignore_patterns('build','__pycache__'))
            for directory, dirs, files in os.walk(root): os.chmod(directory,0o755)
            self.assertFalse((root/'build').exists())
            (root/'registry/decisions.json').write_text(json.dumps(decisions,ensure_ascii=False),encoding='utf-8')
            cmd = [sys.executable,'-I',str(root/'tools/build_registry.py')]
            completed = subprocess.run(cmd,cwd=root,capture_output=True,text=True,encoding='utf-8')
            artifact = root/'build/registry_identity.json'
            self.assertTrue(artifact.is_file(),completed.stdout+completed.stderr)
            report = json.loads(artifact.read_text())
            print('B5_CLI '+json.dumps(dict(command=cmd,cwd=str(root),stdout=completed.stdout,
                  stderr=completed.stderr,exit=completed.returncode,errors=report['errors'],
                  summary=report['summary'],artifact_sha256=hashlib.sha256(artifact.read_bytes()).hexdigest()),ensure_ascii=False))
            self.assertEqual(completed.returncode,1,completed.stdout+completed.stderr)
            return report

    def test_TD_A_01_placeholder_a_cli(self):
        """TD-A-01: real production CLI, exact conflict refs and exit1."""
        d = self._decision('ITEMS:Pickaxe','ITEMS:Allium Flower')
        report = self._cli([*self.data['decisions'],d])
        self._conflict(report,d,['ITEMS:Pickaxe'])

    def test_TD_A_02_placeholder_b(self):
        """TD-A-02"""
        d = self._decision('ITEMS:Allium Flower','ITEMS:Pickaxe')
        self._conflict(self._report([*self.data['decisions'],d]),d,['ITEMS:Pickaxe'])

    def test_TD_A_03_both_placeholders(self):
        """TD-A-03"""
        d = self._decision('ITEMS:Pickaxe','ITEMS:Ika Armour Set')
        self._conflict(self._report([*self.data['decisions'],d]),d,
                       ['ITEMS:Pickaxe','ITEMS:Ika Armour Set'])

    def test_TD_A_04_swapped_endpoints(self):
        """TD-A-04"""
        for a,b in [('ITEMS:Pickaxe','ITEMS:Allium Flower'),('ITEMS:Allium Flower','ITEMS:Pickaxe')]:
            with self._case('TD-A-04',a=a,b=b):
                d = self._decision(a,b)
                self._conflict(self._report([*self.data['decisions'],d]),d,['ITEMS:Pickaxe'])

    def test_TD_A_05_three_relations(self):
        """TD-A-05: one method, exactly three relation subTests."""
        for relation in ('same','different','unconfirmed'):
            with self._case('TD-A-05',relation=relation):
                d = self._decision('ITEMS:Pickaxe','ITEMS:Allium Flower',relation)
                self._conflict(self._report([*self.data['decisions'],d]),d,['ITEMS:Pickaxe'])

    def test_TD_A_06_invalid_controls(self):
        """TD-A-06"""
        import copy
        d = self._decision('ITEMS:Pickaxe','ITEMS:Allium Flower')
        for mutation,reason in [('stale','stale_source_fingerprint'),('schema','review_controls_schema')]:
            with self._case('TD-A-06',mutation=mutation):
                controls = copy.deepcopy(self.data['review_controls'])
                e = next(x for x in controls['entries'] if x['source_key']=='ITEMS:Pickaxe')
                if mutation=='stale': e['source_fingerprint']='0'*64
                else: e['kind']='invalid-kind'
                report = self._report([*self.data['decisions'],d],controls)
                self.assertTrue(any(e['code']=='E4' and e['reason']==reason for e in report['errors']))
                self.assertFalse(any(e['reason']=='placeholder_decision_conflict' for e in report['errors']))
                print('B5_CONTROL_FAILURE '+json.dumps(dict(mutation=mutation,errors=report['errors']),ensure_ascii=False))

    def test_TD_A_07_ordinary_and_deferred(self):
        """TD-A-07"""
        report = self._report()
        self.assertEqual(report['errors'],[])
        edges = {pair(e['a'],e['b']):e for e in report['relations']}
        expected = [('ITEMS:Cursed Skeleton Mage Staff','ITEMS:Cursed Skeleton Shaman Staff','rejected'),
                    ('ITEMS:Cursed Skeleton Mage Staff','equip:2579','candidate'),
                    ('ITEMS:Cursed Skeleton Shaman Staff','equip:2592','candidate'),
                    ('ITEMS:Cursed Skeleton Shaman Staff','equip:2717','candidate'),
                    ('ITEMS:Violet Broken Fragments','props:2211','confirmed')]
        for a,b,status in expected: self.assertEqual(edges[pair(a,b)]['status'],status)
        self.assertEqual(edges[pair('ITEMS:Dague glacé','gameinfo:name:Dague glacé')]['status'],'confirmed')
        records = {r['source_key']:r for r in report['records']}
        for key in ('ITEMS:Dague glacé','gameinfo:name:Dague glacé'):
            self.assertEqual((records[key]['status'],records[key]['target']),('unresolved',None))
        self._evidence_consistent(report)

    def test_TD_A_08_formal_isolation_and_evidence(self):
        """TD-A-08"""
        report = self._report()
        self.assertEqual(report['errors'],[])
        self.assertEqual(report['summary']['resolution'],dict(resolved=2787,ambiguous=4,unresolved=1207))  # D3/D4 2026-12-27: +20 IDs (D3 gaps); Training Dagger (2) icon row resolves (+1), 2 new pin records unresolved (+2 records); pins 2484/1448 add 8 candidate pairs, 1448 turns 2 candidates confirmed
        self.assertEqual(report['summary']['relations'],dict(candidate=2111,confirmed=448,rejected=451))  # D3/D4 2026-12-27: +20 IDs (D3 gaps); Training Dagger (2) icon row resolves (+1), 2 new pin records unresolved (+2 records); pins 2484/1448 add 8 candidate pairs, 1448 turns 2 candidates confirmed
        self.assertEqual(len(report['W7_excluded_placeholder']),383)
        placeholders = {'ITEMS:Pickaxe','ITEMS:Ika Armour Set','ITEMS:Unknown Logs'}
        for edge in report['relations']: self.assertFalse(placeholders.intersection((edge['a'],edge['b'])))
        for ev in report['manual_pair_evidence']: self.assertFalse(placeholders.intersection((ev['a'],ev['b'])))
        self._evidence_consistent(report)


    HELD_ID = 'owner-2026-12-08-f1-held-provisional-review'
    EXPECTED_SCOPE = 'ed19fb876efc7c735e838fa33f21b71e65aabbc58c9311036170593e5db2de46'

    def _held(self, decisions):
        return next(d for d in decisions if d['id']==self.HELD_ID)

    def _reference_scope(self, decisions):
        import hashlib
        # Independent contract oracle: serialize each sorted triple separately.
        triples = [(r['a'],r['b'],r['relation']) for d in decisions if d['id']==self.HELD_ID
                   for r in d['relations']]
        text = '['+','.join(json.dumps(list(t),ensure_ascii=False,separators=(',',':'))
                            for t in sorted(triples))+']'
        return hashlib.sha256(text.encode('utf-8')).hexdigest(),len(triples)

    def _scope_report(self, decisions):
        validate('decisions', decisions)
        return self._direct_scope_report(decisions)

    def _direct_scope_report(self, decisions):
        import copy
        # Real production rows in a closed, isolated subgraph. Keep every decision
        # and all other formal JSON inputs; trim only unrelated rows/outbound links.
        # Full-source integration is exercised by both real CLI counterexamples,
        # the shared fresh positive fixture and the full artifact comparison Gates.
        keys = {key for d in decisions for r in d['relations'] for key in (r['a'],r['b'])}
        keys.update(e['source_key'] for e in self.data['review_controls']['entries'])
        rows = [copy.deepcopy(r) for r in self.rows if r['source_key'] in keys]
        for row in rows:
            row['candidates'] = [c for c in row['candidates'] if c['source_key'] in keys]
        print('B5_SCOPE_INPUT '+json.dumps(dict(rows=len(rows),decisions=len(decisions),
              selected_id_objects=sum(d['id']==self.HELD_ID for d in decisions)),ensure_ascii=False))
        data = copy.deepcopy(self.data)
        data['decisions'] = copy.deepcopy(decisions)
        # Deliberately bypass validate: this is the independent function-level layer.
        return build_report(rows, **data)

    def _held_exact(self, report):
        edges = {pair(e['a'],e['b']):e for e in report['relations']}
        actual = [(e['a'],e['b'],e['fingerprints'].get('b'))
                  for e in report['manual_pair_evidence'] if e['decision_id']==self.HELD_ID]
        self.assertEqual(sorted(actual),sorted(B4_HELD))
        for a,b,h in B4_HELD:
            self.assertEqual(edges[pair(a,b)]['status'],'confirmed')
            self.assertIn(self.HELD_ID,edges[pair(a,b)]['decision_ids'])
        self._evidence_consistent(report)

    def _scope_mismatch(self, report, decisions):
        actual,count = self._reference_scope(decisions)
        objects = sum(d['id']==self.HELD_ID for d in decisions)
        self.assertTrue(objects != 1 or actual != self.EXPECTED_SCOPE)
        errors = [e for e in report['errors'] if e['reason']=='held_scope_mismatch']
        self.assertEqual(errors,[dict(code='E4',reason='held_scope_mismatch',
                         refs=[self.HELD_ID,'expected='+self.EXPECTED_SCOPE,'actual='+actual])])
        self._no_decision_evidence(report,self.HELD_ID)
        print('B5_SCOPE_REJECTION '+json.dumps(dict(relations=count,objects=objects,expected=self.EXPECTED_SCOPE,
              actual=actual,errors=errors,remaining_owner_edges=0,remaining_owner_evidence=0)))

    def test_TD_B_01_formal_scope_and_order(self):
        """TD-B-01"""
        import copy
        self._held_exact(self.baseline)
        self.assertEqual(self._reference_scope(self.data['decisions']),(self.EXPECTED_SCOPE,27))
        for mutation in ('reverse_relations','reverse_objects','partition_same_scope'):
            with self._case('TD-B-01',mutation=mutation):
                decisions = copy.deepcopy(self.data['decisions'])
                held = self._held(decisions)
                if mutation=='reverse_relations': held['relations'].reverse()
                elif mutation=='reverse_objects': decisions.reverse()
                else:
                    second = copy.deepcopy(held)
                    second['relations']=second['relations'][13:]
                    held['relations']=held['relations'][:13]
                    decisions.append(second)
                self.assertEqual(self._reference_scope(decisions),(self.EXPECTED_SCOPE,27))
                if mutation=='partition_same_scope':
                    with self.assertRaisesRegex(ValueError, '^duplicate decisions id$'):
                        validate('decisions',decisions)
                    self._scope_mismatch(self._direct_scope_report(decisions),decisions)
                    print('B5_DUPLICATE_LAYERS TD-B-01 partition_same_scope schema_rejected direct_report_rejected')
                else:
                    report=self._scope_report(decisions)
                    self.assertEqual(report['errors'],[])
                    self._held_exact(report)

    def test_TD_B_02_renamed_or_missing(self):
        """TD-B-02"""
        import copy
        for mutation in ('renamed','missing'):
            with self._case('TD-B-02',mutation=mutation):
                decisions=copy.deepcopy(self.data['decisions'])
                held=self._held(decisions)
                if mutation=='renamed': held['id']='b5-renamed-owner'
                else: decisions.remove(held)
                report=self._scope_report(decisions)
                self.assertFalse(any(e['reason']=='held_scope_mismatch' for e in report['errors']))
                if mutation=='renamed':
                    self.assertTrue(any(e['code']=='E4' and e['reason']=='provisional_decision_source'
                                        and e['refs'][0]=='b5-renamed-owner' for e in report['errors']))
                    self._no_decision_evidence(report,'b5-renamed-owner')
                # Missing authorization must fail the independent 27-pair Gate,
                # not invent a schema rule requiring the decision to exist.
                with self.assertRaises(AssertionError): self._held_exact(report)
                print('B5_FIXED27_REJECTION '+mutation)

    def test_TD_B_03_other_id_cannot_borrow_pair(self):
        """TD-B-03"""
        import copy
        decisions=copy.deepcopy(self.data['decisions'])
        other=copy.deepcopy(self._held(decisions));other['id']='b5-other-id'
        other['relations']=other['relations'][:1];decisions.append(other)
        report=self._scope_report(decisions)
        self.assertTrue(any(e['code']=='E4' and e['reason']=='provisional_decision_source'
                            and e['refs'][0]==other['id'] for e in report['errors']))
        self.assertFalse(any(e['reason']=='held_scope_mismatch' for e in report['errors']))
        self._no_decision_evidence(report,other['id'])
        # The original owner still confirms this same pair; that cannot validate other-id evidence.
        self._held_exact(report)

    def test_TD_B_04_extra_ordinary_pair_cli(self):
        """TD-B-04: full fresh production CLI, not an isolated small-graph substitute."""
        import copy
        decisions=copy.deepcopy(self.data['decisions'])
        self._held(decisions)['relations'].append(dict(a='ITEMS:Allium Flower',
                                                       b='ITEMS:Boar Meat',relation='same'))
        report=self._cli(decisions)
        self._scope_mismatch(report,decisions)

    def test_TD_B_05_replaced_deleted_changed_relation(self):
        """TD-B-05"""
        import copy
        for mutation in ('replace','delete','relation'):
            with self._case('TD-B-05',mutation=mutation):
                decisions=copy.deepcopy(self.data['decisions']);held=self._held(decisions)
                if mutation=='replace':held['relations'][0]=dict(a='ITEMS:Allium Flower',b='ITEMS:Boar Meat',relation='same')
                elif mutation=='delete':held['relations'].pop()
                else:held['relations'][0]['relation']='different'
                self._scope_mismatch(self._scope_report(decisions),decisions)

    def test_TD_B_06_scope_does_not_replace_fingerprints_metadata(self):
        """TD-B-06"""
        import copy
        cases=[('fingerprint','fingerprint_mismatch'),('missing_fingerprint','missing_or_invalid_fingerprint'),
               ('date','provisional_decision_source'),('origin','provisional_decision_source'),
               ('evidence','provisional_decision_source')]
        for mutation,reason in cases:
            with self._case('TD-B-06',mutation=mutation):
                decisions=copy.deepcopy(self.data['decisions']);held=self._held(decisions)
                if mutation=='fingerprint':held['relations'][0]['fingerprints']['b']='0'*64
                elif mutation=='missing_fingerprint':held['relations'][0].pop('fingerprints')
                elif mutation=='date':held['date']='not-a-date'
                elif mutation=='origin':held['origin']=' '
                else:held['evidence']=[' ']
                self.assertEqual(self._reference_scope(decisions),(self.EXPECTED_SCOPE,27))
                report=self._scope_report(decisions)
                self.assertFalse(any(e['reason']=='held_scope_mismatch' for e in report['errors']))
                self.assertTrue(any(e['code']=='E4' and e['reason']==reason for e in report['errors']))
                first=B4_HELD[0]
                self.assertFalse(any(e['decision_id']==self.HELD_ID and (e['a'],e['b'])==first[:2]
                                     for e in report['manual_pair_evidence']))
                self._evidence_consistent(report)

    def test_TD_B_07_duplicate_relations_objects_and_schema(self):
        """TD-B-07: one method; full-copy duplicate-ID cannot leave the original valid."""
        import copy
        for mutation in ('duplicate_pair','same_id_one_old_pair','same_id_new_provisional_pair','full_copy','illegal_structure'):
            with self._case('TD-B-07',mutation=mutation):
                decisions=copy.deepcopy(self.data['decisions']);held=self._held(decisions)
                if mutation=='duplicate_pair':held['relations'].append(copy.deepcopy(held['relations'][0]))
                elif mutation=='illegal_structure':
                    held['relations']='invalid'
                    with self.assertRaises(ValidationError):validate('decisions',decisions)
                    print('B5_SCHEMA_REJECTION TD-B-07 illegal_structure')
                    continue
                else:
                    second=copy.deepcopy(held)
                    if mutation=='same_id_one_old_pair':second['relations']=second['relations'][:1]
                    elif mutation=='same_id_new_provisional_pair':
                        new=copy.deepcopy(second['relations'][1]);new['a']=held['relations'][0]['a']
                        self.assertNotIn((new['a'],new['b']),[(r['a'],r['b']) for r in held['relations']])
                        second['relations']=[new]
                    decisions.append(second)
                if mutation=='full_copy':
                    from collections import Counter
                    triples=[(r['a'],r['b'],r['relation']) for d in decisions if d['id']==self.HELD_ID for r in d['relations']]
                    self.assertEqual(len(triples),54)
                    self.assertEqual(set(Counter(triples).values()),{2})
                if mutation=='duplicate_pair':
                    self._scope_mismatch(self._scope_report(decisions),decisions)
                else:
                    with self.assertRaisesRegex(ValueError, '^duplicate decisions id$'):
                        validate('decisions',decisions)
                    self._scope_mismatch(self._direct_scope_report(decisions),decisions)
                    print('B5_DUPLICATE_LAYERS TD-B-07 '+mutation+' schema_rejected direct_report_rejected')

    def test_TD_B_08_ordinary_decisions_and_formal_results(self):
        """TD-B-08"""
        self.assertEqual(self.baseline['errors'],[])
        self.assertEqual(self.baseline['summary']['resolution'],dict(resolved=2787,ambiguous=4,unresolved=1207))  # D3/D4 2026-12-27: +20 IDs (D3 gaps); Training Dagger (2) icon row resolves (+1), 2 new pin records unresolved (+2 records); pins 2484/1448 add 8 candidate pairs, 1448 turns 2 candidates confirmed
        self.assertEqual(self.baseline['summary']['relations'],dict(candidate=2111,confirmed=448,rejected=451))  # D3/D4 2026-12-27: +20 IDs (D3 gaps); Training Dagger (2) icon row resolves (+1), 2 new pin records unresolved (+2 records); pins 2484/1448 add 8 candidate pairs, 1448 turns 2 candidates confirmed
        ordinary=self._decision('ITEMS:Allium Flower','ITEMS:Boar Meat')
        ordinary['id']='b5-ordinary'
        report=self._scope_report([*self.data['decisions'],ordinary])
        self.assertEqual(report['errors'],[])
        edge=next(e for e in report['relations'] if pair(e['a'],e['b'])==pair('ITEMS:Allium Flower','ITEMS:Boar Meat'))
        self.assertEqual(edge['status'],'confirmed');self.assertIn('b5-ordinary',edge['decision_ids'])
        self._held_exact(report)


if __name__ == '__main__':
    sys.path.insert(0, str(ROOT / 'tests'))
    from registry_b2_test import RegistryB2
    unittest.main(verbosity=2)
