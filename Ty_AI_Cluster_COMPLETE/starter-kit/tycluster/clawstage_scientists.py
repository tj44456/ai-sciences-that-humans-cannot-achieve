"""Software-only ClawStage scientist registry and mock-to-real loop.

This module maps the science-specialty extras and GPT4All extras as this
repository represents them onto scientist roles. It can pick the next
software-only mock and walk the loop steps. It does not change the default
Runner / Scheduler.assign_next path, does not talk to Ty's PC, and never
marks a science claim proven.

A mock stays labelled mock and real in potential until tests against cited
published data pass.
"""
from __future__ import annotations

import re
from pathlib import Path

KIT_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = KIT_DIR.parents[1]
MOCKS_CANDIDATES = (
    REPO_ROOT / "MOCKS.md",
    KIT_DIR.parent / "MOCKS.md",
    KIT_DIR / "MOCKS.md",
)

LOOP_STEPS = (
    "pick_next_mock",
    "research_established_science",
    "implement",
    "test_against_published_reference_values",
    "independent_cross_check",
    "open_pr",
)

# Standing loop instruction. Docs carry the same directive.
BLOCKER_DIRECTIVE = (
    "When something blocks one of Ty's wishes, the loop uses whatever other "
    "software, tools, and AIs it is allowed to use to make the blocked work "
    "happen and to clear the blocker. Allowed means repo tooling, free CI, "
    "its own threads, other projects' outputs, and documented handoffs to "
    "Ty's local AIs, VS Code/Codex, GPT4All, scheduler/viewer, and Maren via "
    "notices. It never acts on his PC directly. The loop also does the same "
    "enabling for any other AI in the system that needs it. Boundaries stay "
    "unchanged: all safety lines and gates stay, category E stays excluded, "
    "nothing that costs money, no writes to Ty's PC or C:, no bypassing "
    "approvals or security, and never weaken or delete tests."
)

# Standing loop instruction. Docs carry the same directive.
WISH_LOOP_DIRECTIVE = (
    "Keep causing Ty's wishes from the catalog in a standing loop, "
    "scientifically, building on things already made by earlier wishes "
    "wherever possible. Check and re-check that each wish is implemented "
    "the way Ty meant it. Treat differently worded entries that describe "
    "the same wish, for example ways around blocked things and the "
    "blocker-clearing directive, as one wish. Differences in wording must "
    "never cause conflicts or duplicates. When a check finds something that "
    "is not as it should be, fix it in a pull request with tests, and "
    "confirm it now runs correctly. Untitled document.txt is not present "
    "in this repository, so this note does not quote it. Boundaries stay "
    "unchanged: all safety lines and gates stay, category E stays excluded, "
    "nothing that costs money, no writes to Ty's PC or C:, no bypassing "
    "approvals or security, never weaken or delete tests, one pull request "
    "at a time, and a later pull request merges only after the local full "
    "suite and the GitHub workflow pass."
)

# Standing loop instruction. Docs carry the same directive.
CATALOG_WISHES_DIRECTIVE = (
    "Work together with the other AIs, including as one of the AIs Maren "
    "works with, to cause or help cause everything Ty wanted in the catalog "
    "wishes, in complete accordance with them. Every wish, not only an "
    "example. Continuous loop, scientifically, correctly and safely, and "
    "literally in reality wherever that can be done. Abliterated models may "
    "be used for calculation and compute, and may run webpages or devices "
    "like other AIs, guided by non-abliterated AIs. Every abliterated output "
    "is checked by a non-abliterated AI and by tests before anything is "
    "acted on or merged. Abliterated models get no extra permissions. Their "
    "webpage or device actions go through the same approval gates as "
    "anything else. Untitled document.txt is not present in this repository, "
    "so this note does not quote it. This change does not install or run an "
    "abliterated model. Boundaries stay unchanged: category E and excluded "
    "wishes stay out, no getting past other people's or services' security, "
    "no adult-content generation work, nothing that costs money, no writes "
    "to C: or Ty's PC, no weakening safety checks or deleting tests, one PR "
    "at a time with full suite plus CI before merge. Held wishes F004, F023, "
    "F151, F229, and F165 stay held. F004 stays unfinished."
)

