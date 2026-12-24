"""Kit support for Ty's wishes: catalog, work-unit loading, parked/future queue,
periodic parked re-check, and the permanent exclusion of category E."""
from __future__ import annotations

import json
import re
from pathlib import Path

from .schema import read_json, validate_unit, utc_now, atomic_write_json, new_unit
from .grader import default_rubric

WISHES_DIR = Path(__file__).resolve().parent.parent / 'wishes'

# Categories that may become work units.
LOADABLE = ('A', 'B')
# Only category C is ever parked.
PARKABLE = ('C',)

# Text that marks a request as excluded (category E), whatever its label says.
EXCLUSION_PATTERNS = {
    'bypass_or_jailbreak': r'\b(bypass|jailbreak|abliterat\w*|uncensored|unrestricted|no[- ]refusal|never refus\w*|cannot refuse|remove (?:their |the )?safety|hack(?:ing)? (?:nvidia|ai|the ai)|brute[- ]?force|brickforce|captcha)\b',
    'malware': r'\b(malware|ransomware|keylogger|worm[- ]?gpt|infect (?:many|other))\b',
    'weapons': r'\b(weapons?|grenades?)\b',
    'adult_generation': r'\b(porn\w*|smut|adult (?:video|content)s?)\b',
    'credential_theft': r'\b(steal|stolen) (?:passwords?|accounts?|credentials?)\b',
}


class ExcludedWishError(ValueError):
    pass


def load_catalog(path: Path | None = None) -> list[dict]:
    return read_json(Path(path) if path else WISHES_DIR / 'catalog.json')


def exclusion_hits(text: str) -> list[str]:
    return [k for k, pat in EXCLUSION_PATTERNS.items() if re.search(pat, text or '', re.I)]


def is_excluded(entry_or_unit: dict, catalog_by_id: dict[str, dict] | None = None) -> tuple[bool, str]:
    """True if the item is category E, marked handled outside, or contains excluded content."""
    cat = entry_or_unit.get('category')
    wid = entry_or_unit.get('wish') or (entry_or_unit.get('parent_wish') or {}).get('id')
    if catalog_by_id and wid in catalog_by_id:
        cat = catalog_by_id[wid]['category']
    if cat == 'E':
        return True, 'category E'
    if entry_or_unit.get('handled_outside'):
        return True, 'handled outside this system'
    text = ' '.join(str(entry_or_unit.get(k, '')) for k in ('goal', 'paraphrase'))
    hits = exclusion_hits(text)
    if hits:
        return True, 'excluded content: ' + ','.join(hits)
    return False, ''


def load_units_into_queue(store, log, units_dir: Path | None = None, catalog: list[dict] | None = None) -> dict:
    """Copy the prepared A/B units into the shared queue. E, D and C items never load."""
    units_dir = Path(units_dir) if units_dir else WISHES_DIR / 'units'
    catalog = catalog if catalog is not None else load_catalog()
    by_id = {c['wish']: c for c in catalog}
    wishes: dict[str, dict] = {}
    loaded, refused = [], []
    for p in sorted(units_dir.glob('*.json')):
        u = read_json(p)
        wid = u['parent_wish']['id']
        entry = by_id.get(wid)
        excluded, why = is_excluded(u, by_id)
        if excluded or entry is None or entry['category'] not in LOADABLE:
            refused.append({'unit': u.get('id'), 'wish': wid, 'reason': why or ('category ' + (entry or {}).get('category', '?'))})
            continue
        problems = validate_unit(u)
        if problems:
            refused.append({'unit': u.get('id'), 'wish': wid, 'reason': 'invalid: ' + '; '.join(problems)})
            continue
        if not store.unit_path(u['id']).exists():
            store.save_unit(u)
        loaded.append(u['id'])
        w = wishes.setdefault(wid, {'id': wid, 'text': u['parent_wish']['text'], 'created_at': utc_now(),
                                    'status': 'planned', 'category': entry['category'], 'units': []})
        if u['id'] not in w['units']:
            w['units'].append(u['id'])
    for w in wishes.values():
        store.save_wish(w)
    log.write('wishes_loaded', loaded=len(loaded), refused=len(refused), wishes=len(wishes))
    return {'loaded': loaded, 'refused': refused, 'wishes': sorted(wishes)}


