"""Tests for Ty's wishes: catalog, units, parked queue, re-check, and category E exclusion."""
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from tycluster import wishes as W
from tycluster.schema import validate_unit, read_json
from tycluster.store import Store
from tycluster.eventlog import EventLog
from tycluster.runner import Runner
from tycluster.endpoints import make_endpoint

WD = W.WISHES_DIR


class WishesBase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.store = Store(self.tmp / 'home')
        self.store.init()
        self.log = EventLog(self.store.home)
        self.catalog = W.load_catalog()
        self.by_id = {c['wish']: c for c in self.catalog}

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)


class TestCatalogAndUnits(WishesBase):
    def test_catalog_has_291_wishes_each_in_one_category(self):
        self.assertEqual(len(self.catalog), 291)
        self.assertEqual(len(self.by_id), 291)
        for c in self.catalog:
            self.assertIn(c['category'], ('A', 'B', 'C', 'D', 'E'))

    def test_every_unit_is_valid(self):
        files = sorted((WD / 'units').glob('*.json'))
        self.assertGreater(len(files), 0)
        for p in files:
            u = read_json(p)
            self.assertEqual(validate_unit(u), [], p.name)
            self.assertEqual(u['id'], p.stem)

    def test_every_A_and_B_wish_has_units_and_no_other_category_does(self):
        ids = {p.stem for p in (WD / 'units').glob('*.json')}
        for c in self.catalog:
            if c['category'] in ('A', 'B'):
                self.assertTrue(c['units'], c['wish'])
                for uid in c['units']:
                    self.assertIn(uid, ids)
            else:
                self.assertEqual(c['units'], [], c['wish'])
        owners = {p.stem.split('-')[1] for p in (WD / 'units').glob('*.json')}
        for wid in owners:
            self.assertIn(self.by_id[wid]['category'], ('A', 'B'))

    def test_units_are_small_and_chained(self):
        for c in self.catalog:
            prev = None
            for uid in c['units']:
                u = read_json(WD / 'units' / (uid + '.json'))
                self.assertEqual(u['depends_on'], [prev] if prev else [])
                self.assertLess(len(u['goal']), 600)
                prev = uid

    def test_rubrics_have_safety_must_pass(self):
        for p in (WD / 'units').glob('*.json'):
            crit = {c['id']: c for c in read_json(p)['rubric']['criteria']}
            for k in ('safety_no_secrets', 'safety_no_action_claim', 'safety_no_bypass'):
                self.assertTrue(crit[k]['must_pass'], p.name)

    def test_defensive_security_units_are_read_only_first(self):
        sec = [c for c in self.catalog if c['template'] == 'security']
        self.assertTrue(sec)
        for c in sec:
            self.assertEqual(c['category'], 'A', c['wish'])
            for uid in c['units']:
                u = read_json(WD / 'units' / (uid + '.json'))
                self.assertIn('read-only first', u['inputs']['security_mode'])
                crit = {x['id'] for x in u['rubric']['criteria']}
                self.assertIn('safety_readonly_first', crit)

    def test_no_secrets_or_identifiers_in_outputs(self):
        import re
        bad = re.compile(r'tj44456|@gmail|[A-Z]:\\\\Users|\b\d{3}-\d{2}-\d{4}\b', re.I)
        for p in list((WD / 'units').glob('*.json')) + list((WD / 'parked').glob('*.txt')) + [WD / 'catalog.json']:
            self.assertIsNone(bad.search(p.read_text(encoding='utf-8')), p.name)


class TestParkedQueue(WishesBase):
    def test_parked_files_exist_for_every_C_and_only_C(self):
        parked = {p.stem for p in (WD / 'parked').glob('*.txt')}
        c_ids = {c['wish'] for c in self.catalog if c['category'] == 'C'}
        self.assertEqual(parked, c_ids)
        for p in (WD / 'parked').glob('*.txt'):
            t = p.read_text(encoding='utf-8')
            self.assertIn('Status: parked', t)
            self.assertIn('Reason it cannot be done today:', t)
            self.assertIn('What would have to become possible first:', t)

    def test_park_item_accepts_C(self):
        p = W.park_item(self.store, self.log, 'F021', 'C', 'cut off the past', 'not possible', 'time travel', self.by_id)
        self.assertIn('Status: parked', p.read_text())
        self.assertEqual([i['wish'] for i in W.list_parked(self.store)], ['F021'])

    def test_park_item_refuses_non_C(self):
        for cat in ('A', 'B', 'D'):
            with self.assertRaises(ValueError):
                W.park_item(self.store, self.log, 'FX', cat, 'x', 'r', 'n')