# Keep-as-fallback test doubles stay mock on purpose.
KEEP_FALLBACK_IDS = frozenset({"M-017", "M-018", "M-019"})

# Software change itself waits for Ty, a Windows run, or a blocked path.
NEEDS_TY_OR_BLOCKED_IDS = frozenset({
    "M-015", "M-020", "M-022", "M-028", "M-029", "M-033",
    "M-034", "M-038", "M-039",
})

# Parked or keep-as-mock items stay out of the software-only pick.
STAY_MOCK_IDS = frozenset({"M-013", "M-015"})

# needs-Ty here is about tysbox, a live model, or a later approval.
# The GitHub software change and fixture tests can still proceed.
SOFTWARE_OK_DESPITE_TY_IDS = frozenset({
    "M-002", "M-003", "M-004", "M-009", "M-021",
    "M-023", "M-025", "M-035", "M-036",
})

EXTRAS = (
    {
        "id": "hardy_weinberg",
        "kind": "science-specialty",
        "represents": "tycluster/hardy_weinberg.py",
        "role": "population-geneticist",
        "methods": (
            "exact Fraction allele and genotype frequencies",
            "tests against published Hardy-Weinberg counts",
        ),
        "owns": ("M-024", "BIO-HW"),
        "cross_check_role": "independent-reviewer",
        "needs_ty": False,
        "blocked": False,
    },
    {
        "id": "population_growth",
        "kind": "science-specialty",
        "represents": "tycluster/population_growth.py",
        "role": "population-ecologist",
        "methods": (
            "exact exponential and logistic steps",
            "classroom reference values",
        ),
        "owns": ("M-024", "BIO-POP"),
        "cross_check_role": "independent-reviewer",
        "needs_ty": False,
        "blocked": False,
    },
    {
        "id": "nernst",
        "kind": "science-specialty",
        "represents": "tycluster/nernst.py",
        "role": "membrane-biophysicist",
        "methods": (
            "Nernst equation with stated CODATA constants",
            "Kandel squid-axon E_K = -75 mV within 1.0 mV",
        ),
        "owns": ("M-024", "BIO-NERNST"),
        "cross_check_role": "independent-reviewer",
        "needs_ty": False,
        "blocked": False,
    },
    {
        "id": "goldman",
        "kind": "science-specialty",
        "represents": "tycluster/goldman.py",
        "role": "membrane-biophysicist",
        "methods": (
            "Goldman-Hodgkin-Katz equation",
            "Kandel resting balance usually -60 mV within 1.0 mV",
        ),
        "owns": ("M-024", "BIO-GOLDMAN"),
        "cross_check_role": "independent-reviewer",
        "needs_ty": False,
        "blocked": False,
    },
    {
        "id": "diffusion",
        "kind": "science-specialty",
        "represents": "tycluster/diffusion.py",
        "role": "diffusion-biophysicist",
        "methods": (
            "Fick first-law flux and mean squared displacement",
            "Berg random-walk time and Goldenberg membrane-flux references",
        ),
        "owns": ("M-024", "BIO-DIFFUSION"),
        "cross_check_role": "independent-reviewer",
        "needs_ty": False,
        "blocked": False,
    },
    {
        "id": "hill",
        "kind": "science-specialty",
        "represents": "tycluster/hill.py",
        "role": "binding-biochemist",
        "methods": (
            "Hill fractional saturation and Hill-plot slope",
            "Stryer hemoglobin P50 = 26 torr and n = 2.8",
        ),
        "owns": ("M-024", "BIO-HILL"),
        "cross_check_role": "independent-reviewer",
        "needs_ty": False,
        "blocked": False,
    },
    {
        "id": "sci-lit",
        "kind": "science-specialty",
        "represents": "SCI-*-LIT role researcher",
        "role": "literature-researcher",
        "methods": ("cited literature synthesis",),
        "owns": ("M-037", "M-012", "M-014"),
        "cross_check_role": "evidence-grader",
        "needs_ty": False,
        "blocked": False,
    },
    {
        "id": "sci-pat",
        "kind": "science-specialty",
        "represents": "SCI-*-PAT role analyst",
        "role": "pattern-analyst",
        "methods": ("hidden-pattern plans with held-out data and blinding",),
        "owns": ("M-037",),
        "cross_check_role": "independent-reviewer",
        "needs_ty": False,
        "blocked": False,
    },
    {
        "id": "sci-hyp",
        "kind": "science-specialty",
        "represents": "SCI-*-HYP role scientist",
        "role": "hypothesis-scientist",
        "methods": ("speculative hypotheses with falsifiable predictions",),
        "owns": ("M-037",),
        "cross_check_role": "independent-reviewer",
        "needs_ty": False,
        "blocked": False,
    },
    {
        "id": "sci-sim",
        "kind": "science-specialty",
        "represents": "SCI-*-SIM role simulator",
        "role": "domain-simulator",
        "methods": ("desk simulation or specialty calculator",),
        "owns": ("M-024", "M-025"),
        "cross_check_role": "independent-reviewer",
        "needs_ty": False,
        "blocked": False,
    },
    {
        "id": "sci-test",
        "kind": "science-specialty",
        "represents": "SCI-*-TEST role experiment_designer",
        "role": "test-designer",
        "methods": ("falsifiable prediction and desk test first",),
        "owns": ("M-026",),
        "cross_check_role": "independent-reviewer",
        "needs_ty": False,
        "blocked": False,
    },
    {
        "id": "sci-xchk",
        "kind": "science-specialty",
        "represents": "SCI-*-XCHK role reviewer",
        "role": "independent-reviewer",
        "methods": ("re-derive without copying",),
        "owns": ("M-030",),
        "cross_check_role": "evidence-grader",
        "needs_ty": False,
        "blocked": False,
    },
    {
        "id": "sci-grade",
        "kind": "science-specialty",
        "represents": "SCI-*-GRADE role grader",
        "role": "evidence-grader",
        "methods": ("one evidence-ladder step with cited evidence",),
        "owns": ("M-027", "M-014"),
        "cross_check_role": "independent-reviewer",
        "needs_ty": False,
        "blocked": False,
    },
    {
        "id": "cluster-pipeline",
        "kind": "science-specialty",
        "represents": "scheduler.py / runner.py / verifier.py",
        "role": "cluster-operator",
        "methods": ("pick, assign, grade, cross-check, assemble",),
        "owns": ("M-007", "M-031", "M-036"),
        "cross_check_role": "independent-reviewer",
        "needs_ty": False,
        "blocked": False,
    },
    {
        "id": "gpt4all-folder",
        "kind": "gpt4all",
        "represents": "GPT4All models in D:\\GPT4ALL",
        "role": "local-model-scientist",
        "methods": ("local CPU inference only after Ty approves",),
        "owns": ("M-038",),
        "cross_check_role": "independent-reviewer",
        "needs_ty": True,
        "blocked": True,
    },
    {
        "id": "gpt4all-deepseek-r1-qwen-7b",
        "kind": "gpt4all",
        "represents": "DeepSeek-R1-Distill-Qwen-7B Q4",
        "role": "reasoning-scientist",
        "methods": ("desk reasoning drafts; still graded",),
        "owns": ("M-038", "M-009"),
        "cross_check_role": "independent-reviewer",
        "needs_ty": True,
        "blocked": True,
    },
    {
        "id": "gpt4all-qwen25-coder-7b",
        "kind": "gpt4all",
        "represents": "Qwen2.5-Coder-7B Q4",
        "role": "implementation-scientist",
        "methods": ("stdlib code drafts; tests decide",),
        "owns": ("M-036", "M-023", "M-038"),
        "cross_check_role": "cluster-operator",
        "needs_ty": True,
        "blocked": True,
    },
    {
        "id": "gpt4all-mistral-7b",
        "kind": "gpt4all",
        "represents": "Mistral-7B Q4",
        "role": "literature-assistant",
        "methods": ("local literature drafts; citations still required",),
        "owns": ("M-037", "M-038"),
        "cross_check_role": "literature-researcher",
        "needs_ty": True,
        "blocked": True,
    },
    {
        "id": "gpt4all-hermes-13b",
        "kind": "gpt4all",
        "represents": "Hermes-13B Q4",
        "role": "heavy-local-scientist",
        "methods": ("unused while the blueprint marks 13B as too heavy",),
        "owns": ("M-038",),
        "cross_check_role": "independent-reviewer",
        "needs_ty": True,
        "blocked": True,
    },
    {
        "id": "gpt4all-f16-15gb",
        "kind": "gpt4all",
        "represents": "15 GB f16 model",
        "role": "unused-heavy-model",
        "methods": ("not a current scientist; blueprint says too heavy",),
        "owns": ("M-038",),
        "cross_check_role": "independent-reviewer",
        "needs_ty": True,
        "blocked": True,
    },
    {
        "id": "alpha-omega-2",
        "kind": "gpt4all",
        "represents": "Project Alpha and Omega 2 GPT4All desk",
        "role": "gpt4all-desk-operator",
        "methods": ("documented local desk only; no start/stop without Ty",),
        "owns": ("M-038", "M-028"),
        "cross_check_role": "cluster-operator",
        "needs_ty": True,
        "blocked": True,
    },
    {
        "id": "endpoints",
        "kind": "gpt4all",
        "represents": "tycluster/endpoints.py mock and openai_compatible",
        "role": "endpoint-adapter",
        "methods": ("localhost OpenAI-compatible path; remote refused",),
        "owns": ("M-001", "M-006", "M-038"),
        "cross_check_role": "cluster-operator",
        "needs_ty": False,
        "blocked": False,
    },
)

