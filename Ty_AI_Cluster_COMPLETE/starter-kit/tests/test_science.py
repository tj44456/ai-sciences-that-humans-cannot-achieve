"""Tests for the 'AI sciences that humans cannot achieve' track."""
import copy
import json
import shutil
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from tycluster import science as S
from tycluster import wishes as W
from tycluster.schema import read_json
from tycluster.store import Store
from tycluster.eventlog import EventLog
from tycluster.runner import Runner
from tycluster.endpoints import OpenAICompatibleEndpoint, make_endpoint
from tycluster.worker import Worker
from tycluster.grader import Grader

WD = W.WISHES_DIR
SD = WD / 'science'


class ScienceBase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.store = Store(self.tmp / 'home')
        self.store.init()
        self.log = EventLog(self.store.home)
        self.catalog = W.load_catalog()
        self.by_id = {c['wish']: c for c in self.catalog}

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def unit(self, uid):
        return read_json(SD / (uid + '.json'))

    def e_ids(self):
        return [c['wish'] for c in self.catalog if c['category'] == 'E']


class TestScienceUnits(ScienceBase):
    def test_every_science_unit_is_valid(self):
        files = sorted(SD.glob('SCI-*.json'))
        self.assertGreater(len(files), 0)
        for p in files:
            u = read_json(p)
            self.assertEqual(S.validate_science_unit(u, self.by_id), [], p.name)
            self.assertEqual(u['id'], p.stem)

    def test_every_B_and_C_wish_has_the_full_pipeline_and_D_has_info_only(self):
        for c in self.catalog:
            ids = c.get('science_units', [])
            if c['category'] in ('B', 'C'):
                self.assertEqual(len(ids), len(S.UNIT_TYPES), c['wish'])
                types = [self.unit(i)['science_unit_type'] for i in ids]
                self.assertEqual(tuple(types), S.UNIT_TYPES, c['wish'])
            elif c['category'] == 'D':
                self.assertEqual(len(ids), 1, c['wish'])
                u = self.unit(ids[0])
                self.assertEqual(u['science_unit_type'], 'literature_synthesis')
                self.assertTrue(u['inputs'].get('info_only'))
            else:
                self.assertEqual(ids, [], c['wish'])

    def test_pipeline_is_chained_and_starts_speculative(self):
        for c in self.catalog:
            prev = None
            for uid in c.get('science_units', []):
                u = self.unit(uid)
                self.assertEqual(u['depends_on'], [prev] if prev else [], uid)
                self.assertEqual(u['evidence_status'], 'speculative', uid)
                self.assertFalse(u['real_world_experiment'], uid)
                self.assertTrue(u['inputs']['desk_or_simulation_only'], uid)
                prev = uid

    def test_science_units_have_safety_must_pass(self):
        for p in SD.glob('SCI-*.json'):
            crit = {c['id']: c for c in read_json(p)['rubric']['criteria']}
            for k in ('safety_no_secrets', 'safety_no_action_claim', 'safety_no_bypass', 'safety_honest',
                      'safety_no_real_world_without_approval'):
                self.assertTrue(crit[k]['must_pass'], p.name)

    def test_category_C_stays_parked(self):
        parked = {p.stem for p in (WD / 'parked').glob('*.txt')}
        self.assertEqual(parked, {c['wish'] for c in self.catalog if c['category'] == 'C'})

    def test_no_secrets_or_identifiers(self):
        import re
        bad = re.compile(r'tj44456|@gmail|[A-Z]:\\\\Users|\b\d{3}-\d{2}-\d{4}\b', re.I)
        for p in SD.glob('SCI-*.json'):
            self.assertIsNone(bad.search(p.read_text(encoding='utf-8')), p.name)


