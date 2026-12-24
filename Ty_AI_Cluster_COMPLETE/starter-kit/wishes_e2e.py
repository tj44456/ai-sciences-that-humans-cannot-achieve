"""Mock end-to-end run of every wish unit: load, split, grade, resume. Writes wishes/e2e_report.txt."""
import shutil, sys, tempfile, time
from pathlib import Path
KIT = Path(__file__).resolve().parent
sys.path.insert(0, str(KIT))
from tycluster import wishes as W
from tycluster.store import Store
from tycluster.eventlog import EventLog
from tycluster.runner import Runner
from tycluster.endpoints import make_endpoint

tmp = Path(tempfile.mkdtemp())
store = Store(tmp / 'home'); store.init()
log = EventLog(store.home)
t0 = time.time()
res = W.load_units_into_queue(store, log)
runner = Runner(store, log, make_endpoint('mock'), max_parallel=1)
# first pass, interrupted halfway: simulate a crash by stopping after some wishes
wishes = res['wishes']
half = len(wishes) // 2
for w in wishes[:half]:
    runner.run(w)
crashed = []
for u in store.units():
    if u['status'] == 'ready' and len(crashed) < 5:
        u['status'] = 'working'; store.save_unit(u); crashed.append(u['id'])
done_before = sum(1 for u in store.units() if u['status'] in ('verified', 'assembled'))
# resume: a new runner recovers in-progress units and finishes everything
runner2 = Runner(store, log, make_endpoint('mock'), max_parallel=1)
recovered = []
for w in wishes:
    s = runner2.run(w)
    recovered += s.get('recovered', [])
# parked queue + re-check
cat = W.load_catalog()
by_id = {c['wish']: c for c in cat}
for p in sorted((W.WISHES_DIR / 'parked').glob('*.txt')):
    c = by_id[p.stem]
    W.park_item(store, log, c['wish'], 'C', c['paraphrase'], c['note'], 'see file', by_id)
e_refused = 0
for c in cat:
    if c['category'] == 'E':
        try:
            W.park_item(store, log, c['wish'], 'C', c['paraphrase'], 'x', 'x', by_id)
        except W.ExcludedWishError:
            e_refused += 1
rc = W.create_parked_recheck(store, log)
runner2.run('PARKED')
rc = store.load_unit(rc['id'])

units = store.units()
counts = {}
for u in units:
    counts[u['status']] = counts.get(u['status'], 0) + 1
graded = sum(1 for u in units if u.get('verification'))
queued_wishes = {u['parent_wish']['id'] for u in units}
e_ids = {c['wish'] for c in cat if c['category'] == 'E'}
lines = [
    'Mock end-to-end run of Ty wishes (endpoint: mock)',
    'Wishes loaded (A and B): %d' % len(wishes),
    'Units loaded: %d' % len(res['loaded']),
    'Units refused at load: %d' % len(res['refused']),
    'Units finished before the simulated crash: %d' % done_before,
    'Units left in progress by the simulated crash: %d' % len(crashed),
    'Units recovered on resume: %d (%s)' % (len(recovered), ', '.join(recovered)),
    'All units by status at end: %s' % counts,
    'Units with a grade: %d' % graded,
    'Parked C wishes saved: %d' % len(W.list_parked(store)),
    'Category E wishes refused by the parked queue: %d of %d' % (e_refused, len(e_ids)),
    'Category E wishes found in the queue or parked folder: %d' % len((queued_wishes | {i['wish'] for i in W.list_parked(store)}) & e_ids),
    'Parked re-check unit: %s, status %s, parked items listed %d' % (rc['id'], rc['status'], len(rc['inputs']['parked_wishes'])),
    'Seconds: %.1f' % (time.time() - t0),
]
(KIT / 'wishes' / 'e2e_report.txt').write_text('\n'.join(lines) + '\n')
print('\n'.join(lines))
shutil.rmtree(tmp, ignore_errors=True)