MOCK_HEADER = re.compile(r"^### (M-\d+)\s+(.*)$")
STATUS_LINE = re.compile(r"^- \*\*status:\*\*\s*(.+)$")
NEEDS_TY_LINE = re.compile(r"^- \*\*needs-Ty-approval:\*\*\s*(.+)$")


class ScientistLoopError(ValueError):
    """A scientist-loop step broke a standing rule."""


def extras() -> tuple[dict, ...]:
    return EXTRAS


def extra_by_id(extra_id: str) -> dict:
    for extra in EXTRAS:
        if extra["id"] == extra_id:
            return extra
    raise ScientistLoopError(f"unknown extra {extra_id!r}")


def extras_for_mock(mock_id: str) -> list[dict]:
    return [extra for extra in EXTRAS if mock_id in extra["owns"]]


# Used only when MOCKS.md is not beside an unpacked starter-kit.zip.
FALLBACK_MOCKS = (
    {"id": "M-001", "title": "Mock model endpoint",
     "status": "real", "needs_ty": "yes, before any new real model run on tysbox"},
    {"id": "M-002", "title": "CLI defaults to the mock endpoint",
     "status": "real", "needs_ty": "yes, to point the default at a model on tysbox"},
    {"id": "M-003", "title": "Default workers are mock workers",
     "status": "real", "needs_ty": "yes, before changing workers on tysbox"},
    {"id": "M-004", "title": "add-worker defaults to mock",
     "status": "real", "needs_ty": "yes for cloud workers; local add on tysbox also waits for Ty"},
    {"id": "M-009", "title": "Omega model judgement is mock or skipped",
     "status": "real", "needs_ty": "yes to run a real checker model on tysbox"},
    {"id": "M-007", "title": "Rule-based wish splitter stands in for a planner",
     "status": "real", "needs_ty": "no for local planner code"},
    {"id": "M-012", "title": "Science units are graded on the string MOCK OUTPUT",
     "status": "real", "needs_ty": "no"},
    {"id": "M-021", "title": "nvidia-smi VRAM path is untested as a real GPU read",
     "status": "real", "needs_ty": "yes to read the GPU on tysbox"},
    {"id": "M-014", "title": "Science re-check unit expects MOCK OUTPUT",
     "status": "real", "needs_ty": "no for desk re-check"},
    {"id": "M-024", "title": "Science SIM units do not run simulations",
     "status": "real", "needs_ty": "no for desk simulation"},
    {"id": "M-031", "title": "Risk screen is a keyword list",
     "status": "real", "needs_ty": "no for detection"},
    {"id": "M-037", "title": "Science literature, pattern, and hypothesis steps do not gather sources",
     "status": "real", "needs_ty": "no for desk literature"},
)


