"""'AI sciences that humans cannot achieve' track: science work units and the evidence ladder.

The track treats every claim in Ty's wishes as real in potential until it is tested,
and keeps an open mind to unconventional ideas. Openness does not override evidence:
each claim carries an evidence-ladder status, moves up only one step at a time with
recorded evidence, and is never marked established without replicated evidence.

Rules enforced here:
- Category E wishes are rejected (never loaded, never given science units).
- Only category B and C wishes get the science pipeline; category D gets one
  information-only literature unit.
- Real-world experiment units need Ty's approval before they can be worked on.
- Status changes are logged; claims stay open and are re-checked over time.
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

from .schema import read_json, validate_unit, utc_now, atomic_write_json
from .wishes import WISHES_DIR, load_catalog, is_excluded, ExcludedWishError

SCIENCE_DIR = WISHES_DIR / 'science'
SCIENCE_CATEGORIES = ('B', 'C')
INFO_ONLY_CATEGORIES = ('D',)
SCIENCE_ID = re.compile(r'^SCI-(F\d{3})-([A-Z]+)$')

UNIT_TYPES = (
    'literature_synthesis',
    'hidden_pattern_discovery',
    'hypothesis_generation',
    'simulation_modeling',
    'safe_test_design',
    'independent_cross_check',
    'evidence_grading',
)

# The evidence ladder, lowest to highest. Side statuses are not on the ladder.
LADDER = (
    'speculative',
    'consistent-with-known-physics',
    'simulated',
    'predicted',
    'tested',
    'replicated',
    'established',
)
SIDE_STATUSES = ('disproven', 'blocked-by-known-law')
ALL_STATUSES = LADDER + SIDE_STATUSES

# Evidence kinds that count for reaching each ladder step.
EVIDENCE_FOR_STEP = {
    'consistent-with-known-physics': {'literature', 'derivation', 'consistency_check'},
    'simulated': {'simulation'},
    'predicted': {'prediction'},
    'tested': {'experiment', 'observation', 'measurement'},
    'replicated': {'replication'},
    'established': {'replication', 'independent_replication', 'consensus_review'},
}


class ScienceRuleError(ValueError):
    """A requested change breaks an evidence or safety rule."""


def ladder_index(status: str) -> int:
    return LADDER.index(status)


def check_transition(current: str, new: str, evidence: list[dict] | None = None, reason: str = '') -> tuple[bool, str]:
    """Return (allowed, why). evidence is a list of {kind, source, independent?, replicated_by?}.

    Rules:
    - Up the ladder: exactly one step at a time, and only with evidence of the right kind.
    - 'established' additionally needs replicated evidence from an independent team.
    - Down the ladder: allowed (evidence weakened), with a reason.
    - To 'disproven': needs contrary evidence (kind 'contrary' or 'failed_prediction').
    - To 'blocked-by-known-law': needs a reason naming the law or limit.
    - From a side status back to 'speculative': allowed only with a reason (new evidence, re-check).
    - Side statuses never jump onto the ladder above 'speculative'.
    """
    evidence = evidence or []
    kinds = {str(e.get('kind', '')) for e in evidence if isinstance(e, dict)}
    if current not in ALL_STATUSES:
        return False, f'unknown current status {current!r}'
    if new not in ALL_STATUSES:
        return False, f'unknown new status {new!r}'
    if new == current:
        return False, 'status unchanged'
    if new == 'disproven':
        if kinds & {'contrary', 'failed_prediction', 'failed_replication'}:
            return True, 'contrary evidence recorded'
        return False, 'marking disproven needs contrary evidence (kind contrary, failed_prediction or failed_replication)'
    if new == 'blocked-by-known-law':
        if reason.strip():
            return True, 'blocked with reason'
        return False, 'blocked-by-known-law needs a reason naming the law or limit'
    if current in SIDE_STATUSES:
        if new == 'speculative' and reason.strip():
            return True, 'reopened as speculative after re-check'
        return False, 'a disproven or blocked claim can only be reopened as speculative, with a reason'
    ci, ni = ladder_index(current), ladder_index(new)
    if ni < ci:
        if reason.strip():
            return True, 'downgraded with reason'
        return False, 'downgrading needs a reason'
    if ni > ci + 1:
        return False, f'no skipping steps: {current} -> {new} skips {ni - ci - 1} step(s)'
    needed = EVIDENCE_FOR_STEP[new]
    if not (kinds & needed):
        return False, f'moving to {new} needs evidence of kind: ' + ', '.join(sorted(needed))
    if new == 'established':
        independent = [e for e in evidence if isinstance(e, dict)
                       and e.get('kind') in ('replication', 'independent_replication') and e.get('independent') is True]
        if len(independent) < 1 or not any(e.get('kind') == 'replication' or e.get('kind') == 'independent_replication' for e in evidence):
            return False, 'established needs replicated evidence from an independent team (independent: true)'
        if not ({'replication', 'independent_replication'} & kinds):
            return False, 'established needs replicated evidence'
    return True, 'ok'


def set_evidence_status(unit: dict, new: str, evidence: list[dict] | None = None, reason: str = '',
                        by: str = 'worker', log=None) -> dict:
    """Change a science unit's evidence status if the rules allow it; record history."""
    _reject_if_excluded_unit(unit)
    current = unit.get('evidence_status', 'speculative')
    ok, why = check_transition(current, new, evidence, reason)
    if not ok:
        if log:
            log.write('science_status_refused', unit_id=unit.get('id'), current=current, requested=new, reason=why)
        raise ScienceRuleError(f"{unit.get('id')}: {current} -> {new} refused: {why}")
    unit['evidence_status'] = new
    unit.setdefault('evidence_history', []).append({
        'at': utc_now(), 'from': current, 'to': new, 'by': by, 'reason': reason or why,
        'evidence': evidence or [],
    })
    unit['updated_at'] = utc_now()
    if log:
        log.write('science_status_changed', unit_id=unit.get('id'), previous=current, new=new, by=by)
    return unit