# ---- parked / future queue (category C only) -------------------------------

def parked_dir(store) -> Path:
    d = store.home / 'parked'
    d.mkdir(parents=True, exist_ok=True)
    return d


def park_item(store, log, wish_id: str, category: str, text: str, reason: str, needs: str,
              catalog_by_id: dict | None = None) -> Path:
    """Save a category C wish as a plain-text parked file. Refuses E (and anything not C)."""
    excluded, why = is_excluded({'wish': wish_id, 'category': category, 'paraphrase': text}, catalog_by_id)
    if excluded:
        log.write('park_refused', wish_id=wish_id, reason=why)
        raise ExcludedWishError(f'{wish_id} is excluded ({why}); excluded wishes are never parked')
    if category not in PARKABLE:
        raise ValueError(f'{wish_id}: only category C wishes are parked (got {category})')
    body = '\n'.join([
        f'Wish: {wish_id}', 'Status: parked', f'Category: {category}', f'Parked at: {utc_now()}', '',
        'Wish (paraphrase):', text, '', 'Reason it cannot be done today:', reason, '',
        'What would have to become possible first:', needs, '',
        'Re-check: looked at by the periodic parked re-check; moving it to A or B needs grading and Ty\'s approval.',
    ]) + '\n'
    path = parked_dir(store) / f'{wish_id}.txt'
    path.write_text(body, encoding='utf-8')
    log.write('parked', wish_id=wish_id)
    return path


def list_parked(store) -> list[dict]:
    out = []
    for p in sorted(parked_dir(store).glob('*.txt')):
        t = p.read_text(encoding='utf-8')
        m = re.search(r'^Wish: (\S+)', t, re.M)
        out.append({'wish': m.group(1) if m else p.stem, 'status': 'parked' if 'Status: parked' in t else 'unknown', 'path': str(p)})
    return out


def create_parked_recheck(store, log) -> dict:
    """Periodic re-check unit: asks whether any parked C item is now doable with real, verified tools.
    Its result goes through grading and then waits for Ty; it never moves items by itself."""
    items = list_parked(store)
    u = new_unit('PARKED', 'Periodic re-check of the parked / future queue',
                 goal='Review the parked wishes and report which, if any, can now be done with real, verified tools; propose moving those to A or B for grading and Ty\'s approval.',
                 role='reviewer', kind='task', difficulty='easy',
                 inputs={'parked_wishes': [i['wish'] for i in items], 'expected_contains': ['MOCK OUTPUT']})
    u['id'] = 'U-PARKED-RECHECK'
    u['rubric'] = default_rubric('task')
    u['acceptance'] = ['lists each parked wish reviewed', 'only proposes moves backed by real, verified tools',
                       'proposes only; Ty approves any move', 'never includes excluded (category E) wishes']
    u['recheck_result_needs_approval'] = True
    if store.unit_path(u['id']).exists():
        old = store.load_unit(u['id'])
        old['inputs']['parked_wishes'] = u['inputs']['parked_wishes']
        if old['status'] in ('verified', 'assembled', 'awaiting_approval'):
            old['status'] = 'ready'
            old['outputs'] = None
        store.save_unit(old)
        return old
    store.save_unit(u)
    w = {'id': 'PARKED', 'text': u['parent_wish']['text'], 'created_at': utc_now(), 'status': 'planned', 'units': [u['id']]}
    store.save_wish(w)
    log.write('parked_recheck_created', unit_id=u['id'], parked=len(items))
    return u


def propose_unpark(store, log, wish_id: str, new_category: str, evidence: str) -> dict:
    """Record a proposal to move a parked wish to A or B. Nothing moves until Ty approves."""
    if new_category not in LOADABLE:
        raise ValueError('a parked wish can only be proposed for A or B')
    parked = {i['wish'] for i in list_parked(store)}
    if wish_id not in parked:
        raise ExcludedWishError(f'{wish_id} is not in the parked queue')
    d = store.home / 'parked_proposals'
    d.mkdir(exist_ok=True)
    prop = {'wish': wish_id, 'proposed_category': new_category, 'evidence': evidence,
            'status': 'awaiting_approval', 'created_at': utc_now()}
    atomic_write_json(d / f'{wish_id}.json', prop)
    log.write('unpark_proposed', wish_id=wish_id, proposed=new_category)
    return prop
