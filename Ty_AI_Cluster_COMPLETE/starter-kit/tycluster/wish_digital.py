"""F012: a small fully digital wish runner.

This tool queues wish jobs and assigns them to named CPU-like and GPU-like
software workers. Core, GPU, and OS are analogies for the starter kit. It
does not build a computer from scratch, does not claim real hardware, and
does not change tysbox. Mock output does not mark the wish done.
"""
from __future__ import annotations

WISH_ID = "F012"
WISH_TEXT = (
    "Make the wishes run as CPUs and GPUs do inside a real computer, "
    "fully digital, with an OS and software, fully automated."
)
WORKER_KINDS = ("cpu", "gpu")
PIPELINE = ("fetch", "plan", "execute", "verify")


class DigitalSystemError(ValueError):
    """The digital wish runner cannot be completed."""


def _workers(workers) -> list[dict]:
    if not workers:
        raise DigitalSystemError("at least one software worker is required")
    cleaned = []
    names = []
    for item in workers:
        if not isinstance(item, dict):
            raise DigitalSystemError("each worker must be a name and kind")
        name = str(item.get("name", "")).strip()
        kind = str(item.get("kind", "")).strip().lower()
        if not name:
            raise DigitalSystemError("worker name is empty")
        if kind not in WORKER_KINDS:
            raise DigitalSystemError("worker kind must be cpu or gpu")
        names.append(name)
        cleaned.append({"name": name, "kind": kind})
    if len(set(names)) != len(names):
        raise DigitalSystemError("worker names must be unique")
    return cleaned


def _jobs(wishes) -> list[str]:
    if not wishes:
        raise DigitalSystemError("at least one wish job is required")
    jobs = []
    for wish in wishes:
        text = str(wish).strip()
        if not text:
            raise DigitalSystemError("wish job is empty")
        jobs.append(text)
    return jobs


def run_digital_system(wishes, workers) -> dict:
    """Queue wish jobs and run them on named software workers."""
    jobs = _jobs(wishes)
    named = _workers(workers)
    assigned = []
    for index, wish in enumerate(jobs):
        worker = named[index % len(named)]
        assigned.append(
            {
                "job": index + 1,
                "wish": wish,
                "worker": worker["name"],
                "kind": worker["kind"],
                "pipeline": list(PIPELINE),
                "status": "ran",
                "output": (
                    f"Digital software note for F012 job {index + 1} on "
                    f"{worker['name']} ({worker['kind']} analogy)."
                ),
            }
        )
    return {
        "wish_id": WISH_ID,
        "wish": WISH_TEXT,
        "label": "digital_run",
        "done": False,
        "held": False,
        "mock_output_accepted": False,
        "fully_digital": True,
        "hardware": False,
        "complete_computer": False,
        "os_analogy": "starter-kit dispatcher",
        "workers": named,
        "jobs": assigned,
        "limits": (
            "This runner is a small automated digital system. Core, GPU, and "
            "OS are analogies. It does not build a complete computer from "
            "scratch, and it does not change tysbox."
        ),
        "note": (
            "F012 runs wish jobs as software on named CPU-like and GPU-like "
            "workers. This is not a finished wish, and mock output does not "
            "make it done."
        ),
    }


def refuse_build_computer() -> dict:
    """Refuse building a complete computer from scratch."""
    raise DigitalSystemError(
        "a complete computer built from scratch is not realistic on this PC; "
        "this runner stays a small digital system"
    )


def wish_done_from_output(output: str) -> bool:
    """Mock output never marks a wish done. This F012 tool never does either."""
    return False