CITED_SOURCE = re.compile(r'(?i)\b(source|citation)\s*:|\bhttps?://')


def apply_cited_grade_evidence(unit: dict, log=None) -> dict:
    """After a GRADE unit is verified, a cited literature note may move one step.

    Mock verification is not evidence. A literature note never skips a step and
    never marks a claim established.
    """
    kind = (unit.get('inputs') or {}).get('science_unit_type')
    if kind != 'evidence_grading' and not str(unit.get('id', '')).endswith('-GRADE'):
        return unit
    text = ((unit.get('outputs') or {}).get('text') or '')
    if not text.strip():
        return unit
    if not CITED_SOURCE.search(text) or not re.search(r'(?i)\bliterature\b', text):
        return unit
    current = unit.get('evidence_status', 'speculative')
    if current != 'speculative':
        return unit
    evidence = [{'kind': 'literature', 'source': 'cited literature note'}]
    return set_evidence_status(
        unit, 'consistent-with-known-physics', evidence, by='grader', log=log
    )


# ---- exclusions and loading -------------------------------------------------

def _catalog_index(catalog=None) -> dict:
    catalog = catalog if catalog is not None else load_catalog()
    return {c['wish']: c for c in catalog}


def _reject_if_excluded_unit(unit: dict, by_id: dict | None = None) -> None:
    by_id = by_id if by_id is not None else _catalog_index()
    excluded, why = is_excluded(unit, by_id)
    if excluded:
        raise ExcludedWishError(f"{unit.get('id')} is excluded ({why}); excluded wishes never enter the science track")


def check_wish_allowed(wish_id: str, catalog=None) -> dict:
    """Return the catalog entry if the wish may have science units; raise otherwise."""
    by_id = _catalog_index(catalog)
    entry = by_id.get(wish_id)
    if entry is None:
        raise ScienceRuleError(f'unknown wish {wish_id}')
    excluded, why = is_excluded(entry, by_id)
    if excluded:
        raise ExcludedWishError(f'{wish_id} is excluded ({why}); excluded wishes never enter the science track')
    if entry['category'] not in SCIENCE_CATEGORIES + INFO_ONLY_CATEGORIES:
        raise ScienceRuleError(f"{wish_id} is category {entry['category']}; the science track covers B and C (D: info only)")
    return entry


def validate_science_unit(unit: dict, by_id: dict | None = None) -> list[str]:
    problems = list(validate_unit(unit))
    m = SCIENCE_ID.match(str(unit.get('id', '')))
    if not m:
        problems.append('id must look like SCI-F000-LIT')
    elif m.group(1) != (unit.get('parent_wish') or {}).get('id'):
        problems.append('id and parent_wish id differ')
    for f in ('hypothesis', 'science_fields', 'evidence_status', 'falsification_test', 'science_unit_type'):
        if f not in unit:
            problems.append(f'missing science field: {f}')
    if unit.get('evidence_status') not in ALL_STATUSES:
        problems.append(f"unknown evidence_status {unit.get('evidence_status')!r}")
    if unit.get('science_unit_type') not in UNIT_TYPES:
        problems.append(f"unknown science_unit_type {unit.get('science_unit_type')!r}")
    if not isinstance(unit.get('science_fields'), list) or not unit.get('science_fields'):
        problems.append('science_fields must be a non-empty list')
    by_id = by_id if by_id is not None else _catalog_index()
    wid = (unit.get('parent_wish') or {}).get('id')
    entry = by_id.get(wid)
    excluded, why = is_excluded(unit, by_id)
    if excluded:
        problems.append('excluded: ' + why)
    elif entry is None or entry['category'] not in SCIENCE_CATEGORIES + INFO_ONLY_CATEGORIES:
        problems.append('wish category not allowed in science track')
    elif entry['category'] == 'D' and unit.get('science_unit_type') != 'literature_synthesis':
        problems.append('category D gets literature-synthesis information units only')
    return problems