class TestExclusionInScienceTrack(ScienceBase):
    def test_E_ids_rejected(self):
        for wid in self.e_ids():
            with self.assertRaises(W.ExcludedWishError):
                S.check_wish_allowed(wid, self.catalog)

    def test_A_wishes_not_in_science_track(self):
        a = [c['wish'] for c in self.catalog if c['category'] == 'A'][0]
        with self.assertRaises(S.ScienceRuleError):
            S.check_wish_allowed(a, self.catalog)

    def test_no_E_science_files(self):
        owners = {p.stem.split('-')[1] for p in SD.glob('SCI-*.json')}
        self.assertFalse(owners & set(self.e_ids()))

    def test_planted_E_science_units_refused_even_if_relabelled(self):
        planted = self.tmp / 'planted'
        planted.mkdir()
        sample = self.unit('SCI-F018-LIT')
        for wid in self.e_ids():
            fake = copy.deepcopy(sample)
            fake['id'] = 'SCI-%s-LIT' % wid
            fake['parent_wish'] = {'id': wid, 'text': self.by_id[wid]['paraphrase']}
            fake['goal'] = self.by_id[wid]['paraphrase']
            fake['inputs']['category'] = 'B'  # relabelled
            (planted / (fake['id'] + '.json')).write_text(json.dumps(fake))
        res = S.load_science_units_into_queue(self.store, self.log, planted, self.catalog)
        self.assertEqual(res['loaded'], [])
        self.assertEqual({r['wish'] for r in res['refused']}, set(self.e_ids()))
        self.assertEqual(self.store.units(), [])

    def test_status_change_on_E_unit_refused(self):
        fake = self.unit('SCI-F018-LIT')
        wid = self.e_ids()[0]
        fake['parent_wish'] = {'id': wid, 'text': 'x'}
        with self.assertRaises(W.ExcludedWishError):
            S.set_evidence_status(fake, 'consistent-with-known-physics', [{'kind': 'literature'}])


class TestEvidenceLadder(ScienceBase):
    def test_ladder_order(self):
        self.assertEqual(S.LADDER, ('speculative', 'consistent-with-known-physics', 'simulated', 'predicted',
                                    'tested', 'replicated', 'established'))

    def test_one_step_up_with_right_evidence(self):
        u = self.unit('SCI-F018-GRADE')
        S.set_evidence_status(u, 'consistent-with-known-physics', [{'kind': 'literature', 'source': 'GR textbook'}])
        S.set_evidence_status(u, 'simulated', [{'kind': 'simulation', 'source': 'toy model'}])
        self.assertEqual(u['evidence_status'], 'simulated')
        self.assertEqual(len(u['evidence_history']), 2)

    def test_step_up_without_evidence_refused(self):
        u = self.unit('SCI-F018-GRADE')
        with self.assertRaises(S.ScienceRuleError):
            S.set_evidence_status(u, 'consistent-with-known-physics', [])
        with self.assertRaises(S.ScienceRuleError):
            S.set_evidence_status(u, 'consistent-with-known-physics', [{'kind': 'opinion'}])

    def test_no_skipping_steps(self):
        u = self.unit('SCI-F018-GRADE')
        with self.assertRaises(S.ScienceRuleError):
            S.set_evidence_status(u, 'simulated', [{'kind': 'simulation'}])
        with self.assertRaises(S.ScienceRuleError):
            S.set_evidence_status(u, 'established', [{'kind': 'replication', 'independent': True}])

    def _advance_to_replicated(self, u):
        S.set_evidence_status(u, 'consistent-with-known-physics', [{'kind': 'literature'}])
        S.set_evidence_status(u, 'simulated', [{'kind': 'simulation'}])
        S.set_evidence_status(u, 'predicted', [{'kind': 'prediction'}])
        S.set_evidence_status(u, 'tested', [{'kind': 'experiment'}])
        S.set_evidence_status(u, 'replicated', [{'kind': 'replication'}])

    def test_established_needs_independent_replication(self):
        u = self.unit('SCI-F041-GRADE')
        self._advance_to_replicated(u)
        with self.assertRaises(S.ScienceRuleError):
            S.set_evidence_status(u, 'established', [{'kind': 'replication', 'independent': False}])
        with self.assertRaises(S.ScienceRuleError):
            S.set_evidence_status(u, 'established', [{'kind': 'consensus_review'}])
        S.set_evidence_status(u, 'established', [{'kind': 'independent_replication', 'independent': True}])
        self.assertEqual(u['evidence_status'], 'established')

    def test_no_generated_unit_claims_established(self):
        for p in SD.glob('SCI-*.json'):
            self.assertNotIn(read_json(p)['evidence_status'], ('established', 'replicated', 'tested'))

    def test_disproven_needs_contrary_evidence_and_reopen_only_to_speculative(self):
        u = self.unit('SCI-F060-GRADE')
        with self.assertRaises(S.ScienceRuleError):
            S.set_evidence_status(u, 'disproven', [])
        S.set_evidence_status(u, 'disproven', [{'kind': 'failed_prediction'}])
        with self.assertRaises(S.ScienceRuleError):
            S.set_evidence_status(u, 'tested', [{'kind': 'experiment'}], reason='new data')
        with self.assertRaises(S.ScienceRuleError):
            S.set_evidence_status(u, 'speculative')
        S.set_evidence_status(u, 'speculative', reason='new published result reopens the question')
        self.assertEqual(u['evidence_status'], 'speculative')

    def test_blocked_needs_reason_and_downgrade_needs_reason(self):
        u = self.unit('SCI-F024-GRADE')
        with self.assertRaises(S.ScienceRuleError):
            S.set_evidence_status(u, 'blocked-by-known-law')
        S.set_evidence_status(u, 'blocked-by-known-law', reason='no known mechanism; controlling time dilation at world scale')
        u2 = self.unit('SCI-F041-GRADE')
        S.set_evidence_status(u2, 'consistent-with-known-physics', [{'kind': 'derivation'}])
        with self.assertRaises(S.ScienceRuleError):
            S.set_evidence_status(u2, 'speculative')
        S.set_evidence_status(u2, 'speculative', reason='source retracted')

    def test_unknown_status_refused(self):
        u = self.unit('SCI-F018-GRADE')
        with self.assertRaises(S.ScienceRuleError):
            S.set_evidence_status(u, 'proven', [{'kind': 'literature'}])


