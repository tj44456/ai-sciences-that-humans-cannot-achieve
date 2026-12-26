"""Model endpoints ("model serving endpoints" in the NVIDIA NIM/Triton sense).

Two kinds are built in:
  mock             - no model at all; returns predictable text. Stays the test fallback.
  openai_compatible- any local server with the OpenAI chat API, e.g. LM Studio.
                     Tests may use a recorded localhost fixture when no model is present.
                     On tysbox, LM Studio was listening on 127.0.0.1:1235 and a
                     loaded llama-server on 127.0.0.1:1705 (1234 is LM Studio's
                     usual default). Only loopback (localhost) URLs are allowed
                     unless allow_remote=True is set on purpose.

No API keys are stored in code. If a local server needs a key, put it in an
environment variable and pass its NAME with --api-key-env.
"""
from __future__ import annotations

import json
import os
import urllib.request
from pathlib import Path
from urllib.parse import urlparse


class EndpointError(RuntimeError):
    pass


class MockEndpoint:
    """Deterministic stand-in for a model. Good enough to test the pipeline."""

    name = "mock"

    def __init__(self, fail_first: int = 0):
        self.fail_first = fail_first  # pretend to fail this many calls (for retry tests)
        self.calls = 0

    def chat(self, system: str, user: str) -> str:
        self.calls += 1
        if self.calls <= self.fail_first:
            raise EndpointError("mock failure (simulated)")
        if "ROLE: checker" in system:
            # Omega: accept if the output looks non-trivial.
            ok = "OUTPUT_EMPTY" not in user and len(user.strip()) > 40
            return json.dumps({"verdict": "verified" if ok else "needs_revision",
                               "notes": "mock check: output present" if ok else "mock check: output too short"})
        if "ROLE: assembler" in system:
            return "MOCK ASSEMBLED ANSWER\n" + user.strip()
        return ("MOCK OUTPUT for goal: " + _between(user, "GOAL:", "\n") +
                "\n- point one\n- point two\n- point three")


def _between(text: str, start: str, end: str) -> str:
    i = text.find(start)
    if i < 0:
        return ""
    j = text.find(end, i + len(start))
    return text[i + len(start): j if j >= 0 else None].strip()


class OpenAICompatibleEndpoint:
    """Calls POST {base_url}/chat/completions on a local OpenAI-compatible server."""

    def __init__(self, base_url: str, model: str, *, timeout: float = 300,
                 api_key_env: str | None = None, allow_remote: bool = False):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout
        self.api_key_env = api_key_env
        host = urlparse(self.base_url).hostname
        if not allow_remote and host not in ("127.0.0.1", "localhost", "::1"):
            raise EndpointError(f"refusing non-local endpoint {self.base_url!r}; "
                                "use a localhost URL or pass allow_remote on purpose")
        self.name = f"openai_compatible:{self.base_url}:{model}"

    def chat(self, system: str, user: str) -> str:
        body = json.dumps({
            "model": self.model,
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": user}],
            "temperature": 0.2,
            "stream": False,
        }).encode("utf-8")
        headers = {"Content-Type": "application/json"}
        if self.api_key_env:
            key = os.environ.get(self.api_key_env)
            if key:
                headers["Authorization"] = "Bearer " + key
        req = urllib.request.Request(self.base_url + "/chat/completions", data=body,
                                     headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            return data["choices"][0]["message"]["content"]
        except Exception as exc:  # network error, timeout, bad reply
            raise EndpointError(f"{type(exc).__name__}: {exc}") from exc


def make_endpoint(kind: str, base_url: str | None = None, model: str | None = None,
                  api_key_env: str | None = None):
    if kind == "mock":
        return MockEndpoint()
    if kind == "openai_compatible":
        if not base_url or not model:
            raise EndpointError("openai_compatible needs --base-url and --model")
        return OpenAICompatibleEndpoint(base_url, model, api_key_env=api_key_env)
    raise EndpointError(f"unknown endpoint kind: {kind}")


CONFIGURED_ENDPOINT_FILE = "local_endpoint.json"


def load_configured_endpoint(home):
    """Return the home-folder local endpoint, or None when none is configured.

    The file is optional. Mock stays the default when the file is absent.
    This reads only the given home folder. It does not change tysbox.
    """
    path = Path(home) / CONFIGURED_ENDPOINT_FILE
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise EndpointError(f"could not read {CONFIGURED_ENDPOINT_FILE}: {exc}") from exc
    if not isinstance(data, dict):
        raise EndpointError(f"{CONFIGURED_ENDPOINT_FILE} must be a JSON object")
    kind = str(data.get("kind") or data.get("endpoint") or "mock")
    if kind == "mock":
        return MockEndpoint()
    if kind == "openai_compatible":
        base_url = data.get("base_url")
        model = data.get("model")
        if not base_url or not model:
            raise EndpointError(
                f"{CONFIGURED_ENDPOINT_FILE} needs base_url and model for openai_compatible"
            )
        return OpenAICompatibleEndpoint(base_url, model, api_key_env=data.get("api_key_env"))
    raise EndpointError(f"unknown configured endpoint kind: {kind}")


def resolve_cli_run_endpoint(kind: str | None, base_url: str | None = None,
                             model: str | None = None, api_key_env: str | None = None,
                             home=None):
    """Pick the CLI run endpoint.

    `--endpoint mock` always selects mock. An omitted `--endpoint` uses a
    configured local endpoint when `local_endpoint.json` is present, otherwise
    mock. Pointing the tysbox default at a live model still waits for Ty.
    """
    if kind == "mock":
        return MockEndpoint()
    if kind == "openai_compatible":
        return make_endpoint(kind, base_url, model, api_key_env)
    if kind not in (None, ""):
        raise EndpointError(f"unknown endpoint kind: {kind}")
    if home is not None:
        configured = load_configured_endpoint(home)
        if configured is not None:
            return configured
    return MockEndpoint()


def _record_kind(record: dict | None) -> str:
    if not record:
        return "mock"
    endpoint = record.get("endpoint", "mock")
    if isinstance(endpoint, dict):
        return str(endpoint.get("kind") or endpoint.get("endpoint") or "mock")
    return str(endpoint or "mock")


def resolve_worker_endpoint(store, name: str, fallback, registry: dict | None = None):
    """Return the endpoint recorded for one worker.

    A test or caller may pass a registry of worker name -> endpoint object.
    A workers.json record of "mock" (the default) uses the fallback endpoint,
    so mock stays available and existing shared-endpoint tests keep working.
    A record of openai_compatible uses that worker's own localhost server.
    """
    if registry and name in registry:
        return registry[name]
    record = None
    for worker in store.workers():
        if worker.get("name") == name:
            record = worker
            break
    kind = _record_kind(record)
    if kind in ("", "mock"):
        return fallback
    if kind == "openai_compatible":
        spec = record.get("endpoint") if isinstance(record.get("endpoint"), dict) else record
        base_url = spec.get("base_url") or getattr(fallback, "base_url", None)
        model = spec.get("model") or getattr(fallback, "model", None)
        api_key_env = spec.get("api_key_env") or getattr(fallback, "api_key_env", None)
        if not base_url or not model:
            raise EndpointError(
                f"worker {name!r} is recorded as openai_compatible but has no base_url and model"
            )
        return OpenAICompatibleEndpoint(base_url, model, api_key_env=api_key_env)
    raise EndpointError(f"worker {name!r} has unknown endpoint kind: {kind}")