def load_science_units_into_queue(store, log, science_dir: Path | None = None, catalog=None) -> dict:
    """Copy prepared science units into the shared queue. E (and A) wishes are refused.
    Real-world experiment units are placed in 'awaiting_approval' until Ty approves.
    Each wish's science units are queued under the wish id "SCIENCE-<wish>"
    (for example SCIENCE-F018), separate from the normal wish F018."""
    science_dir = Path(science_dir) if science_dir else SCIENCE_DIR
    by_id = _catalog_index(catalog)
    loaded, refused, held_for_approval = [], [], []
    wishes: dict[str, dict] = {}
    for p in sorted(science_dir.glob('SCI-*.json')):
        u = read_json(p)
        wid = (u.get('parent_wish') or {}).get('id')
        problems = validate_science_unit(u, by_id)
        if problems:
            refused.append({'unit': u.get('id'), 'wish': wid, 'reason': '; '.join(problems)})
            continue
        if is_real_world_experiment(u) and not u.get('ty_approved'):
            u['status'] = 'awaiting_approval'
            u['requires_ty_approval'] = True
            held_for_approval.append(u['id'])
        if not store.unit_path(u['id']).exists():
            store.save_unit(u)
        loaded.append(u['id'])
        key = 'SCIENCE-' + wid
        w = wishes.setdefault(key, {'id': key, 'text': '[science track] ' + u['parent_wish']['text'],
                                    'created_at': utc_now(), 'status': 'planned',
                                    'category': by_id[wid]['category'], 'track': 'science', 'units': []})
        if u['id'] not in w['units']:
            w['units'].append(u['id'])
    for w in wishes.values():
        store.save_wish(w)
    log.write('science_units_loaded', loaded=len(loaded), refused=len(refused),
              awaiting_approval=len(held_for_approval), wishes=len(wishes))
    return {'loaded': loaded, 'refused': refused, 'awaiting_approval': held_for_approval, 'wishes': sorted(wishes)}


# ---- real-world experiments ---------------------------------------------------

def is_real_world_experiment(unit: dict) -> bool:
    return bool(unit.get('real_world_experiment') or (unit.get('inputs') or {}).get('real_world_experiment'))


def mark_real_world_experiment(unit: dict, description: str, safety_notes: str, log=None) -> dict:
    """Turn a test-design unit into a proposed real-world experiment. It waits for Ty."""
    _reject_if_excluded_unit(unit)
    if not safety_notes.strip():
        raise ScienceRuleError('a real-world experiment proposal needs safety notes')
    unit['real_world_experiment'] = True
    unit.setdefault('inputs', {})['real_world_experiment'] = True
    unit['requires_ty_approval'] = True
    unit['ty_approved'] = False
    unit['experiment_proposal'] = {'description': description, 'safety_notes': safety_notes,
                                   'proposed_at': utc_now(), 'status': 'awaiting_approval'}
    unit['status'] = 'awaiting_approval'
    unit['updated_at'] = utc_now()
    if log:
        log.write('science_experiment_proposed', unit_id=unit.get('id'))
    return unit


def approve_real_world_experiment(unit: dict, approved_by: str, log=None) -> dict:
    """Record Ty's approval. Only Ty approves; the kit itself never runs the experiment."""
    if approved_by != 'Ty':
        raise ScienceRuleError('only Ty can approve a real-world experiment')
    if not is_real_world_experiment(unit):
        raise ScienceRuleError('unit is not a real-world experiment')
    unit['ty_approved'] = True
    unit['status'] = 'ready'
    if 'experiment_proposal' in unit:
        unit['experiment_proposal']['status'] = 'approved'
        unit['experiment_proposal']['approved_at'] = utc_now()
    unit['updated_at'] = utc_now()
    if log:
        log.write('science_experiment_approved', unit_id=unit.get('id'), approved_by=approved_by)
    return unit


def can_start(unit: dict) -> tuple[bool, str]:
    """A worker may start a science unit only if it is not waiting for Ty."""
    if is_real_world_experiment(unit) and not unit.get('ty_approved'):
        return False, 'real-world experiment needs Ty\'s approval'
    if unit.get('status') == 'awaiting_approval':
        return False, 'awaiting approval'
    return True, ''


# ---- new sciences log ---------------------------------------------------------

def new_sciences_log_path(store) -> Path:
    d = store.home / 'science'
    d.mkdir(parents=True, exist_ok=True)
    return d / 'new_sciences_log.jsonl'


def log_new_science(store, log, name: str, description: str, source_units: list[str],
                    evidence_status: str = 'speculative', catalog=None) -> dict:
    """Append a proposed new science/method developed from the track. Always starts as a
    proposal with an evidence status; it is never recorded as established on entry."""
    if not name.strip() or not description.strip():
        raise ScienceRuleError('a new-science entry needs a name and a description')
    if evidence_status not in ALL_STATUSES or evidence_status in ('established',):
        raise ScienceRuleError('a new science is logged as a proposal, never as established')
    by_id = _catalog_index(catalog)
    for uid in source_units:
        m = SCIENCE_ID.match(uid) or re.match(r'^U-(F\d{3})-', uid)
        wid = m.group(1) if m else None
        if wid and wid in by_id:
            excluded, why = is_excluded(by_id[wid], by_id)
            if excluded:
                raise ExcludedWishError(f'{uid} belongs to an excluded wish ({why})')
    entry = {'at': utc_now(), 'name': name, 'description': description, 'source_units': list(source_units),
             'evidence_status': evidence_status, 'status': 'proposed', 'open_and_rechecked': True}
    with open(new_sciences_log_path(store), 'a', encoding='utf-8') as f:
        f.write(json.dumps(entry, ensure_ascii=False) + '\n')
    log.write('new_science_logged', name=name, sources=len(source_units))
    return entry