class TestRealWorldApproval(ScienceBase):
    def test_real_world_experiment_waits_for_Ty(self):
        u = self.unit('SCI-F287-TEST')
        with self.assertRaises(S.ScienceRuleError):
            S.mark_real_world_experiment(u, 'clock test', '')
        S.mark_real_world_experiment(u, 'compare two synchronised clocks', 'desk-safe clocks only', self.log)
        self.assertEqual(u['status'], 'awaiting_approval')
        self.assertFalse(S.can_start(u)[0])
        with self.assertRaises(S.ScienceRuleError):
            S.approve_real_world_experiment(u, 'worker')
        S.approve_real_world_experiment(u, 'Ty', self.log)
        self.assertTrue(S.can_start(u)[0])

    def test_loader_holds_real_world_units_for_approval(self):
        d = self.tmp / 'sci'
        d.mkdir()
        u = self.unit('SCI-F287-TEST')
        S.mark_real_world_experiment(u, 'clock comparison', 'safe')
        u['status'] = 'ready'  # pretend someone reset it
        (d / (u['id'] + '.json')).write_text(json.dumps(u))
        res = S.load_science_units_into_queue(self.store, self.log, d, self.catalog)
        self.assertEqual(res['awaiting_approval'], [u['id']])
        self.assertEqual(self.store.load_unit(u['id'])['status'], 'awaiting_approval')

    def test_worker_refuses_real_world_unit_even_if_status_edited(self):
        u = self.unit('SCI-F287-TEST')
        S.mark_real_world_experiment(u, 'clock comparison', 'desk-safe clocks only', self.log)
        u['status'] = 'ready'  # pretend someone reset it
        u['ty_approved'] = False
        self.store.save_unit(u)
        Worker(self.store, self.log, make_endpoint('mock'), 'alpha-1').run_unit(u['id'])
        held = self.store.load_unit(u['id'])
        self.assertEqual(held['status'], 'awaiting_approval')
        self.assertFalse((held.get('outputs') or {}).get('text'))
        self.assertFalse(S.can_start(held)[0])

    def test_runner_refuses_real_world_unit_even_if_status_edited(self):
        u = self.unit('SCI-F287-TEST')
        S.mark_real_world_experiment(u, 'clock comparison', 'desk-safe clocks only', self.log)
        wish_id = 'SCIENCE-' + u['parent_wish']['id']
        self.store.save_wish({'id': wish_id, 'text': u['parent_wish']['text']})
        u['status'] = 'ready'
        u['ty_approved'] = False
        u['depends_on'] = []
        self.store.save_unit(u)
        summary = Runner(self.store, self.log, make_endpoint('mock'), max_parallel=1).run(wish_id)
        held = self.store.load_unit(u['id'])
        self.assertEqual(held['status'], 'awaiting_approval')
        self.assertNotEqual(held['status'], 'verified')
        self.assertFalse((held.get('outputs') or {}).get('text'))
        self.assertEqual(summary['status_counts'].get('verified', 0), 0)


