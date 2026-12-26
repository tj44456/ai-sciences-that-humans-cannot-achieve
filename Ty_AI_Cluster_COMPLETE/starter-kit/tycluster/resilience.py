"""Resilience checks for continuity, file size, and secret or paid-service config.

The suite and the scientist loop both call ``check_resilience``. The file-size
cap is ``MAX_TRACKED_FILE_BYTES`` (5 MiB). A failing check is drift. The loop
asks for a small software-only PR that restores the recorded state. This module
does not edit files, open a PR, or touch Ty's PC.
"""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

KIT_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = KIT_DIR.parents[1]

# Modest cap for a slow, low-storage PC. Current zips are under 4 MiB.
MAX_TRACKED_FILE_BYTES = 5 * 1024 * 1024

STATE_CANDIDATES = (
    REPO_ROOT / "docs" / "CONTINUITY_STATE.json",
    KIT_DIR.parent / "docs" / "CONTINUITY_STATE.json",
)
MOCKS_CANDIDATES = (
    REPO_ROOT / "MOCKS.md",
    KIT_DIR.parent / "MOCKS.md",
    KIT_DIR / "MOCKS.md",
)

SKIP_DIR_NAMES = frozenset({".git", "__pycache__", ".venv", "venv"})
SKIP_SUFFIXES = frozenset({".pyc", ".pyo"})
BINARY_SUFFIXES = frozenset({
    ".zip", ".docx", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".pdf",
    ".pyc", ".pyo", ".so", ".dll", ".exe",
})
FORBIDDEN_SECRET_NAMES = frozenset({
    ".env",
    "credentials.json",
    "secrets.json",
    "secret.json",
    "id_rsa",
    "id_ed25519",
    "id_ecdsa",
})
FORBIDDEN_SECRET_SUFFIXES = frozenset({".pem", ".p12", ".pfx", ".key"})
PAID_CONFIG_NAMES = frozenset({
    "stripe.json",
    "billing.json",
    "paid_service.json",
    "openai_api_key.txt",
})

# Patterns are built from pieces so this module does not match itself.
_SECRET_PATTERNS = (
    re.compile("s" + r"k-[A-Za-z0-9]{20,}"),
    re.compile("AKI" + r"A[0-9A-Z]{16}"),
    re.compile("gh" + r"p_[A-Za-z0-9]{20,}"),
    re.compile("xo" + r"x[baprs]-[A-Za-z0-9-]{10,}"),
    re.compile("BEGIN " + r"(?:RSA |OPENSSH |EC )?PRIVATE KEY"),
)
_PAID_ASSIGNMENT = re.compile(
    r"(?i)\b("
    r"STRIPE_(?:SECRET|API)_KEY|"
    r"AWS_SECRET_ACCESS_KEY|"
    r"OPENAI_API_KEY|"
    r"PAID_SERVICE|"
    r"BILLING_ENABLED"
    r")\s*[:=]\s*['\"]?[^\s'\"]+"
)
_SHA_RE = re.compile(r"^[0-9a-f]{40}$")
_MERGE_PR_RE = re.compile(r"Merge pull request #(\d+)\b")


def _first_file(candidates: tuple[Path, ...]) -> Path | None:
    for path in candidates:
        if path.is_file():
            return path
    return None


def _git(repo: Path, *args: str) -> str | None:
    try:
        completed = subprocess.run(
            ["git", *args],
            cwd=str(repo),
            check=False,
            capture_output=True,
            text=True,
        )
    except OSError:
        return None
    if completed.returncode != 0:
        return None
    return completed.stdout.strip()


def _repo_root(explicit: Path | None = None) -> Path:
    if explicit is not None:
        return Path(explicit)
    if (REPO_ROOT / ".git").exists() or (REPO_ROOT / "MOCKS.md").is_file():
        return REPO_ROOT
    if (KIT_DIR.parent / "MOCKS.md").is_file() or (KIT_DIR.parent / "docs").is_dir():
        return KIT_DIR.parent
    return KIT_DIR