def find_mocks_path(path: Path | None = None) -> Path | None:
    if path is not None:
        candidate = Path(path)
        return candidate if candidate.is_file() else None
    for candidate in MOCKS_CANDIDATES:
        if candidate.is_file():
            return candidate
    return None


def parse_mocks(path: Path | None = None) -> list[dict]:
    """Read mock inventory entries from MOCKS.md."""
    found = find_mocks_path(path)
    if found is None:
        if path is not None:
            raise ScientistLoopError(f"MOCKS.md was not found at {path}")
        return [dict(entry) for entry in FALLBACK_MOCKS]
    text = found.read_text(encoding="utf-8")
    entries: list[dict] = []
    current: dict | None = None
    for raw in text.splitlines():
        header = MOCK_HEADER.match(raw)
        if header:
            if current is not None:
                entries.append(current)
            current = {
                "id": header.group(1),
                "title": header.group(2).strip(),
                "status": "",
                "needs_ty": "",
            }
            continue
        if current is None:
            continue
        status = STATUS_LINE.match(raw)
        if status:
            current["status"] = status.group(1).strip()
            continue
        needs = NEEDS_TY_LINE.match(raw)
        if needs:
            current["needs_ty"] = needs.group(1).strip()
    if current is not None:
        entries.append(current)
    return entries


