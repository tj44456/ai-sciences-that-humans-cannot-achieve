"""Command-line interface.

Examples (run from the starter-kit folder):
  python -m tycluster init    --home ./cluster_home
  python -m tycluster submit  --home ./cluster_home --wish "Plan a garden with a layout, a plant list and a watering schedule"
  python -m tycluster run     --home ./cluster_home --wish-id W-xxxx --endpoint mock --parallel 1
  # If cluster_home/local_endpoint.json is present, omit --endpoint to use that localhost config.
  # --endpoint mock still selects mock. With no config file, the default stays mock.
  python -m tycluster status  --home ./cluster_home
  python -m tycluster approvals --home ./cluster_home
  python -m tycluster approve --home ./cluster_home --approval-id A-xxxx
  python -m tycluster reject  --home ./cluster_home --approval-id A-xxxx

Real local model (example for tysbox, where LM Studio listened on port 1235):
  python -m tycluster run --home ./cluster_home --wish-id W-xxxx --endpoint openai_compatible \
      --base-url http://127.0.0.1:1235/v1 --model qwen3-4b-instruct-2507
"""
from __future__ import annotations

import argparse
import json
import sys

from .approval import ApprovalGate
from .endpoints import EndpointError, make_endpoint, resolve_cli_run_endpoint
from .eventlog import EventLog
from .runner import Runner
from .store import Store


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="tycluster", description="Ty AI Cluster starter kit")
    p.add_argument("command", choices=["init", "submit", "run", "status", "approvals", "approve", "reject", "log",
                        "add-worker", "self-review", "knowledge", "resources"])
    p.add_argument("--home", default="./cluster_home", help="shared folder")
    p.add_argument("--wish", help="wish text (submit)")
    p.add_argument("--wish-id", help="wish id (run/status)")
    p.add_argument("--parallel", default="auto",
                   help="'auto' (default: resource plan, 1-2 on tysbox today), or a whole number; 1 = Slow mode")
    p.add_argument("--endpoint", default=None, choices=["mock", "openai_compatible"],
                   help="mock, or openai_compatible. Omitted: use local_endpoint.json when present, else mock")
    p.add_argument("--base-url", help="e.g. http://127.0.0.1:1235/v1")
    p.add_argument("--model", help="model name as the local server lists it")
    p.add_argument("--api-key-env", help="NAME of an environment variable holding a local key (never the key itself)")
    p.add_argument("--approval-id")
    p.add_argument("--name", help="worker name (add-worker)")
    p.add_argument("--location", default="local", choices=["local", "cloud"], help="add-worker")
    p.add_argument("--proposal", help="proposal text file (self-review)")
    p.add_argument("--unit-id", help="self-review unit id")
    a = p.parse_args(argv)

    store = Store(a.home)
    log = EventLog(a.home)

    if a.command == "init":
        store.init()
        print(f"initialized {store.home.resolve()}")
        return 0

    store.init()
    if a.command == "submit":
        if not a.wish:
            print("--wish is required", file=sys.stderr)
            return 2
        wish = Runner(store, log, make_endpoint("mock")).scheduler.submit_wish(a.wish)
        print(json.dumps({"wish_id": wish["id"], "units": wish["units"]}, indent=2))
        return 0

    if a.command == "run":
        wishes = [a.wish_id] if a.wish_id else [w["id"] for w in store.wishes()]
        try:
            endpoint = resolve_cli_run_endpoint(
                a.endpoint, a.base_url, a.model, a.api_key_env, home=store.home
            )
        except EndpointError as exc:
            print(str(exc), file=sys.stderr)
            return 2
        if a.parallel == "auto":
            parallel = None
        else:
            try:
                parallel = int(a.parallel)
            except ValueError:
                print("--parallel must be 'auto' or a whole number", file=sys.stderr)
                return 2
        runner = Runner(store, log, endpoint, max_parallel=parallel)
        for wid in wishes:
            print(json.dumps(runner.run(wid), indent=2))
        return 0

    if a.command == "status":
        units = store.units(a.wish_id)
        for u in units:
            print(f"{u['id']}  {u['status']:<18} {u.get('assigned_worker') or '-':<14} {u['goal'][:70]}")
        bad = [u["id"] for u in units if not u.get("schema")]
        if bad:
            print("unreadable/invalid units:", bad)
        return 0

    gate = ApprovalGate(store, log)
    if a.command == "approvals":
        for ap in gate.list():
            print(f"{ap['id']}  {ap['decision']:<9} unit {ap['unit_id']}  risk={ap['risk']}  {ap['goal'][:60]}")
        return 0

    if a.command in ("approve", "reject"):
        if not a.approval_id:
            print("--approval-id is required", file=sys.stderr)
            return 2
        ap = gate.decide(a.approval_id, approve=(a.command == "approve"))
        print(json.dumps(ap, indent=2))
        return 0

    if a.command == "add-worker":
        from .improvement import add_worker
        if not a.name:
            print("--name is required", file=sys.stderr)
            return 2
        print(json.dumps(add_worker(store.home, a.name, a.endpoint or "mock", a.location, log,
                                    base_url=a.base_url, model=a.model,
                                    api_key_env=a.api_key_env), indent=2))
        return 0

    if a.command == "self-review":
        from .improvement import create_self_review, finish_self_review
        if a.unit_id and a.proposal:
            unit = finish_self_review(store, log, a.unit_id, Path(a.proposal).read_text(encoding="utf-8"))
        else:
            unit = create_self_review(store, log)
        print(json.dumps({"unit_id": unit["id"], "status": unit["status"], "next_step": unit["next_step"]}, indent=2))
        return 0

    if a.command == "knowledge":
        from .improvement import KnowledgeBase, Standards
        print(KnowledgeBase(store.home).context(4000) or "(knowledge base is empty)")
        print(json.dumps(Standards(store.home).load(), indent=2))
        return 0

    if a.command == "resources":
        from .resources import current_plan, format_plan
        registered = len([w for w in store.workers() if w["role"] in ("worker", "assembler")])
        print(format_plan(current_plan(store.home, registered)))
        return 0

    if a.command == "log":
        for e in log.read():
            print(json.dumps(e, ensure_ascii=False))
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