def _iter_files(root: Path) -> list[Path]:
    git_files = _git(root, "ls-files", "-z")
    paths: list[Path] = []
    if git_files is not None:
        for rel in git_files.split("\0"):
            if not rel:
                continue
            path = root / rel
            if path.is_file():
                paths.append(path)
        untracked = _git(root, "ls-files", "-z", "--others", "--exclude-standard")
        if untracked:
            for rel in untracked.split("\0"):
                if not rel:
                    continue
                path = root / rel
                if path.is_file():
                    paths.append(path)
        return paths
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if any(part in SKIP_DIR_NAMES for part in path.parts):
            continue
        if path.suffix in SKIP_SUFFIXES:
            continue
        paths.append(path)
    return paths


def _read_text(path: Path) -> str | None:
    if path.suffix.lower() in BINARY_SUFFIXES:
        return None
    try:
        data = path.read_bytes()
    except OSError:
        return None
    if b"\0" in data[:4096]:
        return None
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return None


def _real_mock_ids(mocks_path: Path) -> list[str]:
    from .clawstage_scientists import parse_mocks

    return [
        entry["id"]
        for entry in parse_mocks(mocks_path)
        if str(entry.get("status", "")).lower().startswith("real")
    ]


def _next_mock_id(mocks_path: Path) -> str | None:
    from .clawstage_scientists import pick_next_mock

    chosen = pick_next_mock(mocks_path)
    if chosen is None:
        return None
    return chosen["id"]