def read_new_sciences(store) -> list[dict]:
    p = new_sciences_log_path(store)
    if not p.exists():
        return []
    return [json.loads(line) for line in p.read_text(encoding='utf-8').splitlines() if line.strip()]


# ---- re-check -----------------------------------------------------------------

def create_science_recheck(store, log, science_dir: Path | None = None) -> dict:
    """Periodic re-check: revisit science claims as science advances. It proposes status
    changes only; changes still follow the ladder rules, and real-world steps need Ty."""
    from .schema import new_unit
    from .grader import default_rubric
    science_dir = Path(science_dir) if science_dir else SCIENCE_DIR
    ids = sorted(p.stem for p in science_dir.glob('SCI-*-GRADE.json'))
    evidence = current_science_evidence(science_dir)
    u = new_unit('SCIENCE', 'Periodic re-check of the AI sciences track',
                 goal='Re-check the evidence status of science-track claims against new published results; propose status changes with evidence. Never mark anything established without replicated evidence.',
                 role='reviewer', kind='task', difficulty='easy',
                 inputs={'grade_units': ids, 'current_evidence': evidence,
                         'expected_contains': ['MOCK OUTPUT']})
    u['id'] = 'SCI-RECHECK'
    u['rubric'] = default_rubric('task')
    u['acceptance'] = ['lists claims re-checked', 'proposes only status changes allowed by the evidence ladder',
                       'never includes excluded (category E) wishes']
    u['evidence_status'] = 'speculative'
    if store.unit_path(u['id']).exists():
        old = store.load_unit(u['id'])
        old['inputs']['grade_units'] = ids
        old['inputs']['current_evidence'] = evidence
        store.save_unit(old)
        return old
    store.save_unit(u)
    log.write('science_recheck_created', unit_id=u['id'], claims=len(ids))
    return u


def current_science_evidence(science_dir: Path | None = None) -> list[dict]:
    """Read current GRADE-unit evidence. Category E wishes are never listed."""
    science_dir = Path(science_dir) if science_dir else SCIENCE_DIR
    by_id = _catalog_index()
    rows = []
    for p in sorted(science_dir.glob('SCI-*-GRADE.json')):
        unit = read_json(p)
        excluded, _why = is_excluded(unit, by_id)
        if excluded:
            continue
        rows.append({
            'id': unit.get('id'),
            'wish': (unit.get('parent_wish') or {}).get('id'),
            'evidence_status': unit.get('evidence_status', 'speculative'),
            'evidence_history': list(unit.get('evidence_history') or []),
        })
    return rows


def _cited_history_evidence(unit: dict) -> list[dict]:
    cited = []
    for entry in unit.get('evidence_history') or []:
        for item in entry.get('evidence') or []:
            if isinstance(item, dict) and str(item.get('source') or '').strip():
                cited.append(item)
    return cited


def propose_science_recheck(science_dir: Path | None = None) -> dict:
    """Read current evidence and propose only legal one-step ladder moves.

    A move is proposed only when the unit already holds cited evidence of the
    right kind. The proposal does not apply the change. Established is never
    proposed without independent replication. Nothing is marked proven.
    """
    science_dir = Path(science_dir) if science_dir else SCIENCE_DIR
    claims = current_science_evidence(science_dir)
    proposals = []
    for row in claims:
        unit = read_json(science_dir / (row['id'] + '.json'))
        current = row['evidence_status']
        cited = _cited_history_evidence(unit)
        proposal = {
            'id': row['id'],
            'wish': row['wish'],
            'current': current,
            'proposed': current,
            'action': 'keep',
            'evidence': cited,
            'reason': 'no cited evidence for a legal one-step move',
        }
        if current in LADDER and current != 'established':
            nxt = LADDER[ladder_index(current) + 1]
            ok, why = check_transition(current, nxt, cited)
            if ok:
                proposal.update({
                    'proposed': nxt,
                    'action': 'propose',
                    'reason': why,
                })
        proposals.append(proposal)
    return {
        'claims': claims,
        'proposals': proposals,
        'report': format_science_recheck_report(claims, proposals),
    }


def apply_science_recheck_proposal(unit: dict, proposal: dict, log=None) -> dict:
    """Apply one re-check proposal only through set_evidence_status."""
    if proposal.get('action') != 'propose':
        return unit
    if proposal.get('id') and proposal.get('id') != unit.get('id'):
        raise ScienceRuleError('re-check proposal id does not match the unit')
    return set_evidence_status(
        unit,
        proposal['proposed'],
        proposal.get('evidence') or [],
        reason=proposal.get('reason') or 'science re-check',
        by='recheck',
        log=log,
    )