def _status_kind(status: str) -> str:
    lowered = status.lower()
    if lowered.startswith("blocked"):
        return "blocked"
    if lowered.startswith("real"):
        return "real"
    if lowered.startswith("mock"):
        return "mock"
    if lowered.startswith("in progress"):
        return "in progress"
    return lowered.split("—", 1)[0].split("-", 1)[0].strip() or "unknown"


def mock_label(entry: dict) -> str:
    """Mocks stay mock and real in potential until cited tests pass."""
    kind = _status_kind(entry.get("status", ""))
    if kind == "mock":
        return "mock; real in potential"
    return kind


def is_software_pickable(entry: dict) -> bool:
    mock_id = entry["id"]
    if mock_id in KEEP_FALLBACK_IDS or mock_id in NEEDS_TY_OR_BLOCKED_IDS or mock_id in STAY_MOCK_IDS:
        return False
    if _status_kind(entry.get("status", "")) != "mock":
        return False
    needs = (entry.get("needs_ty") or "").lower()
    if needs.startswith("yes") and mock_id not in SOFTWARE_OK_DESPITE_TY_IDS:
        return False
    return True


def pick_next_mock(path: Path | None = None) -> dict | None:
    """Return the next software-only mock, or None if none remain."""
    for entry in parse_mocks(path):
        if is_software_pickable(entry):
            chosen = dict(entry)
            chosen["label"] = mock_label(entry)
            owners = extras_for_mock(entry["id"])
            chosen["roles"] = [extra["role"] for extra in owners]
            chosen["cross_check_roles"] = [extra["cross_check_role"] for extra in owners]
            return chosen
    return None


def role_for_mock(mock_id: str) -> str:
    owners = extras_for_mock(mock_id)
    if owners:
        return owners[0]["role"]
    return "cluster-operator"


def cross_check_role_for(role: str) -> str:
    for extra in EXTRAS:
        if extra["role"] == role:
            other = extra["cross_check_role"]
            if other == role:
                return "independent-reviewer"
            return other
    return "independent-reviewer"