def _check_state_and_mocks(
    problems: list[str],
    *,
    repo: Path,
    state_path: Path | None,
    mocks_path: Path | None,
) -> dict | None:
    if state_path is None:
        state_path = _first_file(STATE_CANDIDATES)
    if mocks_path is None:
        mocks_path = _first_file(MOCKS_CANDIDATES)
    if state_path is None or not state_path.is_file():
        problems.append("docs/CONTINUITY_STATE.json is missing")
        return None
    if mocks_path is None or not mocks_path.is_file():
        problems.append("MOCKS.md is missing")
        return None
    try:
        state = json.loads(state_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        problems.append(f"CONTINUITY_STATE.json does not parse: {exc}")
        return None
    if not isinstance(state, dict):
        problems.append("CONTINUITY_STATE.json must be an object")
        return None

    real_ids = _real_mock_ids(mocks_path)
    if state.get("mocks_real") != real_ids:
        problems.append(
            "CONTINUITY_STATE.json mocks_real does not match MOCKS.md real statuses"
        )
    expected_next = _next_mock_id(mocks_path)
    if state.get("next_mock") != expected_next:
        problems.append(
            "CONTINUITY_STATE.json next_mock does not match the scientist picker and MOCKS.md"
        )

    copies = [
        path for path in (
            repo / "docs" / "CONTINUITY_STATE.json",
            repo / "Ty_AI_Cluster_COMPLETE" / "docs" / "CONTINUITY_STATE.json",
            KIT_DIR.parent / "docs" / "CONTINUITY_STATE.json",
        )
        if path.is_file()
    ]
    unique = []
    for path in copies:
        resolved = path.resolve()
        if resolved not in unique:
            unique.append(resolved)
    if len(unique) >= 2:
        texts = [path.read_text(encoding="utf-8") for path in unique]
        if len(set(texts)) != 1:
            problems.append("CONTINUITY_STATE.json copies do not match")

    last = state.get("last_merged_pr")
    if not isinstance(last, dict):
        problems.append("last_merged_pr must be an object")
        return state
    number = last.get("number")
    sha = str(last.get("merge_commit") or "")
    if not isinstance(number, int) or number <= 0:
        problems.append("last_merged_pr.number must be a positive integer")
    if not _SHA_RE.fullmatch(sha):
        problems.append("last_merged_pr.merge_commit must be a 40-character git SHA")
        return state

    head = _git(repo, "rev-parse", "HEAD")
    if not head:
        return state
    if _git(repo, "cat-file", "-e", sha + "^{commit}") is None:
        problems.append(f"last_merged_pr.merge_commit {sha} is not a commit in this repo")
        return state

    main_sha = _git(repo, "rev-parse", "--verify", "origin/main") or _git(
        repo, "rev-parse", "--verify", "main"
    )
    if main_sha and head != main_sha:
        if sha != main_sha:
            problems.append(
                "CONTINUITY_STATE.json last-merged PR does not match main "
                f"({sha} != {main_sha})"
            )
    elif main_sha and head == main_sha:
        if sha != main_sha and not _recorded_merge_matches_main_parent(
            repo, main_sha, sha, number
        ):
            problems.append(
                "CONTINUITY_STATE.json last-merged PR does not match main "
                f"({sha} != {main_sha}); on main the recorded commit must be "
                "main itself, or main's first parent when that parent is the "
                "merge of the recorded PR"
            )
    else:
        ancestor = subprocess.run(
            ["git", "merge-base", "--is-ancestor", sha, head],
            cwd=str(repo),
            check=False,
            capture_output=True,
            text=True,
        )
        if ancestor.returncode != 0:
            problems.append(
                f"last_merged_pr.merge_commit {sha} is not an ancestor of HEAD"
            )
    return state


def _merge_pr_number(repo: Path, sha: str) -> int | None:
    subject = _git(repo, "log", "-1", "--format=%s", sha)
    if not subject:
        return None
    match = _MERGE_PR_RE.search(subject)
    if not match:
        return None
    return int(match.group(1))


def _recorded_merge_matches_main_parent(
    repo: Path, main_sha: str, sha: str, number: object
) -> bool:
    """Accept the previous merge when main itself is a later merge commit.

    A pull request cannot contain the merge commit GitHub creates for that
    same pull request. On main, the recorded commit may therefore be main's
    first parent, but only when main is a merge commit and the recorded PR
    number matches the merge that produced that first parent. Older records
    are rejected.
    """
    if _git(repo, "rev-parse", "--verify", f"{main_sha}^2") is None:
        return False
    parent = _git(repo, "rev-parse", f"{main_sha}^1")
    if not parent or sha != parent:
        return False
    merged_number = _merge_pr_number(repo, parent)
    return isinstance(number, int) and merged_number == number


def _check_file_sizes(problems: list[str], repo: Path) -> None:
    for path in _iter_files(repo):
        try:
            size = path.stat().st_size
        except OSError:
            continue
        if size > MAX_TRACKED_FILE_BYTES:
            rel = path.relative_to(repo) if path.is_relative_to(repo) else path
            problems.append(
                f"oversized file {rel} is {size} bytes; cap is "
                f"{MAX_TRACKED_FILE_BYTES} bytes (5 MiB)"
            )


def _check_secrets_and_paid(problems: list[str], repo: Path) -> None:
    for path in _iter_files(repo):
        name = path.name
        suffix = path.suffix.lower()
        rel = str(path.relative_to(repo) if path.is_relative_to(repo) else path)
        if name in FORBIDDEN_SECRET_NAMES or suffix in FORBIDDEN_SECRET_SUFFIXES:
            problems.append(f"secret config file is present: {rel}")
            continue
        if name in PAID_CONFIG_NAMES:
            problems.append(f"paid-service config file is present: {rel}")
            continue
        text = _read_text(path)
        if text is None:
            continue
        for pattern in _SECRET_PATTERNS:
            if pattern.search(text):
                problems.append(f"secret-looking value found in {rel}")
                break
        if _PAID_ASSIGNMENT.search(text):
            problems.append(f"paid-service config assignment found in {rel}")


def check_resilience(
    *,
    repo_root: Path | None = None,
    state_path: Path | None = None,
    mocks_path: Path | None = None,
) -> dict:
    """Return whether continuity, size, and secret/paid-service checks pass."""
    repo = _repo_root(repo_root)
    problems: list[str] = []
    _check_state_and_mocks(
        problems, repo=repo, state_path=state_path, mocks_path=mocks_path
    )
    _check_file_sizes(problems, repo)
    _check_secrets_and_paid(problems, repo)
    return {
        "ok": not problems,
        "problems": problems,
        "max_tracked_file_bytes": MAX_TRACKED_FILE_BYTES,
        "fix": None if not problems else "small_pr",
    }


def drift_fix_note() -> str:
    return (
        "Resilience drift found. Open a small software-only PR that restores "
        "CONTINUITY_STATE.json to main and MOCKS.md, removes oversized files, "
        "and removes paid-service or secret config. Same auto-merge rules. "
        "Do not touch Ty's PC."
    )
