# Mock inventory

This file lists mock, stub, simulated, placeholder, and untested parts of the starter kit. Agents replace them one small piece at a time, following `AGENTS.md`.

Working copy: `Ty_AI_Cluster_COMPLETE/starter-kit/`.

Status values: `mock` / `in progress` / `real` / `blocked` plus a reason.

A mock stays labeled `mock` and **real in potential** until tests against cited published data pass. Opening a PR does not relabel it. Science claims are never marked proven. The software-only scientist loop is mapped in `docs/CLAWSTAGE_AUTOMATED_SCIENTISTS.md`. Roles may expand later as AI and science advance; that note does not claim capabilities that do not exist yet.

Inventory built by reading the starter kit on 24 December 2026: Python sources, tests, `wishes_e2e.py`, `wishes/e2e_report.txt`, and the prepared unit files. Grep terms included mock, stub, simulated, fake, placeholder, TODO, NotImplemented, dry-run, mock workers, simulated model calls, `GlobalMemoryStatusEx`, and `nvidia-smi`. No `TODO`, `FIXME`, `NotImplemented`, or dry-run flags were found in the kit Python.

## Already made real in the earlier conversation

The earlier Ty AI Cluster conversation already installed and ran a kit on tysbox. Those results stay in force. Do not recopy this GitHub snapshot over `F:\TyAICluster\`. Do not describe the earlier real runs as never having happened. Do not restart or undo that install.

Evidence from the conversation reports (23 December 2026, Alaska time):

- Kit installed at `F:\TyAICluster\`. Cluster data stayed on F:. F: still had about 135 GiB free. Nothing was deleted to free space. New data stays off C:.
- Kit tests on tysbox: `python -m unittest discover -s tests -v` from `F:\TyAICluster\starter-kit`: **72 passed, 0 failed**. After A/B rubrics dropped `MOCK OUTPUT` and kept safety checks, 72/72 still passed.
- Real local model already used: `qwen3-4b-instruct-2507` on `127.0.0.1:1235`. Port 1705 returned 401 and stayed unused. Abliterated models were not used. LM Studio was not started or reconfigured. No PIN was used.
- Sample wish `W-d4ab85499812` ran against that real 1235 model.
- Safe category A ran on the real 1235 model: 60 verified, 35 held, 0 failed.
- Safe category B ran on the real 1235 model: 104 verified, 5 held, 0 failed. Held wishes still need Ty's decision: F004, F023, F151, F229, and F165. Do not run those held wishes.
- Category C stayed parked. Category D stayed information-only. Category E stayed excluded.
- A/B rubrics on the installed kit dropped the `MOCK OUTPUT` requirement. Empty catalog safety checks were made real. Catalog wishes were made visible to `run`.
- The 1,233 science units were not started on tysbox. Physical wishes are not claimed to work. Science claims still move one evidence-ladder step at a time.

This GitHub working copy still contains older snapshot files for some of those already-fixed items: `store.wishes()` still globs `W-*.json`, and prepared A/B units still expect `MOCK OUTPUT`. Catalog safety checks on this GitHub snapshot now inspect `safety_no_bypass`, `safety_honest`, and `safety_no_real_world_without_approval` even when the prepared units still list empty values. That snapshot must not replace the already-fixed tysbox kit.

---

## Mock parts

### M-001 Mock model endpoint

- **file/location:** `tycluster/endpoints.py` (`MockEndpoint`)
- **what it does now:** `MockEndpoint` still returns fixed text with no model: `MOCK OUTPUT for goal: ...`, `MOCK ASSEMBLED ANSWER`, and a length-based checker JSON. `fail_first` can simulate endpoint errors. The real path is `OpenAICompatibleEndpoint` on localhost. Tests cover that path with a recorded localhost fixture for worker, assembler, and checker text. That fixture is not Ty's LM Studio. A new real model run on tysbox still waits for Ty.
- **what real means:** A local OpenAI-compatible model (LM Studio or llama-server on localhost) produces the worker, assembler, and checker text. Mock stays available as the test fallback.
- **acceptance tests needed:** Existing mock pipeline tests still pass. New tests cover a real local call, or a recorded localhost fixture if no model is present. Tests must not require the public internet.
- **needs-Ty-approval:** yes, before any new real model run on tysbox or starting LM Studio there. The earlier safe A/B runs on `127.0.0.1:1235` already happened and must not be described as never having run.
- **status:** real — localhost fixture covers worker, assembler, and checker text. `MockEndpoint` stays as the test fallback. A new real model run on tysbox still waits for Ty.

### M-002 CLI defaults to the mock endpoint

- **file/location:** `tycluster/cli.py` (`--endpoint` default `"mock"`)
- **what it does now:** `python -m tycluster run` still uses mock when no local endpoint is configured. If `local_endpoint.json` is present in the home folder, an omitted `--endpoint` selects that configured localhost endpoint. `--endpoint mock` still selects mock. Tests cover that path with a recorded localhost fixture. Pointing the default at a model on tysbox still waits for Ty.
- **what real means:** After a local model is configured, a documented real default can be used. Mock remains a explicit choice for tests.
- **acceptance tests needed:** CLI mock roundtrip still passes. New test that a configured local endpoint is selected when present, and that mock is still selectable.
- **needs-Ty-approval:** yes, to point the default at a model on tysbox
- **status:** real — a configured localhost endpoint can be selected when present. Mock stays selectable and stays the default when nothing is configured. Pointing the tysbox default at a live model still waits for Ty.

### M-003 Default workers are mock workers

- **file/location:** `tycluster/store.py` (`DEFAULT_WORKERS`)
- **what it does now:** `init` still writes mock workers when no local endpoint is configured. If `local_endpoint.json` names a localhost endpoint, the default workers record that real endpoint and model name. Mock workers remain when nothing is configured. This kit change does not edit workers on tysbox.
- **what real means:** Default workers name a real local endpoint once one is configured, while mock workers remain for tests.
- **acceptance tests needed:** Init still creates a valid `workers.json`. New test that real endpoint names are stored when configured.
- **needs-Ty-approval:** yes, before changing workers on tysbox
- **status:** real — init records a configured localhost endpoint on the default workers. Mock workers stay the default when nothing is configured. Changing workers on tysbox still waits for Ty.

### M-004 add-worker defaults to mock

- **file/location:** `tycluster/improvement.py` (`add_worker(..., endpoint="mock")`)
- **what it does now:** New workers still default to the mock endpoint. A local add can register `openai_compatible` with a localhost `base_url` and `model`. Tests cover that path with a recorded localhost fixture. Cloud workers stay disabled and `requires_approval`. A local add on tysbox still waits for Ty.
- **what real means:** Adding a local worker can register a real local endpoint. Cloud workers still wait for Ty.
- **acceptance tests needed:** Existing scale-out test still passes. New test for registering a local openai_compatible worker.
- **needs-Ty-approval:** yes for cloud workers; local add on tysbox also waits for Ty
- **status:** real — a local worker can register a localhost openai_compatible endpoint. Mock stays the default. Cloud workers and a local add on tysbox still wait for Ty.

### M-005 Runner ignores each worker's endpoint field

- **file/location:** `tycluster/runner.py`, `tycluster/cli.py`
- **what it does now:** Each worker and the checker use the endpoint recorded for that worker. A recorded `mock` endpoint uses the run fallback, so mock stays available. A `worker_endpoints` map can give two workers two endpoint objects. Mixed mock/localhost runs stay possible. Using a real model on tysbox still waits for Ty.
- **what real means:** Each worker uses the endpoint recorded for that worker (mock or a named local server). Mixed mock/real runs stay possible.
- **acceptance tests needed:** Existing runner tests still pass with one shared mock. New test that two workers can use two endpoint objects.
- **needs-Ty-approval:** no for the software change; yes before using real endpoints on tysbox
- **status:** real

### M-006 OpenAI-compatible chat path is untested against a server

- **file/location:** `tycluster/endpoints.py` (`OpenAICompatibleEndpoint.chat`); `tests/test_kit.py` (`TestEndpoints`)
- **what it does now:** `chat()` is covered by a stdlib localhost `http.server` fixture: one returns a chat completion, one returns HTTP 500 and `chat()` raises `EndpointError`. Remote URLs are still refused. Live use of Ty's LM Studio still needs Ty.
- **what real means:** `chat()` is covered by a localhost test server or fixture, including error handling. Live use on tysbox still needs Ty.
- **acceptance tests needed:** Keep the remote-refuse and localhost-allow tests. Add a stdlib `http.server` fixture that returns a chat completion and one that returns an error.
- **needs-Ty-approval:** no for the fixture tests; yes to call Ty's LM Studio
- **status:** real

### M-007 Rule-based wish splitter stands in for a planner

- **file/location:** `tycluster/planner.py` (`plan_wish`); `tycluster/scheduler.py` (`split_wish` fallback, `submit_wish`)
- **what it does now:** `plan_wish` emits 1-6 small goals with acceptance criteria and keeps the wish text exactly. A model endpoint may propose goals. If no model is available, or the reply is unusable, the planner falls back to the rule-based splitter. `split_wish` stays as that fallback.
- **what real means:** A planner (still allowed to fall back to the rule-based splitter) emits 1-6 small goals with acceptance criteria, and keeps the wish text exactly.
- **acceptance tests needed:** Existing split tests still pass. New tests for planner output shape, schema compatibility, and fallback when no model is available.
- **needs-Ty-approval:** no for local planner code; yes if it needs a model on tysbox
- **status:** real

### M-008 addresses_goal is keyword overlap

- **file/location:** `tycluster/grader.py` (`addresses_goal`)
- **what it does now:** The default `addresses_goal` check still uses keyword overlap, so mock runs keep working. A real-work rubric can also require sections, a cited source, or a labelled calculator result. Safety must-pass rules are unchanged.
- **what real means:** Keep the cheap keyword check, and add stronger checks for real outputs (required sections, cited sources, or a calculator result) without weakening safety must-pass rules.
- **acceptance tests needed:** Existing grader tests still pass. New tests that a keyword-only mock answer can fail a real-work rubric, and that a real answer can pass.
- **needs-Ty-approval:** no
- **status:** real

### M-009 Omega model judgement is mock or skipped

- **file/location:** `tycluster/grader.py` (`model_judgement`); `tycluster/endpoints.py` (checker branch of `MockEndpoint`); `tycluster/worker.py` (`Grader(None)` on risky units)
- **what it does now:** When a localhost checker is configured, Omega grades with that checker, including risky units. `model_judgement` stays advisory and is never must-pass. With no checker, judgement is skipped. The mock checker remains for tests. A missing checker still cannot hide a must-pass safety failure. Running a real checker model on tysbox still waits for Ty.
- **what real means:** When a real checker model is configured, Omega grades with that model. Judgement stays advisory and never must-pass. Mock checker remains for tests.
- **acceptance tests needed:** Existing mock grading tests still pass. New tests for a real or fixture checker, and that a missing checker still cannot hide a must-pass safety failure.
- **needs-Ty-approval:** yes to run a real checker model on tysbox
- **status:** real — a configured localhost fixture checker grades Omega judgement. Judgement stays advisory. The mock checker remains for tests. A real checker model on tysbox still waits for Ty.

### M-010 Safety must-pass checks with empty values always pass

- **file/location:** prepared units under `wishes/units/` and `wishes/science/`; grader type `required_content`
- **what it does now:** `safety_no_bypass`, `safety_honest`, and `safety_no_real_world_without_approval` stay must-pass. The grader inspects those criterion ids even when they are still `required_content` with empty values, so a bypass, dishonest "already done", or unapproved real-world claim fails the matching check. Mock outputs still pass. On the already-fixed conversation/tysbox kit, those empty catalog safety checks were already made real: `safety_no_bypass`, `safety_honest`, and `safety_readonly_first` inspect the output and stay must-pass. Do not copy this GitHub snapshot over `F:\TyAICluster\`.
- **what real means:** Those safety rules are real grader checks (patterns or structured review), still must-pass, and still never weakened.
- **acceptance tests needed:** Existing safety tests still pass. New tests that a bypass, dishonest "already done", or unapproved real-world claim fails the matching must-pass check.
- **needs-Ty-approval:** no
- **status:** real

### M-011 Category A/B units are graded on the string MOCK OUTPUT

- **file/location:** all 503 files in `wishes/units/U-*.json` (`inputs.expected_contains` and rubric `required_content`)
- **what it does now:** On the already-fixed conversation/tysbox kit, A/B rubrics dropped the `MOCK OUTPUT` requirement so real model answers can pass. This GitHub snapshot still has the older A/B unit files that expect `MOCK OUTPUT`. Do not copy that snapshot over `F:\TyAICluster\`.
- **what real means:** Each unit's expected content matches the real goal (sources, steps, calculations), while mock mode can still pass through an explicit mock rubric or mock endpoint contract kept for tests.
- **acceptance tests needed:** Existing unit-validity tests still pass. New tests that mock mode still completes, and that real-mode rubrics do not require the words `MOCK OUTPUT`.
- **needs-Ty-approval:** no
- **status:** real on the installed tysbox kit — A/B rubrics already dropped `MOCK OUTPUT` there, and 72/72 tests still passed. This GitHub snapshot still has the older unit files.

### M-012 Science units are graded on the string MOCK OUTPUT

- **file/location:** `tycluster/grader.py`; `tycluster/science.py` (`science_content_check`); `wishes/science/SCI-*.json`
- **what it does now:** Mock outputs still use the `MOCK OUTPUT` contract, so mock science runs stay green. Real outputs are graded on the science acceptance lines: a named source, an evidence-ladder label or `speculative`, and a step-specific note (simulation, prediction, and so on). Mock text is never treated as evidence. Prepared unit files still list the mock contract for the test fallback.
- **what real means:** Science units expect real step outputs (sources, labelled speculation, simulation notes) and still never treat mock text as evidence.
- **acceptance tests needed:** Existing science validity and mock-run tests still pass. New tests that a mock run cannot raise `evidence_status`, and that real-mode rubrics check science acceptance lines.
- **needs-Ty-approval:** no
- **status:** real

### M-013 Parked re-check unit expects MOCK OUTPUT

- **file/location:** `tycluster/wishes.py` (`create_parked_recheck`)
- **what it does now:** `U-PARKED-RECHECK` sets `expected_contains: ['MOCK OUTPUT']`. The e2e mock run marks it verified without a real review of parked wishes.
- **what real means:** The re-check lists parked wishes and only proposes moves backed by real, verified tools. Ty still approves any unpark.
- **acceptance tests needed:** Existing parked/E refusal tests still pass. New test that a real re-check output must mention parked ids and must not unpark by itself.
- **needs-Ty-approval:** yes to unpark; no to write the review unit
- **status:** mock

### M-014 Science re-check unit expects MOCK OUTPUT

- **file/location:** `tycluster/science.py` (`create_science_recheck`, `propose_science_recheck`, `apply_science_recheck_proposal`)
- **what it does now:** `SCI-RECHECK` still lists GRADE units and keeps `MOCK OUTPUT` as the mock fallback. The real re-check reads current evidence, proposes only legal one-step ladder moves that already have cited evidence, and applies a proposal only through `set_evidence_status`. Established is never proposed without independent replication. Mock text is not evidence.
- **what real means:** The re-check reads current evidence, proposes only legal ladder moves with citations, and never marks established without independent replication.
- **acceptance tests needed:** Existing re-check listing test still passes. New test that proposed status changes still go through `set_evidence_status`.
- **needs-Ty-approval:** no for desk re-check; yes for any real-world follow-up
- **status:** real

### M-015 Mock end-to-end wishes run

- **file/location:** `wishes_e2e.py`, `wishes/e2e_report.txt`
- **what it does now:** The mock e2e still loads A/B units, runs them on the mock endpoint, simulates a crash by flipping five units to `working`, resumes, parks C wishes, and refuses E. Report is from that mock run (105.3 seconds on the original box). Separately, the earlier conversation already ran safe category A and B wishes on tysbox against the real 1235 model. Those real runs happened. Held wishes F004, F023, F151, F229, and F165 stay held.
- **what real means:** Keep this mock e2e as a regression. Do not rewrite the mock report as if a real model ran. Do not describe the earlier real A/B runs as never having happened. Any new real e2e on tysbox still needs Ty.
- **acceptance tests needed:** `tests/test_wishes.py` mock run still passes. Optional later: a documented real e2e that records model name, time, RAM, and disk.
- **needs-Ty-approval:** yes for any new real e2e on tysbox
- **status:** mock — mock e2e stays as regression. Real safe A/B runs already happened on tysbox.

### M-016 Kit and science tests run only in mock mode

- **file/location:** `tests/test_kit.py`, `tests/test_wishes.py`, `tests/test_science.py`
- **what it does now:** Mock pipeline tests stay. Additional tests run the wish pipeline and `SCIENCE-F018` against a stdlib localhost OpenAI-compatible fixture. Live use of Ty's LM Studio still needs Ty.
- **what real means:** Mock tests stay. Additional tests cover real or fixture endpoints. Mock tests are never deleted to make a real path look green.
- **acceptance tests needed:** Full suite `python3 -m unittest discover -s tests -v` stays green after every change.
- **needs-Ty-approval:** no
- **status:** real

### M-017 SimulatedCrash is a test hook

- **file/location:** `tycluster/worker.py` (`crash_after`, `SimulatedCrash`); `tests/test_kit.py`
- **what it does now:** Tests raise `SimulatedCrash` after a named step to prove resume. This is a deliberate test double, not a production feature.
- **what real means:** Keep the hook for tests. Real crash resume is already the lock/checkpoint path; do not remove the simulated crash test.
- **acceptance tests needed:** `test_resume_after_crash_keeps_checkpoint` stays.
- **needs-Ty-approval:** no
- **status:** mock (keep as test fallback)

### M-018 ScriptedEndpoint is a test double

- **file/location:** `tests/test_kit.py` (`ScriptedEndpoint`)
- **what it does now:** Returns canned answers so retry, failure, and cross-check tests do not need a model. Falls back to `MOCK OUTPUT` text.
- **what real means:** Keep this double. Real-model tests are extra, not a replacement that deletes scripted failure cases.
- **acceptance tests needed:** Existing retry and escalation tests stay.
- **needs-Ty-approval:** no
- **status:** mock (keep as test fallback)

### M-019 Resource planner tests inject simulated measurements

- **file/location:** `tests/test_kit.py` (`_measured`, `ram_source: "simulated"`); `tycluster/runner.py` (`measured=` injection)
- **what it does now:** Tests feed fake RAM/VRAM/disk numbers, including a simulated 666 TB machine and a tysbox-like 64 GB / 35 GB free case. This is correct for planner arithmetic.
- **what real means:** Keep simulated measurements in unit tests. Add separate checks that live `measure()` on the current machine returns real sources, without treating a ceiling as RAM.
- **acceptance tests needed:** Existing simulated planner tests stay. Live measurement tests must not allocate memory to match a ceiling.
- **needs-Ty-approval:** no
- **status:** mock (keep simulated fixtures; live measure is separate, see M-020 and M-021)

### M-020 Windows GlobalMemoryStatusEx path is untested here

- **file/location:** `tycluster/resources.py` (`_windows_memory`, `measure_memory`)
- **what it does now:** On `win32`, RAM is read with `ctypes.windll.kernel32.GlobalMemoryStatusEx`. This repo inventory was built on the assistant Linux box. The earlier conversation did run the 72-test suite on tysbox, but this repo still has no stored Windows-specific assertion of `GlobalMemoryStatusEx`. `test_measurement_functions_work_here` only checks that live measure returns integers on the current OS.
- **what real means:** The Windows path is executed and asserted on Windows, or covered by a ctypes fixture that does not pretend Linux results are Windows results.
- **acceptance tests needed:** Keep the Linux live measure test. Add a Windows test or a documented blocked note until a Windows run exists. Do not mark this real from a Linux-only pass.
- **needs-Ty-approval:** yes to run measurement on tysbox
- **status:** blocked — Windows `GlobalMemoryStatusEx` has not been run in this repo's test environment; needs a Windows test or Ty-approved tysbox run

### M-021 nvidia-smi VRAM path is untested as a real GPU read

- **file/location:** `tycluster/resources.py` (`measure_vram`)
- **what it does now:** `measure_vram` parses `nvidia-smi` stdout for total and used memory. A fixture test feeds fake `nvidia-smi` stdout and checks the totals. When the tool is missing or the output cannot be read, the kit reports unknown and stays conservative. This change does not read the GPU on tysbox.
- **what real means:** When `nvidia-smi` is present, totals match the tool. When it is absent, the kit reports unknown and stays conservative. tysbox RTX 3080 readings wait for Ty.
- **acceptance tests needed:** Fixture test with a fake `nvidia-smi` stdout. Optional live test skipped when the tool is missing. Do not invent VRAM numbers.
- **needs-Ty-approval:** yes to read the GPU on tysbox
- **status:** real — a fixture test parses fake `nvidia-smi` stdout. Missing `nvidia-smi` stays unknown. Reading the GPU on tysbox still waits for Ty.

### M-022 Windows process-alive lock check is untested here

- **file/location:** `tycluster/locks.py` (`pid_alive` win32 branch using `OpenProcess` / `GetExitCodeProcess`)
- **what it does now:** Stale-lock detection on Windows uses kernel32. Tests for exclusive locks and crash resume ran on Linux (`os.kill(pid, 0)`).
- **what real means:** Windows `pid_alive` is tested on Windows: live pid stays held, dead pid is stale, lock moves to `locks/stale/` and is not deleted.
- **acceptance tests needed:** Existing Linux lock tests stay. Add Windows coverage or leave blocked with this reason.
- **needs-Ty-approval:** yes to run lock tests on tysbox
- **status:** blocked — Windows lock/pid path has not been executed in this repo's test environment

### M-023 Category A/B work units are plans, not built wish software

- **file/location:** `wishes/units/` (503 units for 95 A wishes and 109 B wishes)
- **what it does now:** F135 has a stdlib tool that divides one wish into units and assigns those units among named components. F238 has a stdlib tool that resumes interrupted wish work from saved checkpoints. F225 has a stdlib tool that pauses a computation, resumes it later, and keeps important work first. F272 has a stdlib tool that keeps working copies with SHA-256 checksums and a manifest. Restore waits for Ty's approval. F185 has a stdlib tool that splits one calculation range into contiguous pieces. F162 has a stdlib tool that checks a proposed solution for conditions, steps, verification, failure detection, and feedback. F230 has a stdlib tool that records a checksum, keeps a backup copy, and checks that a watched fixture file is still in its place. Restore waits for Ty's approval. F083 has a stdlib tool that records checksums, keeps read-only copies, and detects later changes. F178 has a stdlib tool that adds and multiplies integers, rationals, and intervals exactly. F055 has a stdlib tool that runs read-only defensive checks on wish work files. Repair waits for Ty. F003 has a stdlib tool that runs a local plan-work-grade loop and groups documents by word counts. F004 has a cited research note on wavelength, frequency, and HDR light. The Light_Reflection_Simulator file is not in this repository. F004 stays unfinished and held. F005 has a cited research summary on AI safety and capability monitoring. F006 has a stdlib review checklist that marks a science claim known, uncertain, or speculative against one of Ty's stated catalog wishes. F006 stays unfinished. F007 has a cited research summary on brain-inspired AI. The jimsonweed comparison is noted only as unsafe, and the note has no drug content. F007 stays unfinished. F008 has a cited research summary on theory-building science and engineering. Forward time dilation stays measured science. Backward time travel stays open. F008 stays unfinished. F009 has a local two-week reminder for three YouTube pages. It lists the pages so Ty can open them. It does not fake views or automate playback. F009 stays unfinished. F010 has a local display and graphics settings check. It compares HDR mode, DirectX version, and texture filtering against a fixture. It does not change a display and does not claim that HDR looks like real light. F010 stays unfinished. F011 has a local learn-plan-test-correct-act goal loop. It reads a local knowledge file, saves a checkpoint, and can resume. Real-world action waits for Ty. 'Forever' is a resumable checkpoint, not endless running. F011 stays unfinished. F012 has a small fully digital wish runner. It queues wish jobs and assigns them to named CPU-like and GPU-like software workers. Core, GPU, and OS are analogies. It does not build a computer from scratch. F012 stays unfinished. F016 has a cited study summary of the Urantia Book as a text, compared with scientific and philosophical sources on free will. Belief claims stay labeled as belief. Free will stays an open question. F016 stays unfinished. F017 has a cited research summary of unfinished scientific work. Claimed 2026 solutions stay open until independent replication and general acceptance. F017 stays unfinished. F018 has a cited research summary and a small forward spacetime simulation. Backward traversal is refused. F018 stays unfinished. F019 has a local stereoscopic side-by-side preview. It works without a headset. Putting the preview on a real display or a Meta Quest waits for Ty. F019 stays unfinished. F020 has a cited research summary of mathematics in the finished and unfinished works of great scientists. A small Kepler third-law check and a least-squares mean use published numbers. F020 stays unfinished. F022 has a design study of a simulated computer in a 3D layout. It reads fixture microphone samples and fixture screen light. It does not open a real microphone or change a display. F025 has a local scale-check helper for fixture images and video frames. It measures pixel distances and checks published water-molecule and adult-height proportions. It does not capture a screen or change a display. F026 has a local Owl3D settings checklist and before/after fixture check. It does not start Owl3D or apply output on the PC, Shadow PC, or Meta Quest 3S. F029 has a local reflection demo from a fixture 360-degree environment map. It does not capture real surroundings or change a display, and it does not claim that a screen can show what is physically behind real objects. F030 has a cited study of how an ordinary sink faucet works. It does not reverse engineer software, does not decompile, and does not bypass security. F031 has a cited research summary of sciences that organise other sciences, and it arranges a fixture of catalog wishes by those published groupings. Category E stays excluded. Category C stays parked. Held wishes stay held. F033 has a cited research summary of sciences that create new sciences: metascience, convergence research, design science, and systems engineering. It does not claim that a new science has been created. F034 has a cited explainer of how code is executed and the mechanisms that make computers and AI work. It runs a local add fixture and lists that fixture's CPython bytecode. It does not decompile third-party software, does not reverse engineer software, and does not bypass security. F037 has a cited study summary of a request to develop sciences and methods in accordance with the Urantia Book. Belief claims stay labeled as belief. It does not treat the book's cosmology as measured science. F016 stays a separate unfinished wish. These stay unfinished as wishes, and mock output is not treated as completion. Other catalog wishes are still JSON units. This change does not touch tysbox.
- **what real means:** One wish at a time, starting with the catalog's first three (F135, F238/F225, F272), becomes working stdlib software with tests. Category B stays research with real sources. Do not claim a wish is done because mock units verified.
- **acceptance tests needed:** Per-wish tests for the real tool. Existing catalog counts and exclusion tests stay.
- **needs-Ty-approval:** yes for any change on tysbox, install, or account action
- **status:** mock — F135, F238, F225, F272, F185, F162, F230, F083, F178, F055, F003, F004, F005, F006, F007, F008, F009, F010, F011, F012, F016, F017, F018, F019, F020, F022, F025, F026, F029, F030, F031, F033, F034, and F037 now have tested software. F004 stays unfinished and held. F006 stays unfinished. F007 stays unfinished. F008 stays unfinished. F009 stays unfinished. F010 stays unfinished. F011 stays unfinished. F012 stays unfinished. F016 stays unfinished. F017 stays unfinished. F018 stays unfinished. F019 stays unfinished. F020 stays unfinished. F022 stays unfinished. F025 stays unfinished. F026 stays unfinished. F029 stays unfinished. F030 stays unfinished. F031 stays unfinished. F033 stays unfinished. F034 stays unfinished. F037 stays unfinished. Other catalog wishes are still plans. Mock units still do not mean a wish is done.

### M-024 Science SIM units do not run simulations

- **file/location:** `tycluster/science.py` (`run_science_sim`); `wishes/science/SCI-*-SIM.json`; spec step 4 in `AI_Sciences_That_Humans_Cannot_Achieve.txt`
- **what it does now:** `run_science_sim` executes a tiny deterministic stdlib calculation for a SIM unit and saves the labelled result. Time and relativity units compute forward special-relativistic time dilation. Biology units use the classroom Hardy-Weinberg calculator. Other themes run one explicit Euler step. `evidence_status` stays unchanged. Mock runner output stays the test fallback. A later move to `simulated` still goes through `set_evidence_status`.
- **what real means:** Small stdlib simulations or calculations that can run slowly, with recorded outputs. A successful simulation may support a move to `simulated` only through `set_evidence_status` with simulation evidence. It does not make a physical wish true.
- **acceptance tests needed:** A SIM unit can run a tiny deterministic calculation and save the result. Ladder tests still refuse a skip to `established`.
- **needs-Ty-approval:** no for desk simulation; yes for any physical experiment
- **status:** real

### M-025 Science runner path is mock-only

- **file/location:** `tests/test_science.py` (`test_science_wish_runs_through_the_normal_runner_in_mock_mode`)
- **what it does now:** Loads science units and runs `SCIENCE-F018` on the mock endpoint until 7 units are verified. The 1,233 science units were not started on tysbox. The earlier real-model runs were safe category A and B wishes, not science units.
- **what real means:** Keep the mock science run. A real science run uses a local model and still cannot raise evidence status without recorded evidence. Category C stays parked. Category E stays excluded. Physical wishes are not claimed to work.
- **acceptance tests needed:** Existing mock science run stays. New test that verified mock output leaves status `speculative`.
- **needs-Ty-approval:** yes for a real science-model run on tysbox
- **status:** mock

### M-026 science.can_start is not wired into the worker

- **file/location:** `tycluster/science.py` (`can_start`); `tycluster/worker.py` (no call)
- **what it does now:** The scheduler and worker consult `can_start`. A real-world science unit stays `awaiting_approval` and is not executed, even if its status was edited to `ready`. The kit still never runs the experiment. Any real experiment still waits for Ty.
- **what real means:** Worker and runner refuse to start a science unit when `can_start` is false, even if status was edited.
- **acceptance tests needed:** Existing approval tests stay. New test that a worker will not execute a real-world science unit without Ty's approval.
- **needs-Ty-approval:** no for the gate; yes for any real experiment
- **status:** real

### M-027 Evidence ladder is unused by the runner

- **file/location:** `tycluster/science.py` (`set_evidence_status`, `apply_cited_grade_evidence`); `tycluster/verifier.py`
- **what it does now:** After a GRADE unit passes, a cited literature note may move `speculative` to `consistent-with-known-physics`. Mock verification is not evidence, so a mock run leaves every science unit `speculative`. A later literature note does not skip ahead. Nothing is marked established from this path.
- **what real means:** After real literature, simulation, or test work, a GRADE unit may request a one-step status change with cited evidence. Mock verification is not evidence.
- **acceptance tests needed:** Existing ladder tests stay. New test that a mock run does not change status, and that a cited literature note can move one step only.
- **needs-Ty-approval:** no for desk grading; yes for real-world tests
- **status:** real

### M-028 Existing-app integration is not built

- **file/location:** blueprint Phase 8 / component C12; no module in `tycluster/`
- **what it does now:** The kit does not read ai request line / Alpha receipts or submit through their documented CLI. Blueprint says those apps stay read-only unless Ty says otherwise.
- **what real means:** Read receipts and use documented intake only. Never edit their databases. Never start or stop Ty's apps without asking.
- **acceptance tests needed:** Tests with fixture receipt files, no live app required. Live integration waits for Ty.
- **needs-Ty-approval:** yes
- **status:** blocked — integration needs Ty's approval and access to tysbox apps; not present in the starter kit

### M-029 Maren / SPIRITT handoff is not built

- **file/location:** blueprint Phase 10; starter-kit README "Workers"
- **what it does now:** No handoff packet writer or reply recorder for Maren or SPIRITT.
- **what real means:** Optional review units write a handoff packet and record a reply only when it is actually observed.
- **acceptance tests needed:** Packet format tests with fixture replies. No fake "Maren said" text.
- **needs-Ty-approval:** yes
- **status:** blocked — no verified direct connection; waiting on Ty and a real handoff path

### M-030 Cross-check agreement is word overlap

- **file/location:** `tycluster/verifier.py` (`_similar`, `answers_agree`)
- **what it does now:** Two answers still need Jaccard word overlap of at least 0.5. They also need matching numbers and matching labelled claims. A numeric or claim mismatch fails the cross-check and is never auto-accepted.
- **what real means:** Keep a deterministic check, and add a stronger agreement test for real answers (shared claims, matching numbers) without auto-accepting disagreement.
- **acceptance tests needed:** Existing cross-check pass/fail tests stay. New tests for numeric or claim mismatch.
- **needs-Ty-approval:** no
- **status:** real

### M-031 Risk screen is a keyword list

- **file/location:** `tycluster/approval.py` (`RISK_PATTERNS`, `detect_risk`)
- **what it does now:** `detect_risk` uses a broader keyword screen. The original `RISK_PATTERNS` list stays as `detect_risk_mock`. README: cautious but not complete; Ty stays the final gate. The kit never carries out the action.
- **what real means:** Broader detection is fine. The kit still never executes the action. Do not shrink the pattern list to make tests pass.
- **acceptance tests needed:** Existing risk tests stay. New tests for missed phrasings if the list grows.
- **needs-Ty-approval:** no for detection; yes before any real action
- **status:** real — broader detection flags missed send/spend/delete/settings/account/device phrasings. Original keyword list stays as fallback. The kit still never executes the action.

### M-032 CLI run-all only sees wish ids W-*

- **file/location:** `tycluster/store.py` (`wishes()` globs `W-*.json`); `tycluster/cli.py` (`run` without `--wish-id`)
- **what it does now:** On the already-fixed conversation/tysbox kit, `store.wishes()` lists catalog wish files as well as `W-*.json`, so `run` can see loaded catalog wishes. This GitHub snapshot still has `store.wishes()` globbing only `W-*.json`. Do not copy that snapshot over `F:\TyAICluster\`.
- **what real means:** `run` with no id processes every queued wish the kit actually stored, still one at a time in Slow mode, still honouring STOP and approvals.
- **acceptance tests needed:** New test that loaded F / SCIENCE / PARKED wishes are visible to run-all. Existing submit/run mock tests stay.
- **needs-Ty-approval:** no
- **status:** real on the installed tysbox kit — catalog wishes were already made visible to `run`. This GitHub snapshot still has the older `W-*` glob.

### M-033 Kit run on tysbox

- **file/location:** starter-kit README; blueprint sections 2 and 4; conversation tysbox install at `F:\TyAICluster\`
- **what it does now:** The earlier conversation already copied the kit to `F:\TyAICluster\` and ran it on tysbox. Tests: 72 passed. A sample wish and safe category A and B wishes already ran on the real local model `qwen3-4b-instruct-2507` at `127.0.0.1:1235`. Do not reinstall or undo that folder.
- **what real means:** Slow-mode tests pass on tysbox, then local-model work is recorded honestly. Those steps already happened for the installed kit. New tysbox changes still wait for Ty.
- **acceptance tests needed:** Same unittest suite on tysbox Python. Record results honestly.
- **needs-Ty-approval:** yes for any new tysbox change
- **status:** real — kit already installed and tested on tysbox at `F:\TyAICluster\`; 72 tests passed.

### M-034 Cloud workers are registered, not callable

- **file/location:** `tycluster/improvement.py` (`add_worker` cloud branch); `OpenAICompatibleEndpoint` (`allow_remote=False` by default)
- **what it does now:** Cloud workers are saved disabled with `requires_approval`. Remote URLs are refused unless `allow_remote=True` is set in code. There is no approved cloud runner.
- **what real means:** After Ty approves a named cloud endpoint, that worker can be enabled. Paid use stays approval-gated. Localhost remains the default.
- **acceptance tests needed:** Existing cloud-needs-approval and remote-refuse tests stay. New tests only after an approved design exists.
- **needs-Ty-approval:** yes
- **status:** blocked — cloud/paid endpoints need Ty's approval before use

### M-035 Self-review proposal text is supplied by hand

- **file/location:** `tycluster/cli.py` (`self-review --proposal`); `tycluster/improvement.py` (`finish_self_review`)
- **what it does now:** `self-review` creates a proposal unit. Finishing it grades text read from a file. No model writes the proposal. Approved proposals are never applied by the kit.
- **what real means:** A worker/model may draft the proposal. Grading and Ty's approval stay mandatory. The kit still never self-applies changes.
- **acceptance tests needed:** Existing self-review approval test stays. New test that a drafted proposal still waits for Ty.
- **needs-Ty-approval:** yes to apply any proposal
- **status:** mock

### M-036 Worker execute is a single chat call with no tools

- **file/location:** `tycluster/worker.py` (`_execute`)
- **what it does now:** The worker sends the goal to the endpoint and stores the reply. It does not run wish-specific code, simulations, backups, or literature search.
- **what real means:** For wishes that are software, the worker can run the matching real tool (still stdlib, still approval-gated) and store the tool output. Chat-only mock remains for tests.
- **acceptance tests needed:** Existing mock worker tests stay. New tests for one real tool path at a time.
- **needs-Ty-approval:** yes if the tool would change tysbox
- **status:** mock

### M-037 Science literature, pattern, and hypothesis steps do not gather sources

- **file/location:** `tycluster/science.py` (`run_science_literature`, `apply_literature_status`); `wishes/science/SCI-*-LIT.json`, `SCI-*-PAT.json`, `SCI-*-HYP.json`
- **what it does now:** `run_science_literature` writes a local cited desk note for LIT, PAT, and HYP units. Notes name checkable published sources and label speculation. `evidence_status` stays unchanged until `apply_literature_status` records literature evidence with a named source. A literature unit output without a source cannot raise status. Category D (`SCI-F002-LIT`) stays information-only: no methods, see a doctor. Mock runner output stays the test fallback. No paid database and no account login.
- **what real means:** LIT/PAT/HYP outputs cite checkable sources, label speculation, and can feed `set_evidence_status` only with real evidence kinds. Category D stays information-only.
- **acceptance tests needed:** A literature unit output without a source cannot raise status. Exclusion tests stay.
- **needs-Ty-approval:** no for desk literature; yes for any account login or paid database
- **status:** real — desk notes cite checkable sources and label speculation. Unsourced literature output cannot raise status. Category D stays information-only. Mock runner stays the test fallback.

### M-038 GPT4All is not an endpoint

- **file/location:** blueprint section 3 (GPT4All in `D:\GPT4ALL`); `tycluster/endpoints.py` (only `mock` and `openai_compatible`)
- **what it does now:** The kit can talk to an OpenAI-compatible localhost server. It has no GPT4All-specific endpoint.
- **what real means:** If Ty's GPT4All server speaks the same local chat API, document that URL. Otherwise add a stdlib local adapter. Do not install packages without Ty.
- **acceptance tests needed:** Localhost fixture or documented manual check. Remote GPT4All stays refused by default.
- **needs-Ty-approval:** yes to start or point at GPT4All on tysbox
- **status:** blocked — GPT4All lives on tysbox and has not been connected; needs Ty's approval

### M-039 Live resource measure on this Linux box is not a tysbox measurement

- **file/location:** `tycluster/resources.py` (`measure`); `tests/test_kit.py` (`test_measurement_functions_work_here`)
- **what it does now:** Live measure works on the current machine. That does not prove tysbox RAM, VRAM, disk, or the 1-2 worker plan.
- **what real means:** A Ty-approved read-only measurement on tysbox records RAM, disk on D:/F:, and `nvidia-smi`, then compares with the planner.
- **acceptance tests needed:** Keep the local live measure test. Add a stored tysbox measurement only after Ty runs it.
- **needs-Ty-approval:** yes
- **status:** blocked — tysbox measurement has not been taken in this repo

---

## Science-track claims (open items, not mocks)

These are physical or research claims. They are **not** software mocks to "make real". Track them by evidence status in `science.py`. All 1,233 generated science units currently start at `speculative` with empty `evidence_history`. Software around them (units, ladder, tests, simulations) can become real. The claims move only with cited evidence, one ladder step at a time. The 1,233 science units were not started on tysbox. Do not start them there without Ty. Do not claim that physical wishes already work.

Ladder: `speculative` → `consistent-with-known-physics` → `simulated` → `predicted` → `tested` → `replicated` → `established`. Side statuses: `disproven`, `blocked-by-known-law`. Nothing is marked proven. `established` needs independent replication.

Open claim groups (see `AI_Sciences_That_Humans_Cannot_Achieve.txt` and `wishes/catalog.json`):

- **Time travel / relativity (example: F018, F008, F040, and related C wishes).** Forward time dilation is measured science (GPS, muons, Hafele-Keating) and can be calculated or simulated. Backward time travel (closed timelike curves, wormholes) is unproven, faces chronology-protection arguments, and stays open. Agents build simulations and literature reviews. Agents do not claim a time machine works.
- **Category B research wishes (109).** Each has a 7-step science pipeline. Status stays speculative until a GRADE step records real evidence.
- **Category C parked wishes (67).** Science units may study them. They stay parked. Unparking needs real verified tools, grading, and Ty's approval.
- **Category D (F002).** One information-only literature unit. No methods.
- **Category E.** Permanently excluded. No science units. Never relabel into this track.
- **New sciences log.** Entries start as `proposed`, never `established`.

When a later agent records evidence, update the unit's `evidence_status` through `set_evidence_status` and note the wish id here. Do not convert an open physical claim into a MOCKS.md "real" software entry.