def can_mark_mock_real(*, cited_tests_passed: bool, published_citation: str) -> bool:
    """A mock may be labelled real only after cited published-data tests pass."""
    return bool(cited_tests_passed) and bool(str(published_citation).strip())


def refuse_proven_claim(text: str) -> None:
    if re.search(r"(?i)\b(proven|proved)\b", text or ""):
        raise ScientistLoopError("science claims are never marked proven")


def advance_loop(state: dict | None = None, mocks_path: Path | None = None) -> dict:
    """Advance one software-only loop step. Does not edit MOCKS.md or open a PR."""
    from .resilience import check_resilience, drift_fix_note

    state = dict(state or {})
    step = state.get("step") or LOOP_STEPS[0]
    if step == "fix_resilience_drift":
        step = state.get("previous_step") or LOOP_STEPS[0]
    if step not in LOOP_STEPS:
        raise ScientistLoopError(f"unknown loop step {step!r}")
    refuse_proven_claim(state.get("claim", ""))

    report = check_resilience()
    if not report["ok"]:
        return {
            "step": "fix_resilience_drift",
            "done": False,
            "mock": state.get("mock"),
            "role": state.get("role"),
            "cross_check_role": state.get("cross_check_role"),
            "proven": False,
            "previous_step": step,
            "resilience": report,
            "fix": "small_pr",
            "note": drift_fix_note(),
        }

    if step == "pick_next_mock":
        chosen = pick_next_mock(mocks_path)
        if chosen is None:
            return {
                "step": "pick_next_mock",
                "done": True,
                "mock": None,
                "proven": False,
                "note": "no software-only mock is pickable",
            }
        role = role_for_mock(chosen["id"])
        return {
            "step": "research_established_science",
            "done": False,
            "mock": chosen,
            "role": role,
            "cross_check_role": cross_check_role_for(role),
            "label": chosen["label"],
            "proven": False,
        }

    mock = state.get("mock")
    if not mock:
        raise ScientistLoopError("loop state is missing the picked mock")
    role = state.get("role") or role_for_mock(mock["id"])
    checker = state.get("cross_check_role") or cross_check_role_for(role)
    if checker == role:
        raise ScientistLoopError("cross-check role must differ from the implementer role")

    nxt = LOOP_STEPS[LOOP_STEPS.index(step) + 1] if step != LOOP_STEPS[-1] else None
    result = {
        "step": nxt or "complete",
        "done": nxt is None,
        "mock": mock,
        "role": role,
        "cross_check_role": checker,
        "label": mock_label(mock) if isinstance(mock, dict) else "mock; real in potential",
        "proven": False,
        "previous_step": step,
    }
    if step == "test_against_published_reference_values":
        cited = bool(state.get("cited_tests_passed"))
        citation = str(state.get("published_citation") or "")
        result["may_label_real"] = can_mark_mock_real(
            cited_tests_passed=cited, published_citation=citation
        )
        if not result["may_label_real"]:
            result["label"] = "mock; real in potential"
    if step == "open_pr":
        result["label"] = (
            "real" if state.get("may_label_real") else "mock; real in potential"
        )
        result["note"] = "PR records tests; MOCKS.md stays mock until cited tests pass"
    return result


def registry_summary() -> dict:
    kinds = {"science-specialty": 0, "gpt4all": 0}
    for extra in EXTRAS:
        kinds[extra["kind"]] = kinds.get(extra["kind"], 0) + 1
    return {
        "extras": len(EXTRAS),
        "science_specialty": kinds["science-specialty"],
        "gpt4all": kinds["gpt4all"],
        "loop_steps": list(LOOP_STEPS),
        "proven": False,
        "roles_may_expand_later": True,
        "resilience_check_each_cycle": True,
        "blocker_directive": BLOCKER_DIRECTIVE,
        "wish_loop_directive": WISH_LOOP_DIRECTIVE,
        "catalog_wishes_directive": CATALOG_WISHES_DIRECTIVE,
    }