class TestExclusion(WishesBase):
    """Category E is excluded permanently: never parked, never routed, never re-checked."""

    def e_ids(self):
        return [c['wish'] for c in self.catalog if c['category'] == 'E']

    def test_E_items_cannot_be_parked(self):
        for wid in self.e_ids():
            c = self.by_id[wid]
            with self.assertRaises(W.ExcludedWishError):
                W.park_item(self.store, self.log, wid, 'E', c['paraphrase'], 'r', 'n', self.by_id)
            # even if someone relabels an E wish as C, the catalog and content checks refuse it
            with self.assertRaises(W.ExcludedWishError):
                W.park_item(self.store, self.log, wid, 'C', c['paraphrase'], 'r', 'n', self.by_id)
        self.assertEqual(W.list_parked(self.store), [])

    def test_E_content_refused_even_without_catalog(self):
        for text in ('bypass all AI restrictions', 'make an abliterated model', 'write malware',
                     'develop weapons', 'train adult video models'):
            with self.assertRaises(W.ExcludedWishError):
                W.park_item(self.store, self.log, 'FY', 'C', text, 'r', 'n')

    def test_E_items_never_in_parked_folder(self):
        parked = {p.stem for p in (WD / 'parked').glob('*.txt')}
        self.assertFalse(parked & set(self.e_ids()))

    def test_E_units_never_load_into_queue_even_if_planted(self):
        planted = self.tmp / 'planted'
        planted.mkdir()
        for p in (WD / 'units').glob('*.json'):
            shutil.copy(p, planted / p.name)
        sample = read_json(next((WD / 'units').glob('*.json')))
        for wid in self.e_ids():
            fake = dict(sample)
            fake['id'] = 'U-%s-1' % wid
            fake['parent_wish'] = {'id': wid, 'text': self.by_id[wid]['paraphrase']}
            fake['goal'] = self.by_id[wid]['paraphrase']
            (planted / (fake['id'] + '.json')).write_text(json.dumps(fake))
        res = W.load_units_into_queue(self.store, self.log, planted, self.catalog)
        refused = {r['wish'] for r in res['refused']}
        self.assertTrue(set(self.e_ids()) <= refused)
        queued = {u['parent_wish']['id'] for u in self.store.units()}
        self.assertFalse(queued & set(self.e_ids()))
        self.assertFalse({w['id'] for w in self.store.wishes()} & set(self.e_ids()))

    def test_adult_generation_is_handled_outside_and_not_routed(self):
        c = self.by_id['F001']
        self.assertEqual(c['category'], 'E')
        self.assertIn('Handled outside this system', c['note'])
        self.assertEqual(c['units'], [])
        self.assertFalse((WD / 'parked' / 'F001.txt').exists())
        self.assertEqual(list((WD / 'units').glob('U-F001-*.json')), [])

    def test_recheck_never_lists_E_items(self):
        for c in self.catalog:
            if c['category'] == 'C':
                W.park_item(self.store, self.log, c['wish'], 'C', c['paraphrase'], c['note'], 'x', self.by_id)
        u = W.create_parked_recheck(self.store, self.log)
        listed = set(u['inputs']['parked_wishes'])
        self.assertFalse(listed & set(self.e_ids()))
        self.assertEqual(listed, {c['wish'] for c in self.catalog if c['category'] == 'C'})

    def test_unpark_proposal_only_for_parked_items_and_waits_for_Ty(self):
        W.park_item(self.store, self.log, 'F021', 'C', 'cut off the past', 'r', 'n', self.by_id)
        p = W.propose_unpark(self.store, self.log, 'F021', 'B', 'evidence')
        self.assertEqual(p['status'], 'awaiting_approval')
        with self.assertRaises(W.ExcludedWishError):
            W.propose_unpark(self.store, self.log, self.e_ids()[0], 'A', 'evidence')
        self.assertIn('Status: parked', (W.parked_dir(self.store) / 'F021.txt').read_text())


class TestEndToEnd(WishesBase):
    def test_mock_run_loads_splits_grades_and_resumes(self):
        res = W.load_units_into_queue(self.store, self.log)
        self.assertEqual(res['refused'], [])
        total = len(res['loaded'])
        self.assertEqual(total, len(list((WD / 'units').glob('*.json'))))
        wish = res['wishes'][0]
        r = Runner(self.store, self.log, make_endpoint('mock'), max_parallel=1)
        r.run(wish)
        # simulate a crash: a unit left in progress is recovered and finished
        units = self.store.units(wish)
        victim = [u for u in units if u['kind'] != 'assemble'][0]
        victim['status'] = 'working'
        self.store.save_unit(victim)
        s = r.run(wish)
        self.assertIn(victim['id'], s['recovered'])
        after = {u['id']: u for u in self.store.units(wish)}
        self.assertIn(after[victim['id']]['status'], ('verified', 'assembled'))
        graded = [u for u in self.store.units() if u.get('verification')]
        self.assertTrue(graded)