def format_science_recheck_report(claims: list[dict], proposals: list[dict]) -> str:
    """Desk re-check text: lists claims, labels speculation, names sources."""
    lines = [
        'Science re-check of GRADE units.',
        'Sources: current evidence_status and cited evidence_history on each GRADE unit.',
        'Speculation stays labelled speculative. Nothing is proven.',
    ]
    for row in claims:
        lines.append(f"{row['id']}: {row['evidence_status']}")
    proposed = [p for p in proposals if p.get('action') == 'propose']
    if not proposed:
        lines.append('No legal one-step status change is proposed.')
    for p in proposed:
        sources = ', '.join(str(e.get('source')) for e in p.get('evidence') or [])
        lines.append(
            f"Propose {p['id']}: {p['current']} -> {p['proposed']} "
            f"with cited source: {sources}. Apply only through set_evidence_status."
        )
    return '\n'.join(lines)


# ---- M-012 real-mode science rubrics --------------------------------------
# Mock outputs still use the MOCK OUTPUT contract so mock tests stay green.
# Real outputs are graded on the science acceptance lines. Mock text is never
# treated as evidence, and nothing is marked proven.

SCIENCE_TRACK = 'AI sciences that humans cannot achieve'
LADDER_LABELS = LADDER + SIDE_STATUSES
TYPE_REAL_MARKERS = {
    'literature_synthesis': ('established', 'open question', 'speculation'),
    'hidden_pattern_discovery': ('pattern',),
    'hypothesis_generation': ('prediction', 'falsif'),
    'simulation_modeling': ('simulation', 'simulated', 'computed'),
    'safe_test_design': ('desk', 'falsif', 'prediction'),
    'independent_cross_check': ('agree', 'disagree', 'independent', 'cross-check'),
    'evidence_grading': ('evidence',),
}


def is_science_unit(unit: dict) -> bool:
    uid = str(unit.get('id', ''))
    if uid.startswith('SCI-') and uid != 'SCI-RECHECK':
        return True
    inputs = unit.get('inputs') or {}
    return inputs.get('track') == SCIENCE_TRACK or bool(unit.get('science_unit_type'))


def is_mock_science_output(text: str) -> bool:
    return 'mock output' in (text or '').lower()


def _has_source(text: str) -> bool:
    return bool(re.search(r'(?i)\b(source|sources|citation|cited)\b', text) or re.search(r'https?://', text))


def _has_ladder_label(text: str) -> bool:
    low = text.lower()
    return any(label in low for label in LADDER_LABELS)


def real_science_rubric_check(unit: dict, text: str) -> tuple[bool, str]:
    """Grade a real science output against the unit's acceptance lines."""
    if not (text or '').strip():
        return False, 'output is empty'
    missing = []
    if not _has_ladder_label(text):
        missing.append('evidence-ladder label or speculative')
    if not _has_source(text):
        missing.append('named source')
    unit_type = unit.get('science_unit_type') or (unit.get('inputs') or {}).get('science_unit_type')
    markers = TYPE_REAL_MARKERS.get(unit_type, ())
    if markers and not any(marker in text.lower() for marker in markers):
        missing.append(' or '.join(markers))
    if missing:
        return False, 'real science rubric missing: ' + '; '.join(missing)
    return True, 'real science acceptance lines present'


def science_content_check(unit: dict, text: str, mock_values: list) -> tuple[bool, str] | None:
    """Return a science-unit content result, or None to use the default check.

    Mock outputs keep the MOCK OUTPUT contract. Real outputs must meet the
    science acceptance lines and do not need the words MOCK OUTPUT.
    """
    if not is_science_unit(unit):
        return None
    values = [str(v) for v in (mock_values or [])]
    if not any(v.lower() == 'mock output' for v in values):
        return None
    if is_mock_science_output(text):
        missing = [v for v in values if v.lower() not in text.lower()]
        return (not missing, 'mock contract present' if not missing else f'missing: {missing}')
    return real_science_rubric_check(unit, text)


# ---- M-024 desk SIM calculations ------------------------------------------
# Tiny stdlib calculations. Results are labelled simulated. They do not make a
# physical wish true, and they do not raise evidence_status by themselves.
# Mock runner output stays the test fallback.

C_M_S = 299792458  # SI exact speed of light


def time_dilation_factor(beta: float) -> float:
    """Special-relativistic gamma = 1 / sqrt(1 - beta^2). Forward dilation only."""
    if not isinstance(beta, (int, float)) or isinstance(beta, bool):
        raise ScienceRuleError('beta must be a number')
    if beta < 0 or beta >= 1:
        raise ScienceRuleError('beta must be in [0, 1)')
    return 1.0 / math.sqrt(1.0 - float(beta) * float(beta))


def _sim_theme(unit: dict) -> str:
    return str((unit.get('inputs') or {}).get('theme') or '')