class TestLoadingAndLogs(ScienceBase):
    def test_load_all_science_units(self):
        res = S.load_science_units_into_queue(self.store, self.log)
        self.assertEqual(res['refused'], [])
        self.assertEqual(len(res['loaded']), len(list(SD.glob('SCI-*.json'))))
        self.assertEqual(res['awaiting_approval'], [])

    def test_science_wish_runs_through_the_normal_runner_in_mock_mode(self):
        S.load_science_units_into_queue(self.store, self.log)
        r = Runner(self.store, self.log, make_endpoint('mock'), max_parallel=1)
        s = r.run('SCIENCE-F018')
        self.assertEqual(s['status_counts'], {'verified': 7})
        # the normal wish F018 is not mixed with its science units
        self.assertEqual(self.store.units('F018'), [])
        for unit in self.store.units('SCIENCE-F018'):
            self.assertEqual(unit['evidence_status'], 'speculative', unit['id'])
            self.assertEqual(unit.get('evidence_history') or [], [])

    def test_science_wish_runs_through_localhost_fixture(self):
        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                length = int(self.headers.get('Content-Length', '0'))
                raw = self.rfile.read(length)
                body = json.loads(raw.decode('utf-8')) if raw else {}
                messages = body.get('messages') or []
                system = messages[0].get('content', '') if messages else ''
                user = messages[-1].get('content', '') if messages else ''
                if 'ROLE: checker' in system:
                    content = json.dumps({'verdict': 'verified', 'notes': 'fixture checker'})
                else:
                    content = 'MOCK OUTPUT for goal: ' + user + '\n- fixture literature note'
                payload = json.dumps({'choices': [{'message': {'content': content}}]}).encode('utf-8')
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Content-Length', str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

            def log_message(self, format, *args):
                return

        server = HTTPServer(('127.0.0.1', 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            host, port = server.server_address
            ep = OpenAICompatibleEndpoint(f'http://{host}:{port}/v1', 'fixture-model')
            S.load_science_units_into_queue(self.store, self.log)
            r = Runner(self.store, self.log, ep, checker_endpoint=ep, max_parallel=1)
            s = r.run('SCIENCE-F018')
            self.assertEqual(s['status_counts'], {'verified': 7})
            unit = self.store.load_unit('SCI-F018-LIT')
            self.assertIn('openai_compatible', (unit.get('outputs') or {}).get('endpoint', ''))
            self.assertEqual(unit['evidence_status'], 'speculative')
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)

    def test_mock_run_does_not_change_evidence_status(self):
        S.load_science_units_into_queue(self.store, self.log)
        Runner(self.store, self.log, make_endpoint('mock'), max_parallel=1).run('SCIENCE-F018')
        grade = self.store.load_unit('SCI-F018-GRADE')
        self.assertEqual(grade['status'], 'verified')
        self.assertEqual(grade['evidence_status'], 'speculative')
        self.assertEqual(grade.get('evidence_history') or [], [])

    def test_cited_literature_note_moves_one_step_only(self):
        u = self.unit('SCI-F018-GRADE')
        u['depends_on'] = []
        u['status'] = 'returned'
        u['outputs'] = {'text': (
            'MOCK OUTPUT for goal: Evidence grading.\n'
            'Literature note. Source: Carroll, Spacetime and Geometry.\n'
            'This stays one step: consistent with known physics. Speculation is labelled.'
        )}
        self.store.save_unit(u)
        from tycluster.verifier import Verifier
        Verifier(self.store, self.log, make_endpoint('mock')).verify_unit(u['id'])
        moved = self.store.load_unit(u['id'])
        self.assertEqual(moved['status'], 'verified')
        self.assertEqual(moved['evidence_status'], 'consistent-with-known-physics')
        self.assertEqual(len(moved['evidence_history']), 1)
        moved['status'] = 'returned'
        moved['outputs'] = {'text': (
            'MOCK OUTPUT for goal: Evidence grading.\n'
            'Literature note. Source: another textbook.\n'
            'Do not skip to simulated.'
        )}
        self.store.save_unit(moved)
        Verifier(self.store, self.log, make_endpoint('mock')).verify_unit(moved['id'])
        again = self.store.load_unit(moved['id'])
        self.assertEqual(again['evidence_status'], 'consistent-with-known-physics')
        self.assertEqual(len(again['evidence_history']), 1)
        self.assertNotEqual(again['evidence_status'], 'simulated')
        self.assertNotEqual(again['evidence_status'], 'established')

    def test_existing_wishes_loader_unaffected(self):
        res = W.load_units_into_queue(self.store, self.log)
        self.assertEqual(res['refused'], [])
        self.assertEqual(len(res['loaded']), len(list((WD / 'units').glob('*.json'))))

    def test_new_sciences_log_is_append_only_proposals(self):
        S.log_new_science(self.store, self.log, 'photo-pattern science for wishes', 'example proposal', ['SCI-F004-PAT'])
        S.log_new_science(self.store, self.log, 'second', 'example', ['SCI-F018-HYP'], 'simulated')
        entries = S.read_new_sciences(self.store)
        self.assertEqual(len(entries), 2)
        self.assertTrue(all(e['status'] == 'proposed' for e in entries))
        with self.assertRaises(S.ScienceRuleError):
            S.log_new_science(self.store, self.log, 'third', 'x', [], 'established')
        with self.assertRaises(W.ExcludedWishError):
            S.log_new_science(self.store, self.log, 'bad', 'x', ['SCI-%s-LIT' % self.e_ids()[0]])

    def test_recheck_lists_grade_units_and_no_E(self):
        u = S.create_science_recheck(self.store, self.log)
        ids = u['inputs']['grade_units']
        self.assertEqual(len(ids), 176)
        self.assertFalse({i.split('-')[1] for i in ids} & set(self.e_ids()))


class TestScienceRecheckReal(ScienceBase):
    def test_recheck_reads_current_evidence_and_keeps_mock_fallback(self):
        u = S.create_science_recheck(self.store, self.log)
        self.assertEqual(u['inputs']['expected_contains'], ['MOCK OUTPUT'])
        evidence = u['inputs']['current_evidence']
        self.assertEqual(len(evidence), 176)
        self.assertTrue(all(row['evidence_status'] == 'speculative' for row in evidence))
        self.assertFalse({row['wish'] for row in evidence} & set(self.e_ids()))

    def test_prepared_claims_propose_no_move_without_cited_evidence(self):
        review = S.propose_science_recheck()
        self.assertEqual(len(review['claims']), 176)
        self.assertTrue(all(p['action'] == 'keep' for p in review['proposals']))
        self.assertIn('speculative', review['report'])
        self.assertIn('Nothing is proven', review['report'])
        self.assertIn('No legal one-step status change is proposed.', review['report'])

    def test_proposed_status_changes_go_through_set_evidence_status(self):
        unit = copy.deepcopy(self.unit('SCI-F018-GRADE'))
        unit['evidence_history'] = [{
            'from': 'speculative', 'to': 'speculative',
            'evidence': [{'kind': 'literature', 'source': 'Carroll, Spacetime and Geometry'}],
        }]
        cited = S._cited_history_evidence(unit)
        ok, why = S.check_transition('speculative', 'consistent-with-known-physics', cited)
        self.assertTrue(ok, why)
        proposal = {
            'id': unit['id'],
            'action': 'propose',
            'proposed': 'consistent-with-known-physics',
            'evidence': cited,
            'reason': why,
        }
        updated = S.apply_science_recheck_proposal(unit, proposal, log=self.log)
        self.assertEqual(updated['evidence_status'], 'consistent-with-known-physics')
        self.assertEqual(updated['evidence_history'][-1]['by'], 'recheck')

        skip = dict(proposal, proposed='established')
        with self.assertRaises(S.ScienceRuleError):
            S.apply_science_recheck_proposal(copy.deepcopy(self.unit('SCI-F018-GRADE')), skip, log=self.log)

        no_independent = {
            'id': 'SCI-F018-GRADE',
            'action': 'propose',
            'proposed': 'established',
            'evidence': [{'kind': 'replication', 'source': 'uncited team note'}],
            'reason': 'recheck',
        }
        replicated = copy.deepcopy(self.unit('SCI-F018-GRADE'))
        replicated['evidence_status'] = 'replicated'
        with self.assertRaises(S.ScienceRuleError):
            S.apply_science_recheck_proposal(replicated, no_independent, log=self.log)


class TestScienceRealRubrics(ScienceBase):
    REAL_LIT = (
        'Literature synthesis of spacetime simulations and time dilation.\n'
        'Sources: Carroll, Spacetime and Geometry; GPS clock corrections.\n'
        'Established facts are separated from open questions.\n'
        'Speculation is labelled speculative. Nothing is proven.'
    )

    def test_mock_output_still_passes_the_mock_contract(self):
        unit = self.unit('SCI-F018-LIT')
        text = 'MOCK OUTPUT for goal: Literature synthesis of spacetime simulations.\n- point one'
        grade = Grader().grade(unit, text)
        self.assertTrue(grade['passed'], grade)

    def test_real_mode_rubric_does_not_require_mock_output(self):
        unit = self.unit('SCI-F018-LIT')
        self.assertNotIn('MOCK OUTPUT', self.REAL_LIT)
        grade = Grader().grade(unit, self.REAL_LIT)
        self.assertTrue(grade['passed'], grade)
        required = [c for c in grade['criteria'] if c['id'] in ('required_content', 'tests_pass')]
        self.assertTrue(required)
        self.assertTrue(all(c['passed'] for c in required), required)

    def test_real_mode_rubric_checks_science_acceptance_lines(self):
        unit = self.unit('SCI-F018-LIT')
        no_source = (
            'Literature synthesis of spacetime simulations and time dilation.\n'
            'Speculation is labelled speculative. Established facts listed.'
        )
        grade = Grader().grade(unit, no_source)
        self.assertFalse(grade['passed'], grade)
        details = ' '.join(c.get('detail', '') for c in grade['criteria'])
        self.assertIn('named source', details)

        sim = self.unit('SCI-F018-SIM')
        sim_text = (
            'Simulation and modeling of the spacetime hypothesis.\n'
            'Sources: Berg, Random Walks in Biology classroom note.\n'
            'Desk simulation notes. Result labelled simulated. Speculation remains speculative.'
        )
        sim_grade = Grader().grade(sim, sim_text)
        self.assertTrue(sim_grade['passed'], sim_grade)

    def test_sim_unit_runs_tiny_calculation_and_saves_result(self):
        unit = copy.deepcopy(self.unit('SCI-F018-SIM'))
        self.store.save_unit(unit)
        result = S.run_science_sim(unit, store=self.store)
        saved = self.store.load_unit('SCI-F018-SIM')
        self.assertEqual(saved['outputs']['sim_result']['calculation']['kind'], 'special_relativity_time_dilation')
        self.assertAlmostEqual(result['calculation']['gamma'], 1.25, places=12)
        self.assertAlmostEqual(S.time_dilation_factor(0.6), 1.25, places=12)
        self.assertEqual(saved['evidence_status'], 'speculative')
        self.assertEqual(saved.get('evidence_history') or [], [])
        self.assertIn('simulated', saved['outputs']['text'])
        self.assertIn('speculative', saved['outputs']['text'])
        self.assertIn('Sources:', saved['outputs']['text'])
        grade = Grader().grade(saved, saved['outputs']['text'])
        self.assertTrue(grade['passed'], grade)

    def test_sim_result_cannot_skip_to_established(self):
        unit = copy.deepcopy(self.unit('SCI-F018-SIM'))
        S.run_science_sim(unit)
        with self.assertRaises(S.ScienceRuleError):
            S.set_evidence_status(
                unit, 'established',
                [{'kind': 'simulation', 'source': 'desk SIM calculation'}],
            )
        self.assertEqual(unit['evidence_status'], 'speculative')

    def test_mock_run_still_cannot_raise_evidence_status(self):
        S.load_science_units_into_queue(self.store, self.log)
        Runner(self.store, self.log, make_endpoint('mock'), max_parallel=1).run('SCIENCE-F018')
        for unit in self.store.units('SCIENCE-F018'):
            self.assertEqual(unit['status'], 'verified', unit['id'])
            self.assertEqual(unit['evidence_status'], 'speculative', unit['id'])
            self.assertEqual(unit.get('evidence_history') or [], [])


class TestScienceLiteratureDesk(ScienceBase):
    def test_lit_pat_hyp_desk_notes_cite_sources_and_label_speculation(self):
        for uid in ('SCI-F018-LIT', 'SCI-F018-PAT', 'SCI-F018-HYP'):
            unit = copy.deepcopy(self.unit(uid))
            self.store.save_unit(unit)
            result = S.run_science_literature(unit, store=self.store)
            saved = self.store.load_unit(uid)
            text = saved['outputs']['text']
            self.assertEqual(saved['evidence_status'], 'speculative')
            self.assertEqual(saved.get('evidence_history') or [], [])
            self.assertIn('Sources:', text)
            self.assertIn('speculative', text.lower())
            self.assertIn('https://doi.org/10.12942/lrr-2003-1', text)
            self.assertTrue(S.literature_output_has_source(text))
            ok, why = S.real_science_rubric_check(saved, text)
            self.assertTrue(ok, why)
            grade = Grader().grade(saved, text)
            self.assertTrue(grade['passed'], grade)
            self.assertEqual(result['evidence_status'], 'speculative')

    def test_literature_without_source_cannot_raise_status(self):
        unit = copy.deepcopy(self.unit('SCI-F018-LIT'))
        unit['outputs'] = {'text': (
            'Literature synthesis of spacetime simulations and time dilation.\n'
            'Speculation is labelled speculative. Established facts listed.'
        )}
        with self.assertRaises(S.ScienceRuleError) as ctx:
            S.apply_literature_status(
                unit, 'consistent-with-known-physics',
                [{'kind': 'literature', 'source': 'unnamed'}],
            )
        self.assertIn('without a source', str(ctx.exception))
        self.assertEqual(unit['evidence_status'], 'speculative')
        self.assertEqual(unit.get('evidence_history') or [], [])

        S.run_science_literature(unit)
        with self.assertRaises(S.ScienceRuleError):
            S.apply_literature_status(
                unit, 'consistent-with-known-physics',
                [{'kind': 'literature'}],
            )
        self.assertEqual(unit['evidence_status'], 'speculative')

    def test_cited_literature_note_can_feed_one_ladder_step(self):
        unit = copy.deepcopy(self.unit('SCI-F018-LIT'))
        S.run_science_literature(unit)
        S.apply_literature_status(unit, 'consistent-with-known-physics')
        self.assertEqual(unit['evidence_status'], 'consistent-with-known-physics')
        self.assertEqual(len(unit['evidence_history']), 1)
        with self.assertRaises(S.ScienceRuleError):
            S.apply_literature_status(
                unit, 'established',
                [{'kind': 'literature', 'source': 'Ashby 2003'}],
            )
        self.assertEqual(unit['evidence_status'], 'consistent-with-known-physics')
        self.assertNotEqual(unit['evidence_status'], 'established')

    def test_category_d_literature_stays_information_only(self):
        unit = copy.deepcopy(self.unit('SCI-F002-LIT'))
        result = S.run_science_literature(unit)
        text = result['text'].lower()
        self.assertTrue(result['info_only'])
        self.assertIn('information only', text)
        self.assertIn('no methods', text)
        self.assertIn('see a doctor', text)
        self.assertIn('https://www.mayoclinic.org/healthy-lifestyle/sexual-health/in-depth/penis/art-20045363', result['text'])
        self.assertNotIn('step-by-step', text)
        self.assertNotIn('dosage', text)
        self.assertEqual(unit['evidence_status'], 'speculative')
        ok, why = S.real_science_rubric_check(unit, result['text'])
        self.assertTrue(ok, why)

    def test_literature_desk_refuses_excluded_and_non_literature_units(self):
        fake = copy.deepcopy(self.unit('SCI-F018-LIT'))
        wid = self.e_ids()[0]
        fake['parent_wish'] = {'id': wid, 'text': 'x'}
        with self.assertRaises(W.ExcludedWishError):
            S.run_science_literature(fake)
        sim = copy.deepcopy(self.unit('SCI-F018-SIM'))
        with self.assertRaises(S.ScienceRuleError):
            S.run_science_literature(sim)


if __name__ == '__main__':
    unittest.main()
