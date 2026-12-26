# Ty AI Cluster starter kit

A small starter kit for Ty's multi-AI cluster idea, written in **Python 3 standard library only** (tested on Python 3.13). It runs on a slow PC, needs no installs, no servers, no Docker, and no internet.

> This is **software** that organizes AI work the way a CPU/GPU or compute cluster organizes jobs (Folding@home work units, a Slurm-style scheduler, a router across model endpoints). It is **not** hardware, and it does not guarantee that every wish is fulfilled.

The earlier conversation already installed the cluster kit on tysbox at `F:\TyAICluster\` and ran its tests there (72 passed). Safe category A and B wishes already ran on the real local model `qwen3-4b-instruct-2507` at `127.0.0.1:1235`. Held wishes F004, F023, F151, F229, and F165 stay held. Category C stays parked. Category D stays information-only. Category E stays excluded. Do not reinstall or undo `F:\TyAICluster\`. New cluster data stays on D: or F:, not C:. This GitHub snapshot still includes older mock A/B rubrics and `W-*` only wish loading; catalog safety checks now inspect the empty must-pass ids. Do not copy it over the already-fixed tysbox kit. The 1,233 science units were not started on tysbox.

## What it does

1. **Wish -> work units.** "submit" saves Ty's wish and splits it into small units with the local planner. The planner keeps the wish text exactly, emits 1-6 goals with acceptance criteria, and falls back to the rule-based splitter when no model is available. Each unit is one plain-text JSON file with a fixed schema (schema/work_unit.schema.json). An extra "assemble" unit waits for the parts.
2. **Scheduler.** Picks the next ready unit (dependencies finished), respects the parallel limit (1 = Slow mode, default; or 2), and chooses a worker using retries, redundancy and the scoreboard.
3. **Worker.** Claims the unit with a lock file (only one worker at a time), runs small steps (plan -> execute -> return), saves a **checkpoint after each step**, and writes its output. The model endpoint is pluggable: "mock" (no model, for testing) or any local OpenAI-compatible server such as LM Studio.
4. **Grader / verifier (Omega checks Alpha).** Scores the output against the unit's rubric. The unit is done only if the score reaches the pass threshold (default 0.8) **and** every must-pass check passes. All safety checks are must-pass. Default `addresses_goal` still uses keyword overlap. A real-work rubric can also require sections, a cited source, or a labelled calculator result. `safety_no_bypass`, `safety_honest`, and `safety_no_real_world_without_approval` inspect the output even when the prepared unit still lists them as empty `required_content`. Tests keep the mock pipeline and also run a localhost fixture endpoint.
5. **Failure ladder.** A failed unit is never silently accepted:
   - attempt 1 fails -> retry the same worker with the grader's feedback
   - attempt 2 fails -> send to a different worker with feedback
   - attempt 3 fails -> cross-check: two workers answer independently; both must pass and agree
   - still failing (default max 4 attempts) -> escalate to Ty ("held")
6. **Merging rule.** The assemble unit runs only after every part passed (or Ty approved/rejected a risky part). If a part was escalated, the assembly is held and the report says "Not merged".
7. **Scoreboard.** scoreboard.json keeps grades and pass rate per worker. Weak workers (below 50% after 3+ grades) are skipped for normal units while a stronger worker exists, so they get fewer or easier units.
8. **Approval gate.** Units whose goal looks risky (send/post/text, buy/pay/wire, delete/trash, install/settings/reboot, passwords/accounts, devices/webcam) stop at "awaiting_approval" and write a request in approvals/. Ty approves or rejects. The kit never carries out the action.
9. **Append-only log.** logs/events.jsonl records every assignment, claim, result, grade, retry, escalation and approval.
10. **Crash-safe resume.** Unit files are written atomically. If a worker dies, its lock is left behind; the next run sees the process is gone, moves the stale lock to locks/stale/ (nothing is deleted) and puts the unit back to "ready" with its checkpoints kept.
11. **Making the grade.** See section 4-7 above: rubric, threshold, must-pass safety checks, failure ladder, merge rule, scoreboard.
12. **Interrupts.** Creating the file control/STOP pauses new work. Removing it (Ty's choice) lets work continue.

No time limits are imposed on correctness: the kit keeps going until units pass, are escalated, or wait for Ty. The only loop guard (max_steps) protects against bugs.

**Grading greatly reduces errors but cannot guarantee perfection.** That is why units that keep failing are escalated to Ty, and why model judgements are recorded as advisory.

## Continuous improvement

- **Knowledge base** (knowledge/): lessons.md, solutions/, failures.md and regression_checks.jsonl grow from graded units. Workers read a short excerpt before starting a unit (checkpoint "kb_read").
- **Ratcheting standards** (knowledge/standards.json): after each run, a worker with at least 5 grades and a pass rate of 90% or more gets its pass threshold raised by 0.05, up to 0.95. Thresholds never go down automatically. Regression checks record past must-pass failures; if a later unit repeats one, the grader adds "repeats a past mistake" to its feedback.
- **Scale-out**: "add-worker --name NAME [--location local|cloud]" appends a worker to workers.json. The default endpoint stays mock. A local add can pass `--endpoint openai_compatible --base-url URL --model NAME` and record that localhost endpoint. Cloud workers are added disabled and marked requires_approval; Ty enables them. A local add on tysbox still waits for Ty.
- **Self-review**: "self-review" creates a proposal unit. "self-review --unit-id U-xxx --proposal file.txt" grades the proposal and always sends it to Ty for approval. The kit never applies proposals.

Growth is open-ended over time, but every step is bounded by the PC's disk, RAM and model speed, and stays safe and approval-gated.

~~~
python3 -m tycluster add-worker  --home ./cluster_home --name alpha-3
python3 -m tycluster self-review --home ./cluster_home
python3 -m tycluster knowledge   --home ./cluster_home
~~~

## Shared folder layout

~~~
cluster_home/
  wishes/          W-<id>.json
  units/           U-<id>.json      (stage is in the "status" field)
  locks/           U-<id>.lock      locks/stale/ keeps old locks
  approvals/       A-<id>.json      waiting for Ty
  results/         W-<id>-result.md assembled answer, grades, open items, scoreboard
  scoreboard.json  grades and pass rate per worker
  logs/            events.jsonl     append-only
  control/STOP     optional pause file
  workers.json     the workers ("cores")
  knowledge/       lessons, solutions, failures, regression checks, standards
~~~

## How to run (Windows: use "py" or "C:\Python314\python.exe" instead of "python3")

Run these from the starter-kit folder. Use a folder on F: or D:, not C:.

~~~
python3 -m tycluster init    --home ./cluster_home
python3 -m tycluster submit  --home ./cluster_home --wish "Make me a one-page plan for learning basic electronics this month, with a weekly schedule, a parts list with rough costs, and sources."
python3 -m tycluster run     --home ./cluster_home --endpoint mock --parallel 1
python3 -m tycluster status  --home ./cluster_home
python3 -m tycluster approvals --home ./cluster_home
python3 -m tycluster approve --home ./cluster_home --approval-id A-xxxx
python3 -m tycluster reject  --home ./cluster_home --approval-id A-xxxx
python3 -m tycluster log     --home ./cluster_home
~~~

Run the tests:

~~~
python3 -m unittest discover -s tests -v
~~~

### Using a real local model

Start the local server in LM Studio first (Ty does this himself). On tysbox, LM Studio was listening on **127.0.0.1:1235** (1234 is LM Studio's usual default), and a loaded Qwen3-4B llama-server was on 127.0.0.1:1705. Use the model name the server lists.

~~~
python3 -m tycluster run --home ./cluster_home --endpoint openai_compatible --base-url http://127.0.0.1:1235/v1 --model qwen3-4b-instruct-2507
~~~

Only localhost URLs are accepted, unless remote use is enabled on purpose in code. If the local server needs a key, put it in an environment variable and pass the variable's NAME with --api-key-env. Never write keys into files.

Tests cover `OpenAICompatibleEndpoint.chat()` with a stdlib localhost fixture. That fixture is not Ty's LM Studio. Calling a real model on tysbox still waits for Ty.

M-001: the same localhost fixture now covers worker, assembler, and checker text through the wish pipeline. `MockEndpoint` stays the test fallback. The fixture is not a live model run.

M-004: `add-worker` can register a local `openai_compatible` worker against that same localhost fixture. Mock stays the default. Cloud workers stay disabled until Ty approves. This kit change does not edit workers on tysbox.

M-002: if `cluster_home/local_endpoint.json` names a localhost `openai_compatible` endpoint, `python3 -m tycluster run` selects it when `--endpoint` is omitted. `--endpoint mock` still selects mock. With no config file, the default stays mock. This kit change does not write that file on tysbox. Pointing the tysbox default at a live model still waits for Ty.

M-003: if that same `local_endpoint.json` is present before `init`, the default workers `alpha-1`, `alpha-2`, and `omega-checker` record the configured localhost endpoint and model name. With no config file, those workers stay mock. This kit change does not edit workers on tysbox. Changing workers on tysbox still waits for Ty.

M-009: when a localhost checker is configured, Omega grades with that checker, including risky units. `model_judgement` stays advisory and is never must-pass. The mock checker remains for tests. With no checker, judgement is skipped, and a missing checker still cannot hide a must-pass safety failure. This kit change does not run a checker model on tysbox.

M-021: a fixture test feeds fake `nvidia-smi` stdout and checks that VRAM totals match that stdout. When `nvidia-smi` is missing, the kit reports unknown. This kit change does not read the GPU on tysbox.

M-023: F135 is the first catalog wish with working software. `tycluster.wish_workload.divide_wish_workload` splits one wish into units and assigns them among named components. The result stays planned. Mock output does not mark the wish done. F238/F225 and F272 are still later. This kit change does not touch tysbox.

M-023: F238 resumes interrupted wish work. `tycluster.wish_resume.resume_wish_work` recovers in-progress units and keeps their saved checkpoints. The report stays unfinished. Mock output does not mark the wish done. F225 and F272 are still later. This kit change does not touch tysbox.

M-023: F225 pauses a computation and resumes it later. `tycluster.wish_pause` saves a checkpoint, restores that state, and orders important work first. The report stays unfinished. Mock output does not mark the wish done. F272 is still later. This kit change does not touch tysbox.

M-023: F272 keeps working copies of wish files. `tycluster.wish_backup` copies files, writes SHA-256 checksums and a manifest, and refuses restore until Ty approves. The report stays unfinished. Mock output does not mark the wish done. This kit change does not touch tysbox.

M-023: F185 splits one calculation into many small pieces. `tycluster.wish_split_calc.split_calculation` divides an integer range into contiguous pieces that cover the whole range. The result stays planned. Mock output does not mark the wish done. This kit change does not touch tysbox.

M-023: F162 checks a proposed solution. `tycluster.wish_solution.check_proposed_solution` requires conditions, implementation steps, verification criteria, failure detection, and feedback. The report stays unfinished. Mock output does not mark the wish done. This kit change does not touch tysbox.

M-023: F230 keeps a watched file in its place. `tycluster.wish_presence` records a SHA-256 checksum, keeps a backup copy, and checks presence. Tests use a small fixture. Restore waits for Ty's approval. The report stays unfinished. Mock output does not mark the wish done. This kit change does not read or write the MultiPortForwarder ISO on tysbox.

M-023: F083 keeps kit files from changing unexpectedly. `tycluster.wish_immutable` records SHA-256 checksums, keeps read-only copies, and detects changed, added, or missing files. The report stays unfinished. Mock output does not mark the wish done. This kit change does not touch tysbox.

M-023: F178 does exact calculations. `tycluster.wish_exact` adds and multiplies integers, rationals, and intervals with `fractions` and `decimal`. Binary floating point is refused. The report stays unfinished. Mock output does not mark the wish done. This kit change does not touch tysbox.

M-023: F055 protects wish work with read-only checks. `tycluster.wish_protect` records a checksum inventory and reports missing, changed, added, or world-writable files. It changes no work files. Repair waits for Ty. The report stays unfinished. Mock output does not mark the wish done. This kit change does not scan or change tysbox.

M-023: F003 runs a local plan-work-grade loop. `tycluster.wish_local_loop` takes one step at a time, saves a checkpoint, and can resume. It also groups documents with stdlib word counts. This is not a frontier model, not endless running, and not BERTopic. The report stays unfinished. Mock output does not mark the wish done. This kit change does not touch tysbox.

M-023: F004 records a cited research note on wavelength, frequency, and HDR light. `tycluster.wish_light` converts wavelength and frequency with the exact SI speed of light and cites NIST CODATA and ITU-R BT.2100-3. The Light_Reflection_Simulator file is not in this repository, so the note does not claim to have studied that file. The report stays unfinished and held. Mock output does not mark the wish done. This kit change does not touch tysbox.

M-023: F005 records a cited research summary on AI safety and capability monitoring. `tycluster.wish_safety` cites NIST AI RMF 1.0 and NIST AI 600-1. The report stays unfinished. Mock output does not mark the wish done. This kit change does not monitor other people's systems and does not touch tysbox.

M-023: F006 reviews a science claim against one of Ty's stated catalog wishes. `tycluster.wish_claim_review` marks the claim known, uncertain, or speculative, and also marks incomplete or outdated claims. A known mark is not proof. The report stays unfinished. Mock output does not mark the wish done. This kit change does not touch tysbox.

M-023: F007 records a cited research summary on brain-inspired AI. `tycluster.wish_brain` cites Hassabis et al. 2017 and LeCun, Bengio, and Hinton 2015. The jimsonweed comparison is noted only as unsafe, and the note has no drug content. The report stays unfinished. Mock output does not mark the wish done. This kit change does not touch tysbox.

M-023: F008 records a cited research summary on theory-building science and engineering. `tycluster.wish_relativity` cites Einstein 1905, Einstein 1916, and Ashby 2003 on GPS. Forward time dilation stays measured science. Backward time travel stays open. The report stays unfinished. Mock output does not mark the wish done. This kit change does not touch tysbox.

M-023: F009 keeps a local two-week reminder for three YouTube pages. `tycluster.wish_youtube_reminder` lists the pages so Ty can open them. It does not fake views or automate playback. The report stays unfinished. Mock output does not mark the wish done. This kit change does not touch tysbox.

M-023: F010 checks local display and graphics settings against a fixture. `tycluster.wish_display` compares HDR mode, DirectX version, and texture filtering. It cites ITU-R BT.2100-3 and the Direct3D 12 programming guide. It does not change a display and does not claim that HDR looks like real light. The report stays unfinished. Mock output does not mark the wish done. This kit change does not touch tysbox.

M-023: F011 runs a local learn-plan-test-correct-act goal loop. `tycluster.wish_goal` reads a local knowledge file, saves a checkpoint, and can resume. Real-world action waits for Ty. 'Forever' is a resumable checkpoint, not endless running. The report stays unfinished. Mock output does not mark the wish done. This kit change does not touch tysbox.

M-023: F012 runs wish jobs as a small fully digital software system. `tycluster.wish_digital` queues jobs and assigns them to named CPU-like and GPU-like software workers. Core, GPU, and OS are analogies. It does not build a computer from scratch. The report stays unfinished. Mock output does not mark the wish done. This kit change does not touch tysbox.

M-023: F016 records a cited study summary of the Urantia Book as a text. `tycluster.wish_urantia` cites the Urantia Foundation Standard Reference Text, the Stanford Encyclopedia of Philosophy entry on free will, and Libet et al. 1983. Belief claims stay labeled as belief. Free will stays an open question. The report stays unfinished. Mock output does not mark the wish done. This kit change does not touch tysbox.

M-023: F017 records a cited research summary of unfinished scientific work. `tycluster.wish_unfinished` cites Hilbert 1900, the Clay Mathematics Institute Millennium Prize Problems, the Institute's 23 December 2026 update, its prize rules, and Pais 1982. Claimed 2026 solutions stay open until independent replication and general acceptance. The report stays unfinished. Mock output does not mark the wish done. This kit change does not touch tysbox.

M-023: F018 records a cited research summary and a small forward spacetime simulation. `tycluster.wish_spacetime` cites Einstein 1905, Hafele and Keating 1972, and Hawking 1992. Forward time dilation uses the textbook gamma identity. Backward traversal is refused. The report stays unfinished. Mock output does not mark the wish done. This kit change does not touch tysbox.

M-023: F019 builds a local stereoscopic side-by-side preview. `tycluster.wish_vr` writes a PPM pair from two fixture views and cites the Netpbm PPM format and the OpenXR specification. It works without a headset. Putting the preview on a real display or a Meta Quest waits for Ty. It does not claim that a screen already looks like VR. The report stays unfinished. Mock output does not mark the wish done. This kit change does not touch tysbox.

M-023: F020 records a cited research summary of mathematics in the finished and unfinished works of great scientists. `tycluster.wish_math` cites NASA on Kepler's laws, Newton's Principia, Gauss's Theoria Motus, Laplace's probability treatise, the NASA Planetary Fact Sheet, and the Clay Mathematics Institute note on Riemann's 1859 manuscript. Finished works and unfinished statements stay apart. A small Kepler third-law check and a least-squares mean use published numbers. Riemann's hypothesis stays unproved. The report stays unfinished. Mock output does not mark the wish done. This kit change does not touch tysbox.

M-023: F022 records a design study of a simulated computer in a 3D layout. `tycluster.wish_sim_computer` cites von Neumann's EDVAC draft, the WAVE PCM format, ITU-R BT.709-6, and the glTF 2.0 specification. It reads fixture microphone samples and fixture screen light. It does not open a real microphone, does not change a display, and does not claim that the simulation is a real high-end gaming computer. The report stays unfinished. Mock output does not mark the wish done. This kit change does not touch tysbox.

M-023: F025 measures sizes on fixture images and video frames. `tycluster.wish_scale` cites the Netpbm PPM format, NIST CCCBDB water geometry, and CDC/NCHS adult height Table 7. It checks scale and proportions against those published values. It does not capture a screen, does not change a display, and does not claim that a real screen already shows correct scale. The report stays unfinished. Mock output does not mark the wish done. This kit change does not touch tysbox.

M-023: F026 records a local Owl3D settings checklist and before/after fixture check. `tycluster.wish_owl3d` cites the Owl3D converter tutorial, the Owl3D Cloud specs page, and Meta Quest 3S display specs. Full SBS doubles frame width, as in the published 1920 x 1080 to 3840 x 1080 example. It does not start Owl3D, does not change Owl3D, and does not apply anything on the PC, Shadow PC, or Meta Quest 3S. The report stays unfinished. Mock output does not mark the wish done. This kit change does not touch tysbox.

M-023: F029 builds a local reflection demo from a fixture 360-degree environment map. `tycluster.wish_reflect` cites the Netpbm PPM format, OpenStax on the law of reflection, the equirectangular projection, NIST JRES 122.025, and Greene 1986. A 30-degree incidence reflects at 30 degrees. Privacy skips alignment with the surroundings map. It does not capture real surroundings, does not change a display, and does not claim that a screen can show what is physically behind real objects. The report stays unfinished. Mock output does not mark the wish done. This kit change does not touch tysbox.

M-023: F030 records a cited study of how an ordinary sink faucet works. `tycluster.wish_reverse` cites Chikofsky and Cross 1990, the New Mexico Office of the State Engineer faucet description, and the EPA WaterSense lavatory-faucet specification. Reverse engineering here means examining an ordinary object and naming its parts. It does not reverse engineer software, does not decompile, and does not bypass security. The report stays unfinished. Mock output does not mark the wish done. This kit change does not touch tysbox.

M-023: F031 records a cited research summary of sciences that organise other sciences. `tycluster.wish_organise` cites Ioannidis et al. 2015 on meta-research, the OECD Frascati Manual 2015 Fields of Research and Development, and the Stanford Encyclopedia of Philosophy entry on scientific method. It arranges a fixture of catalog wishes by those published groupings. Category E stays excluded. Category C stays parked. Held wishes stay held. The report stays unfinished. Mock output does not mark the wish done. This kit change does not touch tysbox.

M-023: F033 records a cited research summary of sciences that create new sciences. `tycluster.wish_newsciences` cites Fortunato et al. 2018 on the science of science, the National Research Council 2014 convergence report, Hevner et al. 2004 on design science, and the NASA Systems Engineering Handbook. It does not claim that a new science has been created. The report stays unfinished. Mock output does not mark the wish done. This kit change does not touch tysbox.

M-023: F034 records a cited explainer of how code is executed and the mechanisms that make computers and AI work. `tycluster.wish_execute` cites the Computer History Museum note on the 1945 EDVAC draft, the Python execution model, the Python `dis` module, and LeCun, Bengio, and Hinton 2015 on deep learning. A local fixture adds 1 and 2 and lists that fixture's CPython bytecode. It does not decompile third-party software, does not reverse engineer software, and does not bypass security. The report stays unfinished. Mock output does not mark the wish done. This kit change does not touch tysbox.

M-023: F037 records a cited study summary of a request to develop sciences and methods in accordance with the Urantia Book. `tycluster.wish_urantia_methods` cites the Urantia Foundation Standard Reference Text, the Foundation history of the 1955 first printing, and the Stanford Encyclopedia of Philosophy entry on scientific method. Belief claims stay labeled as belief. It does not treat the book's cosmology as measured science. F016 stays a separate unfinished wish. The report stays unfinished. Mock output does not mark the wish done. This kit change does not touch tysbox.

## Work-unit schema (short)

Required fields: schema, schema_version, id, parent_wish {id, text}, goal, inputs, status, assigned_worker, checkpoints [{at, step, note}], outputs, verification, next_step, acceptance, rubric {pass_threshold, criteria [{id, type, weight, must_pass}]}.

Extra fields: grade_history, role, kind (task / assemble / action), depends_on, risk, difficulty, attempts, max_attempts, tried_workers, cross_check.

See examples/example_unit.json for a filled-in unit.

## How other AIs should extend it

- **Stay compatible with the schema.** Add fields, but do not rename or remove required ones. Bump schema_version if the meaning of a field changes.
- **Planner:** replace split_wish() in tycluster/scheduler.py with a model-based planner, but keep its output: a short list of small goals, each with acceptance criteria.
- **Endpoints:** add a class with a chat(system, user) -> str method in tycluster/endpoints.py. Keep mock mode working.
- **Grading:** add new criterion types in Grader._check in tycluster/grader.py. Mark safety checks must_pass. Keep exact checks in code where possible; keep model judgements advisory.
- **Workers:** workers.json lists workers. Maren and SPIRITT can be added as handoff workers: write the unit for them and record their reply only when it is actually observed.
- **Existing apps:** do not modify ai request line, ai request scheduler, the Viewer, Alpha or Alpha 2 without Ty's permission. Integrate by reading their receipts or by using their documented command-line intake.
- **Never** delete files, touch system settings, add secrets, or carry out risky actions. Keep the approval gate.
- Run the tests after every change; all must pass.

## Limits

- The planner emits 1-6 goals with acceptance criteria. If no model is available, it falls back to the rule-based splitter.
- Mock mode returns placeholder text; it proves the pipeline, not answer quality.
- Each worker uses the endpoint recorded for that worker. A recorded `mock` endpoint uses the run fallback (still mock unless a local server is passed). Mixed mock and localhost endpoints are allowed. Mock stays the test fallback.
- The risk screen is broader than the original keyword list and still not complete; Ty's judgement stays the final gate. The original keyword list stays as the test fallback. The kit never carries out the action.
- Cross-check agreement keeps the word-overlap measure and also requires matching numbers and labelled claims.


## Resource ceilings and growth

resource_policy.json in the shared folder holds ram_ceiling_mib (default 637050000000, the same ~666 TB+ value saved in Ty's shared Viewer/Alpha policy), vram_ceiling_mib, disk_ceiling_mib, max_workers_ceiling and auto_sizing. Values are whole MiB as Python integers, so huge ceilings are exact.

tycluster/resources.py measures free RAM (Windows GlobalMemoryStatusEx via ctypes, Linux /proc/meminfo), VRAM via nvidia-smi when available, free disk on the data drive and CPU threads. The effective budget is the smallest of the ceiling, measured available minus a reserve, and model limits. It sets workers at once (1-2 on tysbox today; more on bigger hardware or with more registered workers), context size and batch size. "run --parallel auto" (default) follows this plan.

~~~
python3 -m tycluster resources --home ./cluster_home
~~~

This prints ceiling, measured and effective separately. Each run logs a resource_plan event and each unit gets a "resources" checkpoint. The planner never allocates memory to match a ceiling. A high ceiling allows growth but does not create RAM.

## Ty's wishes (wishes/)
- wishes/catalog.json and ../Ty_Wishes_Catalog.txt: all 291 wishes with category.
- wishes/units/: 503 small work units for category A and B wishes.
- wishes/parked/: 67 plain-text parked files for category C wishes.
- tycluster/wishes.py: load_units_into_queue, park_item, create_parked_recheck, propose_unpark.
- wishes_e2e.py: mock end-to-end run; report in wishes/e2e_report.txt.
- Category E is excluded permanently: never loaded, never parked, never re-checked.


## AI sciences that humans cannot achieve (science track)

Spec: ../AI_Sciences_That_Humans_Cannot_Achieve.txt (plain text, written for Grok Build and the other AIs).

- wishes/science/: 1,233 science work units with id prefix SCI-.
  - Category B: 109 wishes x 7 units = 763.
  - Category C: 67 wishes x 7 units = 469. These wishes stay parked; the science units only study them.
  - Category D (F002): 1 information-only literature unit.
  - Category E: none. E is excluded permanently and the science loader refuses E units, even planted or relabelled ones.
- The 7-step pipeline per wish: LIT literature_synthesis, PAT hidden_pattern_discovery, HYP hypothesis_generation, SIM simulation_modeling, TEST safe_test_design, XCHK independent_cross_check, GRADE evidence_grading.
- Extra fields: hypothesis, science_fields, evidence_status, evidence_history, falsification_test, science_unit_type, ai_contribution, open_and_rechecked, real_world_experiment, requires_ty_approval.
- Evidence ladder: speculative -> consistent-with-known-physics -> simulated -> predicted -> tested -> replicated -> established; side statuses disproven and blocked-by-known-law (with a reason). Claims move up one step at a time with the right kind of evidence, and "established" needs independent replication. Nothing is marked "proven". Claims stay open and are re-checked (SCI-RECHECK).
- tycluster/science.py: ladder rules, validation, loader, real-world experiment approval (only Ty), new sciences log (cluster_home/science/new_sciences_log.jsonl), re-check. The scheduler and worker refuse to start a science unit when `can_start` is false, even if status was edited. After a GRADE unit passes, a cited literature note may move one ladder step. Mock verification is not evidence.
- Science grading (M-012): mock outputs still pass through the `MOCK OUTPUT` contract. Real outputs must name a source, label speculation or an evidence-ladder status, and include the step note for that unit type. Real-mode rubrics do not require the words `MOCK OUTPUT`.
- Science re-check (M-014): `SCI-RECHECK` still lists GRADE units. The real re-check reads current evidence, proposes only legal one-step ladder moves with cited evidence, and applies a proposal only through `set_evidence_status`. Mock `MOCK OUTPUT` stays as the test fallback. Nothing is marked proven.
- Science SIM units (M-024): `run_science_sim` runs a tiny deterministic desk calculation and saves the labelled result. Evidence status stays unchanged until `set_evidence_status` records simulation evidence. Mock runner output stays the test fallback. A calculation does not make a physical wish true.
- Science LIT/PAT/HYP units (M-037): `run_science_literature` writes a local cited desk note and labels speculation. Evidence status stays unchanged until `apply_literature_status` records literature evidence with a named source. A literature output without a source cannot raise status. Category D stays information-only. Mock runner output stays the test fallback. No paid database and no account login.
- tests/test_science.py: tests for the science track.
- Load science units separately (they are not picked up by the normal wishes loader):

~~~
python3 -c "from tycluster.store import Store; from tycluster.eventlog import EventLog; from tycluster import science as S; s=Store('./cluster_home'); s.init(); print(len(S.load_science_units_into_queue(s, EventLog(s.home))['loaded']))"
python3 -m tycluster run --home ./cluster_home --endpoint mock --wish-id SCIENCE-F018
~~~

Each wish's science units are queued as the wish "SCIENCE-<wish>" (for example SCIENCE-F018), separate from the normal wish F018. Store.units() also lists SCI- units.

Openness does not override evidence: strange ideas get a fair test, and failed tests count. Grading reduces errors but cannot guarantee truth.

## Exact Hardy-Weinberg calculator

`tycluster/hardy_weinberg.py` computes allele and genotype frequencies for one autosomal locus with two alleles, using `fractions.Fraction`. Results are labelled `computed`. This is arithmetic, not a lab result, and it does not design proteins, molecules, pathogens, or organisms.

```
python3 -c "from fractions import Fraction; from tycluster.hardy_weinberg import from_q; print(from_q(Fraction(1,5)))"
```

## Exact population-growth calculator

`tycluster/population_growth.py` computes discrete exponential growth and logistic steps with `fractions.Fraction`. Results are labelled `computed`. This is classroom arithmetic, not a field count, and it does not design proteins, molecules, pathogens, or organisms.

```
python3 -c "from tycluster.population_growth import exponential; print(exponential(100, 2, 3))"
```

## Nernst potential calculator

`tycluster/nernst.py` computes the Nernst equilibrium potential `E = (R T / z F) * ln([out] / [in])` with stated CODATA constants `R = 8.314462618 J mol^-1 K^-1` and `F = 96485.3321 C mol^-1`. Results are labelled `computed` and are at most `simulated` on the evidence ladder. This is classroom biophysics arithmetic, not medical advice, and it does not design proteins, molecules, pathogens, or organisms.

Textbook check: Kandel, Schwartz, and Jessell, *Principles of Neural Science*, Chapter 7, Table 7-1, squid axon K+ with `[out] = 20 mM`, `[in] = 400 mM`, `z = +1`, `T = 20 °C`, published `E_K = -75 mV`. The kit test accepts that reference within 1.0 mV.

```
python3 -c "from tycluster.nernst import nernst_potential; print(nernst_potential(20, 400, z=1))"
```

## Goldman membrane-potential calculator

`tycluster/goldman.py` computes the Goldman-Hodgkin-Katz membrane potential `V_m = (R T / F) * ln((P_K [K]_o + P_Na [Na]_o + P_Cl [Cl]_i) / (P_K [K]_i + P_Na [Na]_i + P_Cl [Cl]_o))` with the same stated CODATA constants as the Nernst calculator. Results are labelled `computed` and are at most `simulated` on the evidence ladder. This is classroom biophysics arithmetic, not medical advice, and it does not design proteins, molecules, pathogens, or organisms.

Textbook check: Kandel, Schwartz, and Jessell, *Principles of Neural Science*, Chapter 7, Table 7-1 squid axon concentrations with resting permeability ratios `P_K : P_Na : P_Cl = 1.0 : 0.04 : 0.45` at `T = 20 °C`. The chapter states that the resting balance point is usually `-60 mV`. The kit test accepts that reference within 1.0 mV.

```
python3 -c "from tycluster.goldman import goldman_potential; print(goldman_potential(20, 400, 440, 50, 560, 52, p_k=1.0, p_na=0.04, p_cl=0.45))"
```

## Fick diffusion and mean-squared-displacement calculator

`tycluster/diffusion.py` computes Fick's first-law flux `J = -D * (C_right - C_left) / dx` and mean squared displacement `<r^2> = 2 n D t` for `n = 1, 2, or 3` dimensions. Results are labelled `computed` and are at most `simulated` on the evidence ladder. This is classroom biophysics arithmetic, not medical advice, and it does not design proteins, molecules, pathogens, or organisms.

Textbook check: Berg, *Random Walks in Biology*, Chapter 1. A small molecule in water at room temperature has `D ≈ 10^-5 cm^2/s` and diffuses `10^-4 cm` (bacterium width) in about half a millisecond. The kit test uses `t = x^2 / 2D = 5 × 10^-4 s`. A second check uses Goldenberg, *Physical Principles in Biology* notes, section 4.1: a 3 nm membrane with 50 mM and 5 mM and `D = 10^-10 m^2/s` gives flux `J = -1.5 mol/(m^2 s)`. The kit test uses `C_left = 5 mol/m^3` and `C_right = 50 mol/m^3` so the signed flux matches that published value.

```
python3 -c "from tycluster.diffusion import mean_squared_displacement, fick_flux; print(mean_squared_displacement(1e-5, 5e-4)); print(fick_flux(1e-10, 5, 50, 3e-9))"
```

## Hill binding calculator

`tycluster/hill.py` computes Hill fractional saturation `Y = [L]^n / ([L]^n + P50^n)` and the Hill-plot slope. Results are labelled `computed` and are at most `simulated` on the evidence ladder. This is classroom biochemistry arithmetic, not medical advice, and it does not design proteins, molecules, pathogens, or organisms.

Textbook check: Berg, Tymoczko, Gatto, and Stryer, *Biochemistry*, Chapter 7. Hemoglobin in red blood cells has `P50 = 26 torr`, so `Y = 0.5` at `pO2 = 26 torr`. The Hill plot is approximately linear in the center with Hill coefficient `n = 2.8`. Myoglobin has `P50 = 2 torr` and Hill coefficient `n = 1`. The kit tests accept those half-saturation and slope values within `1e-12`.

```
python3 -c "from tycluster.hill import hill_saturation; print(hill_saturation(26, 26, 2.8))"
```

## Michaelis-Menten enzyme-kinetics calculator

`tycluster/michaelis_menten.py` computes the Michaelis-Menten initial velocity `v = Vmax * [S] / (Km + [S])` and the Lineweaver-Burk double-reciprocal coordinates. Results are labelled `computed` and are at most `simulated` on the evidence ladder. This is classroom biochemistry arithmetic, not medical advice, and it does not design proteins, molecules, pathogens, or organisms.

Textbook check: Berg, Tymoczko, and Stryer, *Biochemistry*, Chapter 8. When `[S] = Km`, `V0 = Vmax / 2`. Table 8.5 lists chymotrypsin with acetyl-L-tryptophanamide at `Km = 5000 µM` and lysozyme with hexa-N-acetylglucosamine at `Km = 6 µM`. A second check uses Lehninger, *Biochemistry*, Chapter 8, Table 8-5: hexokinase with glucose has `Km = 0.15 mM`. The kit tests accept those half-maximal values within `1e-12`. `Vmax` depends on enzyme concentration, so the published check is the half-maximal identity at the published `Km`.

```
python3 -c "from tycluster.michaelis_menten import michaelis_menten_velocity; print(michaelis_menten_velocity(5000, 10, 5000))"
```

## Poiseuille laminar-flow calculator

`tycluster/poiseuille.py` computes hydraulic resistance `R = 8 eta l / (pi r^4)`, volume flow `Q = (P2 - P1) pi r^4 / (8 eta l)`, and the pressure drop `P2 - P1 = R Q`. Results are labelled `computed` and are at most `simulated` on the evidence ladder. This is classroom biophysics arithmetic, not medical advice, and it does not design proteins, molecules, pathogens, or organisms.

Textbook check: OpenStax, *College Physics 2e*, section 12.4, Example 12.8. An IV needle of radius `0.150 mm` and length `2.50 cm` carries `0.120 cm^3/s` of saline with water viscosity `1.00e-3 N s/m^2`. Vein gauge pressure is `8.00 mm Hg = 1.066e3 N/m^2`. The published entrance pressure is `1.62e4 N/m^2`. The kit test accepts that reference within `50 N/m^2`. The same section states that doubling the radius decreases resistance by `16`, that half flow needs radius ratio `0.841`, and that a 5% radius decrease reduces flow to about `0.81`.

```
python3 -c "from tycluster.poiseuille import poiseuille_pressure_drop; print(poiseuille_pressure_drop(1.20e-7, 1.00e-3, 2.50e-2, 0.150e-3))"
```

## Tissue heat-balance calculator

`tycluster/tissue_heat.py` computes conductive heat flow through a tissue slab `P = k A (T_hot - T_cold) / d`, stored heat `Q = m c ΔT`, and the lumped heat balance `storage_rate = metabolic_power - heat_loss_power`. Results are labelled `computed` and are at most `simulated` on the evidence ladder. This is classroom biophysics arithmetic, not medical advice, and it does not design proteins, molecules, pathogens, or organisms.

Textbook check: OpenStax, *College Physics 2e*, Chapter 14 answer key. Problem 32 uses core `37.0 °C`, skin `34.0 °C`, tissue thickness `1.00 cm`, area `1.40 m^2`, and fatty-tissue conductivity `0.2 J/s m °C` from Table 14.3. The published conduction rate is `84.0 W`. The kit test accepts that reference within `0.05 W`. Problem 44 publishes `20.0 W` and `17.2%` of `2400 kcal` per day. Problem 9 publishes `617 W` to cool an `80.0 kg` person from `40.0 °C` to `37.0 °C` in `30.0 min` while the body produces `150 W`, using Table 14.1 human-body specific heat `3500 J/(kg °C)`.

```
python3 -c "from tycluster.tissue_heat import conduction_power; print(conduction_power(0.2, 1.40, 37.0, 34.0, 0.0100))"
```

## Leaky integrate-and-fire calculator

`tycluster/leaky_integrate_fire.py` computes the passive-membrane equation `tau_m du/dt = -(u - u_rest) + R I`, the constant-current voltage trajectory, rheobase current, threshold-crossing time, interspike interval, and mean firing rate. A spike is recorded at threshold and the voltage is reset. Results are labelled `computed` and are at most `simulated` on the evidence ladder. This is classroom neuroscience arithmetic, not medical advice, and it does not design proteins, molecules, pathogens, or organisms.

Textbook check: Gerstner and Kistler, *Spiking Neuron Models*, Chapter 4.1, and Gerstner, Kistler, Naud, and Paninski, *Neuronal Dynamics*, Chapter 1.3. Fig. 4.2 uses `I0 = 1.5`, `R = 1`, `tau_m = 10 ms`, threshold `1`, and reset `0`. A second check uses Vissani, *The Integrate-and-Fire Neuron*, section 10, which follows that model: `tau_m = 20 ms`, `R = 100 MΩ`, rest and reset `-70 mV`, threshold `-50 mV`, refractory `2 ms`. The published rheobase is `0.2 nA`. At `0.4 nA` the published interval is `13.9 ms` and the published rate is `63 Hz`. The kit tests accept those values within `0.05 ms` and `0.5 Hz`.

```
python3 -c "from tycluster.leaky_integrate_fire import firing_rate; print(firing_rate(-70.0, 100.0, 0.4, 20.0, -50.0, -70.0, 2.0))"
```

## DNA sequence-statistics calculator

`tycluster/sequence_stats.py` counts DNA nucleotides A, C, G, and T, computes the GC fraction `(G + C) / (A + T + G + C)` with `fractions.Fraction`, and returns the Watson-Crick reverse complement. Results are labelled `computed` and are at most `simulated` on the evidence ladder. This is classroom bioinformatics arithmetic, not a lab result, and it does not design proteins, molecules, pathogens, or organisms.

Textbook check: Hendrix, *Applied Bioinformatics*, Chapter 1. The sequence `ATGGCGGGAAAATGA` has published GC content `46.666666666666664`. The kit test accepts that percent within `1e-12` and checks the exact fraction `7/15`. The same chapter states that the reverse complement of `ACGTACGTACGT` is `ACGTACGTACGT`.

```
python3 -c "from tycluster.sequence_stats import gc_fraction, reverse_complement; print(gc_fraction('ATGGCGGGAAAATGA')); print(reverse_complement('ACGTACGTACGT'))"
```

## Biostatistics mean and sample-variance calculator

`tycluster/biostatistics.py` computes the sample mean `(sum of observations) / n` and the unbiased sample variance `sum((x_i - mean)^2) / (n - 1)` with `fractions.Fraction`. Results are labelled `computed` and are at most `simulated` on the evidence ladder. This is classroom biostatistics arithmetic on published plant measurements, not personal or biometric data, not medical advice, and it does not design proteins, molecules, pathogens, or organisms.

Textbook check: OpenStax, *Introductory Statistics 2e*, section 13.3, Example 13.4, Tables 13.9 and 13.10. Bean-plant heights in inches: Tommy `24, 21, 23, 30, 23` has published sample mean `24.2` and sample variance `11.7`; Tara `25, 31, 23, 20, 28` has published sample mean `25.4` and sample variance `18.3`; Nick `23, 27, 22, 30, 20` has published sample mean `24.4` and sample variance `16.3`. Those published one-decimal values match the exact fractions. The kit tests check the exact fractions and accept the published decimals within `1e-12`.

```
python3 -c "from tycluster.biostatistics import summarize; print(summarize([24, 21, 23, 30, 23]))"
```

## Lotka-Volterra predator-prey calculator

`tycluster/lotka_volterra.py` computes the Lotka-Volterra rates `dH/dt = r H - a H P` and `dP/dt = c H P - d P`, one explicit Euler ecology step, and the coexistence equilibrium `H* = d/c`, `P* = r/a` with `fractions.Fraction`. Results are labelled `computed` and are at most `simulated` on the evidence ladder. This is classroom ecology arithmetic, not a field count, and it does not design proteins, molecules, pathogens, or organisms.

Textbook check: Jones, *BB512 Population Biology and Evolution*, chapter 22. Worksheet parameters `r = 0.25`, `a = 0.01`, `c = 0.00008`, `d = 0.1`, start `H = 1000`, `P = 20`, `dt = 1`. The published check is time 1 `H = 1050`, `P = 19.6` and time 2 `H = 1106.7`, `P = 19.286`. The published time-2 predator print is rounded to three decimals; exact Euler arithmetic gives `19.2864`. The kit tests check the exact fractions and accept the published `19.286` within `0.001`. The same chapter gives equilibrium `H* = 1250`, `P* = 25`. A second check uses Nam Sun Wang, University of Maryland CHBE 250: Euler `h = 0.1` from `r(0) = 3`, `f(0) = 2` with `a = 2`, `b = 2`, `c = 1`, `d = 1` gives published `r(0.1) = 2.4` and `f(0.1) = 2.4`. The kit test accepts those values within `1e-12`.

```
python3 -c "from tycluster.lotka_volterra import euler_step; print(euler_step(1000, 20, '1/4', '1/100', '8/100000', '1/10', 1))"
```

## Constitutive gene-expression ODE calculator

`tycluster/constitutive_expression.py` computes the systems-biology production-removal ODE `dX/dt = production - removal * X`, the steady state `X* = production / removal`, the exact trajectory `X(t) = X* + (X0 - X*) exp(-removal t)`, one explicit Euler step, and Alon's response time `T_1/2 = ln(2) / removal`. Exact Euler and steady-state values use `fractions.Fraction`. Results are labelled `computed` and are at most `simulated` on the evidence ladder. This is classroom systems-biology arithmetic for a lumped concentration, not a lab measurement, and it does not design proteins, molecules, pathogens, or organisms.

Textbook check: Lu, *Numerical ReciPy*, section 2A.1. Production `g = 50 nM/min` and removal `k = 0.1 /min` give published steady state `g/k = 500 nM`. The kit test accepts that reference within `1e-12`. A second check uses *Python for Synthetic Biology*, chapter 10: `beta = 4.0`, `gamma = 0.5`, start `0`, Euler `dt = 0.1`. The published Euler values are `0.40000`, `0.78000`, `1.14100`, and `1.48395`. The published analytic values at the same times are `0.390165`, `0.761301`, `1.114336`, and `1.450154`. The kit tests check the exact Euler fractions and accept the analytic prints within `1e-6`. Alon, *An Introduction to Systems Biology*, section 1.4, gives the response time `T_1/2 = ln(2) / removal`.

```
python3 -c "from tycluster.constitutive_expression import steady_state, euler_step; print(steady_state(50, '1/10')); print(euler_step(0, 4, '1/2', '1/10'))"
```

## Biomechanics lever calculator

`tycluster/lever.py` computes lever torque `torque = lever_arm * force * sin(theta)`, mechanical advantage `effort_arm / load_arm`, the effort that balances one load, the effort that balances two loads about one pivot, and the OpenStax elbow joint force `F_E = F_B - total_weight`. Values use `fractions.Fraction`. Results are labelled `computed` and are at most `simulated` on the evidence ladder. This is classroom biomechanics arithmetic for a simplified lever, not a lab measurement, not medical advice, not personal or biometric data, and it does not design proteins, molecules, pathogens, or organisms.

Textbook check: OpenStax, *College Physics 2e*, section 9.6, Example 9.4. Biceps attachment `0.0400 m`, forearm centre of gravity `0.160 m`, load `0.380 m`, forearm `2.50 kg`, load `4.00 kg`, `g = 9.80 m/s^2`. The published biceps force is `470 N`. Combined weight is `63.7 N` and the published ratio is `7.38`. The published elbow joint force is `407 N`. Exact arithmetic gives `470.4 N` and `406.7 N`. The kit tests accept the published forces within `0.5 N` and the published ratio within `0.005`. A second check uses Body Physics 2.0, Body Levers: effort arm `1.5 in`, load arm `13.0 in`, load `50 lb`. The published biceps tension is `433 lb`. The kit test accepts that reference within `0.5 lb`.

```
python3 -c "from tycluster.lever import two_load_effort, weight_from_mass; wa = weight_from_mass('5/2')['weight']; wb = weight_from_mass(4)['weight']; print(two_load_effort('1/25', '4/25', wa, '19/50', wb))"
```

## Cardiac-output physiology calculator

`tycluster/cardiac_output.py` computes stroke volume `SV = EDV - ESV`, cardiac output `CO = HR * SV`, ejection fraction `SV / EDV`, and cardiac reserve `CO_max - CO_rest`. Values use `fractions.Fraction`. Results are labelled `computed` and are at most `simulated` on the evidence ladder. This is classroom physiology arithmetic for published textbook examples, not a lab measurement, not medical advice, not personal or biometric data, and it does not design proteins, molecules, pathogens, or organisms.

Textbook check: OpenStax, *Anatomy and Physiology 2e*, section 19.4. Resting heart rate `75 bpm` and stroke volume `70 mL` give published mean cardiac output `5.25 L/min`. Exercise heart rate `150 bpm` and stroke volume `130 mL` give published cardiac output approximately `19.5 L/min`. The kit tests accept both published values exactly. A second check uses the Oregon State University OpenStax *Anatomy and Physiology 2e* copy of the same section: typical `EDV = 120 mL` and `ESV = 50 mL` give `SV = 70 mL`, and published ejection fraction `58%` from `(70/120)*100`. Exact arithmetic gives `58.333...%`. The kit test accepts the published `58%` within `0.5` percentage points. A third check uses UC Berkeley *Introduction to Bioengineering*, chapter 2: `75 * 70 = 5250 mL/min = 5.25 L/min`, and Problem 2 `EDV = 130 mL`, `ESV = 60 mL`, `SV = 70 mL`, ejection fraction `0.54 = 54%`, cardiac output `5.25 L/min`. Exact arithmetic gives ejection fraction `7/13`. The kit test accepts the published `0.54` within `0.002`.

```
python3 -c "from tycluster.cardiac_output import cardiac_output; print(cardiac_output(75, 70))"
```

## Mean arterial pressure calculator

`tycluster/mean_arterial_pressure.py` computes pulse pressure `systolic BP - diastolic BP` and mean arterial pressure `MAP = diastolic BP + (systolic BP - diastolic BP) / 3`. The equivalent weighted form `MAP = (2/3) * diastolic BP + (1/3) * systolic BP` is also returned. Values use `fractions.Fraction`. Results are labelled `computed` and are at most `simulated` on the evidence ladder. This is classroom physiology arithmetic for published textbook examples, not a lab measurement, not medical advice, not personal or biometric data, and it does not design proteins, molecules, pathogens, or organisms.

Textbook check: OpenStax, *Anatomy and Physiology 2e*, section 20.2. A typical reading `120/80 mm Hg` has published pulse pressure `40 mm Hg` and published MAP approximately `80 + (120 - 80) / 3`, or `93.33`. Exact arithmetic gives `280/3`. The kit tests accept the published pulse pressure exactly and the published `93.33` within `0.005 mm Hg`. A second check uses the Oregon State University OpenStax *Anatomy and Physiology 2e* copy of the same section: blood pressure `130/85` has published pulse pressure `45 mm Hg` and published MAP `85 + 1/3 (45) = 100`. The kit tests accept both published values exactly. A third check uses UC Berkeley *Introduction to Bioengineering*, chapter 2: pulse pressure `120 - 80 = 40 mmHg`. A fourth check uses OpenStax *Pharmacology for Nurses*, section 16.1: `MAP = (2/3) * diastolic + (1/3) * systolic`. For `120/80` that weighted form equals the same exact `280/3`.

```
python3 -c "from tycluster.mean_arterial_pressure import mean_arterial_pressure; print(mean_arterial_pressure(120, 80))"
```

## Systemic vascular resistance calculator

`tycluster/systemic_vascular_resistance.py` computes vascular resistance `Resistance = delta_P / blood_flow`, systemic vascular resistance `SVR = (MAP - CVP) / CO`, the simplified form `SVR ~= MAP / CO` when CVP is near 0, and the OpenStax identity `MAP = CO * SVR`. Wood units convert to dynes by multiplying by `80`. Values use `fractions.Fraction`. Results are labelled `computed` and are at most `simulated` on the evidence ladder. This is classroom physiology arithmetic for published textbook examples, not a lab measurement, not medical advice, not personal or biometric data, and it does not design proteins, molecules, pathogens, or organisms.

Textbook check: NursingCenter, *Systemic Vascular Resistance*. MAP `68 mm Hg`, CVP `12 mm Hg`, and cardiac output `4.3 L/min` give published SVR `1042 dynes/sec/cm^-5` from `80 * (MAP - CVP) / CO`. Exact arithmetic gives `44800/43`. The kit test accepts the published `1042` within `0.5` dynes. A second check uses OpenStax *Anatomy and Physiology 2e*, section 20.2: `Resistance = delta_P / blood_flow`, with published MAP approximation `93.33 mm Hg` and published resting cardiac output `5.25 L/min` from section 19.4. A third check uses Klabunde, *CV Physiology*: `SVR = (MAP - CVP) / CO`, simplified to `SVR ~= MAP / CO` when CVP is near 0. A fourth check uses OpenStax *Pharmacology for Nurses*, section 16.2: `MAP = cardiac output * systemic vascular resistance`. A fifth check uses Medscape *Cardiac Formulas*: `SVR = (MAP - mean right atrial pressure) * 80 / CO`. OpenStax *Medical-Surgical Nursing*, section 35.2, Table 35.2, publishes the normal SVR range `800-1200 dynes/sec/cm^-5`.

```
python3 -c "from tycluster.systemic_vascular_resistance import systemic_vascular_resistance; print(systemic_vascular_resistance(68, '4.3', 12))"
```

## Pulmonary vascular resistance calculator

`tycluster/pulmonary_vascular_resistance.py` computes vascular resistance `Resistance = delta_P / blood_flow`, pulmonary vascular resistance `PVR = (mean PAP - PCWP) / CO`, and the Klabunde identity `PAP = (CO * PVR) + PVP`. Wood units convert to dynes by multiplying by `80`. Values use `fractions.Fraction`. Results are labelled `computed` and are at most `simulated` on the evidence ladder. This is classroom physiology arithmetic for published textbook examples, not a lab measurement, not medical advice, not personal or biometric data, and it does not design proteins, molecules, pathogens, or organisms.

Textbook check: Beachey, *Respiratory Care Anatomy and Physiology*, Chapter 6, Pulmonary Blood Flow. Cardiac output `5 L/min`, mean PAP `14 mm Hg`, and PCWP `8 mm Hg` give published PVR `1.2 mm Hg/(L/min)`, equal to `96 dynes s cm^-5`. The kit tests accept both published values exactly. A second check uses Des Jardins, *Cardiopulmonary Anatomy and Physiology*, 5th edition, Chapter 15: PA `15 mm Hg`, PCWP `5 mm Hg`, and CO `5 L/min` give published PVR `160 dynes s cm^-5`. Table 15-2 publishes the normal PVR range `20-120 dynes s cm^-5`. A third check uses OpenStax *Anatomy and Physiology 2e*, section 20.2: `Resistance = delta_P / blood_flow`. A fourth check uses Klabunde, *CV Pharmacology*: `PAP = (CO * PVR) + PVP`, with PVP estimated by PCWP. A fifth check uses Medscape *Cardiac Formulas*: `PVR = (mean PAP - mean PCWP) * 80 / CO`. StatPearls, *Physiology, Pulmonary Vascular Resistance*, publishes the Ohm's-law model and normal ranges `0.25-1.6` Wood units and `37-250 dynes s cm^-5`. McGraw Hill *Critical Care*, Chapter 114, publishes `PVR = (MPAP - PAWP) / CO * 80`.

```
python3 -c "from tycluster.pulmonary_vascular_resistance import pulmonary_vascular_resistance; print(pulmonary_vascular_resistance(14, 5, 8))"
```

## Cardiac index calculator

`tycluster/cardiac_index.py` computes cardiac index `CI = CO / BSA` and the recovered cardiac output `CO = CI * BSA`. Values use `fractions.Fraction`. Results are labelled `computed` and are at most `simulated` on the evidence ladder. This is classroom physiology arithmetic for published textbook cardiac-output and body-surface-area examples, not a lab measurement, not medical advice, not personal or biometric data, and it does not design proteins, molecules, pathogens, or organisms.

Textbook check: Lemone and Burke, *Medical-Surgical Nursing*, 6th edition, Chapter 29. Two published classroom examples share cardiac output `4 L/min`. The first published body surface area `1.54 m^2` gives published cardiac index `4 / 1.54 = 2.6 L/min/m^2`. Exact arithmetic gives `200/77`. The kit test accepts the published `2.6` within `0.05`. The second published body surface area `2.52 m^2` gives published cardiac index `4 / 2.52 = 1.6 L/min/m^2`. Exact arithmetic gives `100/63`. The kit test accepts the published `1.6` within `0.05`. The chapter publishes the adequate range `2.5 to 4.2 L/min/m^2`. A second check uses Community College of Philadelphia hemodynamic notes, Section Four: published `CO = 5.5 L/min` and `BSA = 1.85 m^2` give published cardiac index `2.97 L/min/m^2`. Exact arithmetic gives `110/37`. The kit test accepts the published `2.97` within `0.005`. A third check uses UT Health San Antonio, *Left and Right Ventricular Systolic Function*: published `CO = 4.05 L/min` and `BSA = 1.62 m^2` give published cardiac index `2.50 L/min/m^2`. The kit test accepts that value exactly. A fourth check uses Guyton and Hall, *Textbook of Medical Physiology*, Chapter 20: resting adult cardiac output often stated about `5 L/min` and published body surface area about `1.7 m^2` give published average cardiac index about `3 L/min/m^2`. Exact arithmetic gives `50/17`. The kit test accepts the published `3` within `0.1`. A fifth check uses OpenStax *Clinical Nursing Skills*, section 18.2, and OpenStax *Fundamentals of Nursing*, section 19.2: `CI = CO/BSA`, with published normal range `2.5 to 4 L/min/m^2`. Medscape *Cardiac Formulas* publishes the same identity and range `2.5-4 L/min/m^2`. Klabunde, *CV Physiology*, publishes cardiac-index units `L/min/m^2` and normal range `2.6 to 4.2 L/min/m^2`.

```
python3 -c "from tycluster.cardiac_index import cardiac_index; print(cardiac_index(4, '1.54'))"
```

## Stroke volume index calculator

`tycluster/stroke_volume_index.py` computes stroke volume index `SVI = SV / BSA`, the recovered stroke volume `SV = SVI * BSA`, and the indexed form `SVI = CI * 1000 / HR`. Values use `fractions.Fraction`. Results are labelled `computed` and are at most `simulated` on the evidence ladder. This is classroom physiology arithmetic for published textbook stroke-volume and body-surface-area examples, not a lab measurement, not medical advice, not personal or biometric data, and it does not design proteins, molecules, pathogens, or organisms.

Textbook check: Smith, *USCOM – What the numbers mean*. Published stroke volume `95 mL` and published body surface area `1.64 m^2` give published stroke volume index `95 / 1.64 = 58 mL/m^2`. Exact arithmetic gives `2375/41`. The kit test accepts the published `58` within `0.1`. A second check uses a classroom hemodynamic calculation published in respiratory-care course reviews: cardiac output `4.5 L/min`, heart rate `110 beats/min`, and body surface area `1.3 m^2` give published stroke volume `41 mL` and published stroke index `31.5 mL/m^2`. Exact stroke volume is `450/11`. The kit test uses the published `41 mL` and accepts the published `31.5` within `0.05`. A third check uses the same chapter review: cardiac output `3.7 L/min`, heart rate `90 beats/min`, and body surface area `1.7 m^2` give published stroke index `24 mL/m^2`. Exact arithmetic gives `3700/153`. The kit test accepts the published `24` within `0.2`. A fourth check uses McGee, *Quick Guide to Cardiopulmonary Care*, 5th edition: `SVI = SV/BSA`, with published normal range `33 to 47 mL/m^2/beat`, and the table form `SVI = CI/HR x 1000`. BD *Normal Hemodynamic Parameters* publishes the same `SVI = SV/BSA` identity and range `33-47`. Yale School of Medicine publishes `SVI = SV/BSA` and adult range `30-65`. Sramek, *Hemodynamic Management*, publishes `SI = SV / BSA` and range `35 to 65`. Am J Cardiovasc Dis and Deranged Physiology publish `SVI = CI/HR x 1000` and range `33-47`. UT Health San Antonio, *Left and Right Ventricular Systolic Function*, publishes stroke volume `46 mL` and body surface area `1.62 m^2`; the kit test checks the identity on those published inputs.

```
python3 -c "from tycluster.stroke_volume_index import stroke_volume_index; print(stroke_volume_index(95, '1.64'))"
```

## Systemic vascular resistance index calculator

`tycluster/systemic_vascular_resistance_index.py` computes systemic vascular resistance index `SVRI = 80 * (MAP - RAP) / CI`, the Wood-unit form `SVRI_wood = (MAP - RAP) / CI`, the indexed identity `SVRI = SVR * BSA`, and the recovered cardiac index `CI = 80 * (MAP - RAP) / SVRI`. Values use `fractions.Fraction`. Results are labelled `computed` and are at most `simulated` on the evidence ladder. This is classroom physiology arithmetic for published textbook mean-arterial-pressure, right-atrial-pressure, and cardiac-index examples, not a lab measurement, not medical advice, not personal or biometric data, and it does not design proteins, molecules, pathogens, or organisms.

Textbook check: NeoCardio Lab, *Physiology Definitions*. Published mean arterial pressure `30 mm Hg`, published right atrial pressure `5 mm Hg`, and published cardiac index `3.5 L/min/m^2` give published SVRI `(30 - 5) / 3.5 * 80 ~= 571 dyn s cm^-5 m^2` and published Wood units `~= 7`. Exact arithmetic gives `4000/7` dynes and `50/7` Wood units. The kit tests accept the published `571` within `0.5` and the published `7` within `0.2`. A second check uses the ICU Room / icupearls.org archive of 12 October 2007: published MAP `80 mm Hg`, CVP `10 mm Hg`, and CI `4.0 L/min/m^2` give published SVRI `(80 - 10) / 4 * 80 = 1400`. The kit test accepts that value exactly. A third check uses CalcEngines, *Systemic Vascular Resistance calculator*: published MAP `85 mm Hg`, CVP `6 mm Hg`, cardiac output `5.5 L/min`, and body surface area `1.9 m^2` give published cardiac index `2.89`, published SVR `1149`, and published SVRI `2183`, also `1149 * 1.9`. Exact cardiac index is `55/19`. Exact SVRI is `120080/55`. The kit tests accept the published `2.89` within `0.005`, the published `1149` within `0.1`, and the published `2183` within `0.3`. A fourth check uses BD *Normal Hemodynamic Parameters and Laboratory Values*, McGee *Quick Guide to Cardiopulmonary Care*, 5th edition, LiDCO *Normal Hemodynamic Parameters*, Deranged Physiology, and Am J Cardiovasc Dis: `SVRI = 80 * (MAP - RAP) / CI`, with published normal range `1970-2390`. Yale School of Medicine publishes `SVRI = [(MAP - CVP)(80)] / CI` and adult range `1500-2400`.

```
python3 -c "from tycluster.systemic_vascular_resistance_index import systemic_vascular_resistance_index; print(systemic_vascular_resistance_index(80, 4, 10))"
```

## Pulmonary vascular resistance index calculator

`tycluster/pulmonary_vascular_resistance_index.py` computes pulmonary vascular resistance index `PVRI = 80 * (mean PAP - PAWP) / CI`, the Wood-unit form `PVRI_wood = (mean PAP - PAWP) / CI`, the indexed identity `PVRI = PVR * BSA`, and the recovered cardiac index `CI = 80 * (mean PAP - PAWP) / PVRI`. Values use `fractions.Fraction`. Results are labelled `computed` and are at most `simulated` on the evidence ladder. This is classroom physiology arithmetic for published textbook mean-pulmonary-artery-pressure, wedge-pressure, and cardiac-index examples, not a lab measurement, not medical advice, not personal or biometric data, and it does not design proteins, molecules, pathogens, or organisms.

Textbook check: NeoCardio Lab, *Physiology Definitions*. Published mean pulmonary artery pressure `15 mm Hg`, published left atrial pressure `5 mm Hg`, and published cardiac index `3.5 L/min/m^2` give published PVRI `(15 - 5) / 3.5 * 80 ~= 229 dyn s cm^-5 m^2` and published Wood units `~= 2.9`. Exact arithmetic gives `1600/7` dynes and `20/7` Wood units. The kit tests accept the published `229` within `0.5` and the published `2.9` within `0.05`. A second check uses Calculator Academy, *Pulmonary Vascular Resistance calculator*: published mPAP `25 mm Hg`, PAWP `10 mm Hg`, and CI `2.5 L/min/m^2` give published PVRI `6` Wood units m^2, or `480` dynes. The same published result comes from cardiac output `5 L/min` and body surface area `2 m^2`, also `PVR 3 * BSA 2`. The kit tests accept those values exactly. A third check uses CalcEngines, *Pulmonary Vascular Resistance calculator*: published mPAP `32 mm Hg`, PAWP `10 mm Hg`, cardiac output `4.5 L/min`, and body surface area `1.9 m^2` give published PVR `4.89` Wood units and `391` dynes, and published PVRI `9.29` Wood units m^2 and `743` dynes m^2. Exact cardiac index is `45/19`. Exact PVRI is `6688/9` dynes. The kit tests accept the published `4.89` within `0.005`, the published `391` within `0.2`, the published `9.29` within `0.005`, and the published `743` within `0.2`. A fourth check uses BD *Normal Hemodynamic Parameters and Laboratory Values*, McGee *Quick Guide to Cardiopulmonary Care*, 5th edition, LiDCO *Normal Hemodynamic Parameters*, and Am J Cardiovasc Dis: `PVRI = 80 * (MPAP - PAOP) / CI`, with published normal range `255-285`. Deranged Physiology publishes `PVRI = 80 * (MPAP - PAWP) / CI`. Yale School of Medicine publishes `PVRI = [(PAP - PAOP)(80)] / CI` and adult range `250-400`. Cardiovascular Diagnosis and Therapy publishes `PVRI = (mPAP - PAWP) / CI` and `PVRI = PVR * BSA`.

```
python3 -c "from tycluster.pulmonary_vascular_resistance_index import pulmonary_vascular_resistance_index; print(pulmonary_vascular_resistance_index(25, '2.5', 10))"
```

## Left ventricular stroke work index calculator

`tycluster/left_ventricular_stroke_work_index.py` computes left ventricular stroke work index `LVSWI = SVI * (MAP - PAWP) * 0.0136`, left ventricular stroke work `LVSW = SV * (MAP - PAWP) * 0.0136`, the indexed identity `LVSWI = LVSW / BSA`, and the recovered stroke volume index `SVI = LVSWI / ((MAP - PAWP) * 0.0136)`. Values use `fractions.Fraction`. Results are labelled `computed` and are at most `simulated` on the evidence ladder. This is classroom physiology arithmetic for published textbook stroke-volume-index, mean-arterial-pressure, and wedge-pressure examples, not a lab measurement, not medical advice, not personal or biometric data, and it does not design proteins, molecules, pathogens, or organisms.

Textbook check: NMI Labs, *Left ventricular stroke work index*. Published stroke volume index `39.29 mL/m^2`, published mean arterial pressure `80 mm Hg`, and published pulmonary capillary wedge pressure `12 mm Hg` give published LVSWI `36.3 g.m/m2/beat`. Exact arithmetic gives `1135481/31250`. The kit test accepts the published `36.3` within `0.05`. The calculator uses those published SVI, MAP, and PCWP values. It does not take height or weight. A second check uses Jentzer, Wiley, and Anavekar, *Echocardiographic left ventricular stroke work index*, PLOS ONE, educational sample that the sheet states is not from a specific patient: published MAP `106.66666666666667 mm Hg`, published SVI `39.56030035580191 mL/m^2`, and published LVEDP `11.1 mm Hg` give published LVSWI `51.41678610777144` and published LVSW `117.59468877604637`. The kit tests accept those published values within `1e-12`. A third check uses BD *Normal Hemodynamic Parameters and Laboratory Values*, McGee *Quick Guide to Cardiopulmonary Care*, 5th edition, LiDCO *Normal Hemodynamic Parameters*, Deranged Physiology, Edwards HemoSphere calculated-parameter equations, and McGraw Hill *Critical Care*, Chapter 114: `LVSWI = SVI * (MAP - PAWP) * 0.0136`, with published normal range `50-62`. Yale School of Medicine publishes the equivalent form `LVSWI = [1.36 (MAP - PAOP) (SVI)] / 100` and adult range `45-60`. Civetta, Taylor, and Kirby, *Critical Care*, 4th edition, Chapter 18, publishes `LVSWI = SVI * (MAP - PAOP) * 0.0136` and range `43-61`. LiDCO also publishes `LVSW = SV * (MAP - PAWP) * 0.0136`.

```
python3 -c "from tycluster.left_ventricular_stroke_work_index import left_ventricular_stroke_work_index; print(left_ventricular_stroke_work_index('39.29', 80, 12))"
```

## Local wish planner

`tycluster/planner.py` turns a wish into 1-6 small goals with acceptance criteria and keeps the wish text exactly. If no model is available, it falls back to the rule-based splitter in `scheduler.py`. Using a model on tysbox still waits for Ty.

## ClawStage automated scientists

`tycluster/clawstage_scientists.py` maps the science-specialty extras and GPT4All extras, as this repo represents them, onto scientist roles. `Scheduler.next_scientist_step()` walks the software-only loop: pick the next mock, research established science, implement, test against published reference values, independent cross-check, then open a PR. Each cycle first runs `tycluster.resilience.check_resilience`. Drift asks for a small software-only fix PR. Default `run` / `assign_next` behavior is unchanged. A mock stays labeled mock and real in potential until cited tests pass. Nothing is marked proven. See `docs/CLAWSTAGE_AUTOMATED_SCIENTISTS.md`.