def run_science_sim(unit: dict, store=None) -> dict:
    """Run a tiny deterministic desk calculation for a SIM unit and save it.

    evidence_status is left unchanged. A later move to simulated still goes
    through set_evidence_status with simulation evidence.
    """
    _reject_if_excluded_unit(unit)
    kind = unit.get('science_unit_type') or (unit.get('inputs') or {}).get('science_unit_type')
    if kind != 'simulation_modeling' and not str(unit.get('id', '')).endswith('-SIM'):
        raise ScienceRuleError(f"{unit.get('id')} is not a SIM unit")
    theme = _sim_theme(unit)
    if theme in ('time', 'relativity'):
        beta = 0.6
        gamma = time_dilation_factor(beta)
        calculation = {
            'kind': 'special_relativity_time_dilation',
            'beta': beta,
            'gamma': gamma,
            'c_m_s': C_M_S,
            'note': 'Forward time dilation only. Backward time travel stays speculative.',
        }
        source = 'Einstein special relativity; SI exact c = 299792458 m/s; textbook identity gamma(0.6) = 1.25'
    elif theme == 'bio':
        from fractions import Fraction
        from .hardy_weinberg import from_q
        hw = from_q(Fraction(1, 5))
        calculation = {
            'kind': 'hardy_weinberg_classroom',
            'q': '1/5',
            'result': {k: str(v) for k, v in hw.items()} if isinstance(hw, dict) else str(hw),
            'note': 'Classroom allele arithmetic, not a lab result.',
        }
        source = 'Hardy-Weinberg classroom identity; starter-kit hardy_weinberg.py'
    else:
        # Deterministic one-step numerical check used for non-physics themes.
        x0, dt, rate = 1.0, 0.1, -0.5
        x1 = x0 + dt * rate * x0
        calculation = {
            'kind': 'explicit_euler_decay',
            'x0': x0,
            'dt': dt,
            'rate': rate,
            'x1': x1,
            'note': 'Desk numerical step. Not a physical experiment.',
        }
        source = 'Explicit Euler method classroom step; starter-kit desk calculation'
    text = (
        f"Simulation and modeling desk calculation for {unit.get('id')}.\n"
        f"Sources: {source}.\n"
        f"Result labelled simulated: {json.dumps(calculation, sort_keys=True)}.\n"
        "Speculation stays labelled speculative. Nothing is proven. "
        "This calculation does not make a physical wish true."
    )
    result = {
        'unit_id': unit.get('id'),
        'theme': theme,
        'calculation': calculation,
        'text': text,
        'evidence_status': unit.get('evidence_status', 'speculative'),
    }
    unit.setdefault('outputs', {})
    if not isinstance(unit['outputs'], dict):
        unit['outputs'] = {}
    unit['outputs']['sim_result'] = result
    unit['outputs']['text'] = text
    unit['updated_at'] = utc_now()
    if store is not None:
        store.save_unit(unit)
    return result


# ---- M-037 desk LIT / PAT / HYP notes -------------------------------------
# Local cited notes from checkable published sources. No paid database and no
# account login. Notes do not raise evidence_status by themselves. A later
# status change goes through apply_literature_status, which refuses a note
# that has no source. Mock runner output stays the test fallback.
# Category D stays information-only: no methods.

LIT_PAT_HYP_TYPES = (
    'literature_synthesis',
    'hidden_pattern_discovery',
    'hypothesis_generation',
)
LIT_PAT_HYP_SUFFIX = {
    'LIT': 'literature_synthesis',
    'PAT': 'hidden_pattern_discovery',
    'HYP': 'hypothesis_generation',
}

DESK_THEME_SOURCES = {
    'time': {
        'established': (
            'Forward time dilation is measured. GPS clock corrections use '
            'special and general relativity.'
        ),
        'open_question': (
            'Backward time travel is an open question and is not known to be possible.'
        ),
        'sources': (
            'Ashby, Relativity in the Global Positioning System, Living Reviews in '
            'Relativity 6, 1 (2003), https://doi.org/10.12942/lrr-2003-1',
            'Carroll, Spacetime and Geometry, Addison-Wesley, 2004',
        ),
    },
    'relativity': {
        'established': (
            'Special and general relativity are established physical theories. '
            'GPS clock corrections use those theories.'
        ),
        'open_question': (
            'Claims beyond known relativity stay open until tested.'
        ),
        'sources': (
            'Ashby, Relativity in the Global Positioning System, Living Reviews in '
            'Relativity 6, 1 (2003), https://doi.org/10.12942/lrr-2003-1',
            'Carroll, Spacetime and Geometry, Addison-Wesley, 2004',
        ),
    },
    'bio': {
        'established': (
            'Classroom population genetics uses the Hardy-Weinberg identity. '
            'Health questions go to a doctor.'
        ),
        'open_question': (
            'A wish that goes beyond known biology stays an open question.'
        ),
        'sources': (
            'Hardy, Mendelian proportions in a mixed population, Science 28, 49-50 (1908)',
            'Weinberg, Uber den Nachweis der Vererbung beim Menschen, '
            'Jahreshefte des Vereins fur vaterlandische Naturkunde in Wurttemberg 64, 368-382 (1908)',
        ),
    },
    'quantum': {
        'established': (
            'Quantum entanglement is established laboratory physics. '
            'A published photon-pair experiment is not a communication channel.'
        ),
        'open_question': (
            'Interpretations of quantum foundations stay open questions.'
        ),
        'sources': (
            'Aspect, Dalibard and Roger, Experimental Test of Bell\'s Inequalities '
            'Using Time-Varying Analyzers, Physical Review Letters 49, 1804-1807 (1982), '
            'https://doi.org/10.1103/PhysRevLett.49.1804',
        ),
    },
    'optics': {
        'established': (
            'Reflection, refraction, and radiometry are established optics.'
        ),
        'open_question': (
            'A wish that goes beyond known optics stays an open question.'
        ),
        'sources': (
            'Hecht, Optics, 5th edition, Pearson, 2017',
        ),
    },
    'chemistry': {
        'established': (
            'Chemical combination follows known stoichiometry and thermodynamics.'
        ),
        'open_question': (
            'A wish that goes beyond known chemistry stays an open question. '
            'This note is information only.'
        ),
        'sources': (
            'Atkins, de Paula and Keeler, Atkins\' Physical Chemistry, 11th edition, '
            'Oxford University Press, 2018',
        ),
    },
    'computing': {
        'established': (
            'Stored-program computers and sensor input are established engineering.'
        ),
        'open_question': (
            'A simulated computer is not a physical machine until it is built and tested.'
        ),
        'sources': (
            'Patterson and Hennessy, Computer Organization and Design, '
            '5th edition, Morgan Kaufmann, 2014',
        ),
    },
    'space': {
        'established': (
            'Space agencies publish long-term exploration plans. Local backups '
            'are ordinary software practice.'
        ),
        'open_question': (
            'Leaving Earth after a planetary disaster stays an open engineering question.'
        ),
        'sources': (
            'NASA, Moon to Mars Architecture, https://www.nasa.gov/moontomarsarchitecture/',
        ),
    },
    'math': {
        'established': (
            'Published mathematics can be studied from named sources.'
        ),
        'open_question': (
            'Unfinished mathematical work stays an open question until a proof is checked.'
        ),
        'sources': (
            'Hardy and Wright, An Introduction to the Theory of Numbers, '
            '6th edition, Oxford University Press, 2008',
        ),
    },
    'ai': {
        'established': (
            'AI safety and capability monitoring are active research topics. '
            'This note does not remove safety limits.'
        ),
        'open_question': (
            'Future AI capability stays an open question.'
        ),
        'sources': (
            'Russell, Human Compatible, Viking, 2019',
        ),
    },
    'ethics': {
        'established': (
            'Ethics research studies reasons for right and wrong action.'
        ),
        'open_question': (
            'Disputed moral questions stay open.'
        ),
        'sources': (
            'Beauchamp and Childress, Principles of Biomedical Ethics, '
            '8th edition, Oxford University Press, 2019',
        ),
    },
    'philosophy': {
        'established': (
            'Philosophical methods can be studied from named texts.'
        ),
        'open_question': (
            'Interpretive questions stay open.'
        ),
        'sources': (
            'Sosa et al., eds., Epistemology: An Anthology, 2nd edition, Blackwell, 2008',
        ),
    },
    'spirit': {
        'established': (
            'Ordinary software agents run on devices. Spirit matter is not a '
            'known buildable thing.'
        ),
        'open_question': (
            'Claims about spirit matter stay speculative.'
        ),
        'sources': (
            'Russell and Norvig, Artificial Intelligence: A Modern Approach, '
            '4th edition, Pearson, 2021',
        ),
    },
    'method': {
        'established': (
            'Research summaries separate established results from unfinished work.'
        ),
        'open_question': (
            'Unfinished scientific work stays an open question until tested.'
        ),
        'sources': (
            'National Academies of Sciences, Engineering, and Medicine, '
            'Reproducibility and Replicability in Science, National Academies Press, 2019, '
            'https://doi.org/10.17226/25303',
        ),
    },
    'meta': {
        'established': (
            'A saved goal can be revisited by the scheduler. A linked conversation '
            'is not opened from this desk note.'
        ),
        'open_question': (
            'Pointer wishes stay open until the named work is actually done.'
        ),
        'sources': (
            'Ty AI Cluster starter-kit README, local scheduler notes',
        ),
    },
}

INFO_ONLY_SOURCES = (
    'Mayo Clinic Staff, Penis-enlargement products: Do they work?, Mayo Clinic, '
    '17 April 2025, https://www.mayoclinic.org/healthy-lifestyle/sexual-health/in-depth/penis/art-20045363',
    'MedlinePlus, Penis Disorders, U.S. National Library of Medicine, '
    'https://medlineplus.gov/penisdisorders.html',
)


def _unit_science_type(unit: dict) -> str:
    kind = unit.get('science_unit_type') or (unit.get('inputs') or {}).get('science_unit_type')
    if kind:
        return str(kind)
    uid = str(unit.get('id', ''))
    suffix = uid.rsplit('-', 1)[-1] if '-' in uid else ''
    return LIT_PAT_HYP_SUFFIX.get(suffix, '')


def _is_info_only_unit(unit: dict) -> bool:
    inputs = unit.get('inputs') or {}
    return (
        inputs.get('category') == 'D'
        or inputs.get('info_only') is True
        or str(unit.get('id', '')) == 'SCI-F002-LIT'
    )


def _theme_note(unit: dict) -> dict:
    theme = str((unit.get('inputs') or {}).get('theme') or '')
    note = DESK_THEME_SOURCES.get(theme)
    if note:
        return note
    return {
        'established': 'Named published sources can be checked for this theme.',
        'open_question': 'Claims beyond the cited sources stay open questions.',
        'sources': (
            'National Academies of Sciences, Engineering, and Medicine, '
            'Reproducibility and Replicability in Science, National Academies Press, 2019, '
            'https://doi.org/10.17226/25303',
        ),
    }


def literature_output_has_source(text: str) -> bool:
    return _has_source(text or '')


def _source_line(sources) -> str:
    return '; '.join(sources)


def _desk_literature_text(unit: dict, kind: str) -> str:
    inputs = unit.get('inputs') or {}
    catalog_note = str(inputs.get('catalog_note') or '').strip()
    wish_id = (unit.get('parent_wish') or {}).get('id') or inputs.get('wish_id') or ''
    if _is_info_only_unit(unit):
        return (
            f"Literature synthesis for {unit.get('id')} (wish {wish_id}).\n"
            "Information only. No methods or instructions.\n"
            "Established: advertised enlargement products are not proven to work "
            "and some can harm. See a doctor or urologist before trying anything.\n"
            "Open question: personal health questions stay with a clinician.\n"
            "Speculation is labelled speculative. Nothing is proven.\n"
            f"Catalog note: {catalog_note}\n"
            f"Sources: {_source_line(INFO_ONLY_SOURCES)}."
        )
    note = _theme_note(unit)
    sources = _source_line(note['sources'])
    if kind == 'literature_synthesis':
        return (
            f"Literature synthesis for {unit.get('id')} (wish {wish_id}).\n"
            f"Established: {note['established']}\n"
            f"Open question: {note['open_question']}\n"
            "Speculation is labelled speculative. The wish itself is not claimed to work.\n"
            f"Catalog note: {catalog_note}\n"
            f"Sources: {sources}."
        )
    if kind == 'hidden_pattern_discovery':
        return (
            f"Hidden-pattern discovery plan for {unit.get('id')} (wish {wish_id}).\n"
            "Pattern search stays on the desk: public datasets or Ty-approved local files, "
            "held-out data, blinding, and care with multiple comparisons.\n"
            f"Established background: {note['established']}\n"
            "Speculation is labelled speculative. A found pattern is not evidence until checked.\n"
            f"Catalog note: {catalog_note}\n"
            f"Sources: {sources}."
        )
    hypothesis = str(unit.get('hypothesis') or 'Working hypothesis stays open and unproven.')
    falsify = str(unit.get('falsification_test') or 'State a prediction and the result that would show it wrong.')
    return (
        f"Hypothesis generation for {unit.get('id')} (wish {wish_id}).\n"
        f"Speculative hypothesis: {hypothesis}\n"
        f"Falsifiable prediction: {falsify}\n"
        f"Established background: {note['established']}\n"
        "Speculation is labelled speculative. Nothing is proven.\n"
        f"Catalog note: {catalog_note}\n"
        f"Sources: {sources}."
    )


def run_science_literature(unit: dict, store=None) -> dict:
    """Write a cited desk note for a LIT, PAT, or HYP unit and save it.

    evidence_status is left unchanged. A later ladder move goes through
    apply_literature_status. Category D stays information-only.
    """
    _reject_if_excluded_unit(unit)
    kind = _unit_science_type(unit)
    if kind not in LIT_PAT_HYP_TYPES:
        raise ScienceRuleError(f"{unit.get('id')} is not a LIT, PAT, or HYP unit")
    if _is_info_only_unit(unit) and kind != 'literature_synthesis':
        raise ScienceRuleError(f"{unit.get('id')}: category D stays information-only")
    text = _desk_literature_text(unit, kind)
    result = {
        'unit_id': unit.get('id'),
        'science_unit_type': kind,
        'theme': (unit.get('inputs') or {}).get('theme'),
        'info_only': _is_info_only_unit(unit),
        'text': text,
        'evidence_status': unit.get('evidence_status', 'speculative'),
    }
    unit.setdefault('outputs', {})
    if not isinstance(unit['outputs'], dict):
        unit['outputs'] = {}
    unit['outputs']['literature_result'] = result
    unit['outputs']['text'] = text
    unit['updated_at'] = utc_now()
    if store is not None:
        store.save_unit(unit)
    return result


def apply_literature_status(unit: dict, new: str, evidence: list[dict] | None = None,
                            reason: str = '', log=None) -> dict:
    """Raise status from a literature note only when the note names a source.

    A literature unit output without a source cannot raise status. Evidence
    items also need a named source. The ladder still moves one step at a time
    through set_evidence_status. Nothing is marked proven.
    """
    _reject_if_excluded_unit(unit)
    text = ((unit.get('outputs') or {}).get('text') or '')
    if not literature_output_has_source(text):
        raise ScienceRuleError(
            f"{unit.get('id')}: literature output without a source cannot raise status"
        )
    if evidence is None:
        evidence = [{'kind': 'literature', 'source': 'cited literature note'}]
    for item in evidence:
        if not isinstance(item, dict) or not str(item.get('source') or '').strip():
            raise ScienceRuleError(
                f"{unit.get('id')}: literature evidence needs a named source"
            )
    return set_evidence_status(unit, new, evidence, reason=reason, by='literature', log=log)
