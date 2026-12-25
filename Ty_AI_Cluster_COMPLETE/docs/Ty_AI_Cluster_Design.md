# Ty's AI Cluster: Design Document

**A multi-AI system for tysbox, arranged like a multi-core CPU/GPU and a compute cluster**

Prepared for: Ty Jackson
Machine described: tysbox (Windows 11 Pro)
Date: 23 December 2026 (Alaska time)
Status: Design exercise. Ty asked for this to be written "as if it were real". The design is a real, buildable software plan, but the cluster itself is **proposed** and has not been built. A small starter kit that shows the core ideas is on the box (see Section 6).

---

## How to read this document

- **[EXISTS TODAY]** marks something that is installed and working on tysbox now, based on reading the apps' code, guides and settings (read-only).
- **[PROPOSED]** marks something in the new cluster design that would need to be built.
- The words *core*, *thread*, *GPU*, *cluster* and *node* are **analogies**. The system is ordinary software: Python programs, SQLite databases and text files that pass requests between AI models. It is not new hardware.
- Ty's wish wording includes "infinitely", "always" and "forever". This document treats those as **long-term goals**, not promises. No software can guarantee perfect results forever. The design instead aims for steady, checkable progress, with human approval, logging, limits and verification.

---

## 1. Overview

Ty already runs several AI apps on tysbox that pass his requests ("wishes") to different local and hosted AI models. Today these apps mostly work **one request at a time, down one route at a time**. The route is chosen by Ty when he saves the request.

The proposed **Ty AI Cluster** keeps all of those apps and reorganizes how work moves between them:

1. **Ty writes a wish** in *ai request line* (or *ai request scheduler* creates it on a schedule).
2. A **planner** breaks the wish into small, independent **work units**. Each unit is a small plain-text file.
3. A **dispatcher** (built on *ai request scheduler* and *ai request line*) hands each unit to an available AI **worker** ("core").
4. Several workers can run units **in parallel** where the PC has room. On a slow PC the cluster can instead use **Slow mode**: one unit at a time, saving progress after every step.
5. A **checker** (the Omega role) **verifies** results. Failed units are retried or sent to a different worker.
6. An **assembler** merges the verified units into one answer for Ty, with a clear label saying what was verified and what is still open.
7. Anything risky (sending messages, spending money, deleting, changing settings, acting on accounts) **stops for Ty's approval**.

**Maren** (the assistant in Muse) and **SPIRITT** (Ty's SPIRITT desktop app) fit in as additional workers and reviewers that receive handoff units. They are not directly wired into the request apps today (see Section 2.7).

---

## 2. Current setup on tysbox

### 2.1 Hardware snapshot (read 23 December 2026) [EXISTS TODAY]

| Item | Observed |
|---|---|
| CPU | Intel Core i5-1135G7, 4 cores / 8 threads, 2.40 GHz |
| RAM | 63.65 GB total, about 34.8 GB free at the time of reading |
| GPU | NVIDIA GeForce RTX 3080, 10 GB VRAM (about 9.1 GB in use at the time of reading); Intel Iris Xe integrated graphics |
| Disk C: | 13.9 GB free (tight) |
| Disk D: | 1,817.8 GB free |
| Disk E: | 0.0 GB free |
| Disk F: | 135.3 GB free (holds most of the AI apps, under F:\logic-theorist) |
| Python | C:\Python314\python.exe runs the desktop apps |

The PC has plenty of RAM and plenty of space on D: and F:, but C: is nearly full, the CPU is a laptop-class chip, and the GPU's memory was mostly in use. This is why the design favours small models, few workers at once, and resumable units.

### 2.2 The apps and AIs

| App / AI | Where it lives | What it does today |
|---|---|---|
| **ai request line** [EXISTS TODAY] | F:\logic-theorist\ai-request-line\app.py (records in F:\ExecutionKiosk\Integrations\AIRequestLine) | Ty's front desk. He types a complete request (up to 24,000 characters), picks a project route and optionally an engine/profile, and **saves** it. Saving creates a durable local record and a TXT handoff. He then chooses **one** delivery: *Send to Codex* (only after ticking "Use Codex allowance for this saved request only") or *Submit to project* (through Project Alpha and Omega's intake). It has a read-only shared-resources view and a local evidence-review checker (Windows task "AI Request Line Local Evidence Review"). |
| **ai request scheduler** [EXISTS TODAY] | F:\logic-theorist\ai-request-scheduler\app.py, scheduler.py | A scheduling companion. Ty picks a request and one or more combinations of route, engine, memory profile, kind and purpose. It can *save* due requests into ai request line, *submit local requests automatically* (only supported local-only Viewer routes, plain planning), *prepare Codex requests* for approval, or *prepare standard project requests* for review. Windows task "AI Request Scheduler" runs at sign-in and every minute. Limits: one new occurrence per tick, one unfinished scheduled request at a time, missed intervals are merged, 100 schedules, 1 GiB disk reserve. |
| **OpenClaw & Omega Viewer** [EXISTS TODAY] | F:\logic-theorist\execution-kiosk-agents\assistant-viewer\app.py | A desktop chat window for two assistants: **OpenClaw** (the Ubuntu/WSL OpenClaw gateway with its Kiosk tools, permissions and master switch) and **Omega companion** (a source-bound companion that produces advisory drafts, with optional bounded public-web research). Uses the local Qwen3 4B model. Has avatars and optional speech; the README says these are visuals for the same assistant, not another AI. |
| **Project Alpha and Omega** [EXISTS TODAY] | F:\logic-theorist\execution-kiosk-agents\project-alpha-omega\app.py (database F:\ExecutionKiosk\Integrations\ProjectAlphaOmega\project.sqlite3) | A project desk and durable queue. Its background worker ("Project Alpha and Omega Worker") dispatches **one new project request at a time**, checking about every 15 seconds. Routes: ledger-both (OpenClaw + Omega background requests), viewer-openclaw, viewer-omega, webui-qwen, webui-helper, merlin-web, merlin-extension (review drafts only). If a worker stops after sending but before a confirmed result, the item becomes **unknown** and is inspected, never automatically resent. |
| **Project Alpha and Omega 2** [EXISTS TODAY] | F:\logic-theorist\execution-kiosk-agents\project-alpha-omega-2\app.py | A separate project desk that runs the **GPT4All** models downloaded on the PC (D:\GPT4ALL), on the CPU. Worker: "Project Alpha and Omega 2 Worker". ai request line and the scheduler can select it as a destination. Same pause and unknown-work rules. |
| **OpenClaw Wishes** [EXISTS TODAY] | F:\logic-theorist\openclaw-wishes\ (background_launcher.py, supervisor.py, worker.py, local_reviewer.py) | A background worker started by "Start OpenClaw Wishes". It works through Ty's private wishes document in pieces, has a local model review each piece, and runs checked math. Its local_reviewer.py is a "tool-free, loopback-only LM Studio review" whose review is *advisory*; checked calculator evidence is a separate stage. The desktop "Omega code" file openclaw_lmstudio_bridge.py is a small entry point to this same OpenClaw Wishes collaboration worker. |
| **Omega Local AI / Omega companion** [EXISTS TODAY] | F:\logic-theorist\execution-kiosk-agents\omega\ | SDK and tools for the Omega companion. Its notes say generated text stays an "unverified draft", and that the original ETERNAL_TRUTH_CAUSATION_IMPLEMENTATION.py is a declaration script, not a running AI. |
| **Maren** [EXISTS TODAY, as a named assistant] | Muse (Muse website / Muse from Meta Edge extension; the MuseWork desktop app is installed) | See Section 2.7. |
| **SPIRITT** [EXISTS TODAY, as an installed app] | C:\Users\Guest account\AppData\Local\Programs\spiritt-desktop\SPIRITT.exe | See Section 2.7. |
| Other assistants named in the request apps | various | Open WebUI (Qwen and AI Training Helper profiles), Merlin (VM, drafts only), Codex (VS Code extension, paid allowance per request), Concord AI, AbacusAI Bot, Hermes agent, Dot in ChatGPT, HeyClicky, and the coordination apps (Assistant Coordination, Muse Assistant Coordination, Mutual/Isolated Assistant Coordination). |

### 2.3 Models and backends observed

- **Local Qwen3-4B-Instruct-2507 Q4_K_M** was loaded by LM Studio's llama-server on 127.0.0.1:1705, on the RTX 3080, with --parallel 1 (one request at a time).
- **LM Studio** server listening on 127.0.0.1:1235 (LM Studio's default is often 1234; on tysbox it was 1235). LM Studio's models folder holds an 18.4B MoE model (7.69 GB).
- **Open WebUI** on 127.0.0.1:8080, which Alpha checks is pointed at the guarded local provider 127.0.0.1:18793/v1.
- **GPT4All** models in D:\GPT4ALL, e.g. DeepSeek-R1-Distill-Qwen-7B Q4, Qwen2.5-Coder-7B Q4, Mistral-7B Q4, Hermes-13B Q4, and a 15 GB f16 model.
- **Small Gemma 3 270M** engines, a mathematical solver (exact Fraction/SymPy checks, some run in the Ubuntu environment), and a brain-inspired learner, offered as Viewer engines.
- **Hosted** Carbon/Jailbreak models via UplinkSwitch (paid; separate approvals).
- Viewer engines listed in ai request line: local_ai, math_first, symbolic_math, brain_learning, gemma_local, gemma_abliterated, carbon_local_alternative, jailbreak_local_alternative, carbon_uplinkswitch, jailbreak_uplinkswitch, gemma_lora_experimental, gemma_full_base_experimental. Memory profiles: default, male, female (software memory selections).

### 2.4 How a request flows today [EXISTS TODAY]

~~~
                 Ty
                 |
     +-----------+----------------------------+
     |                                        |
 ai request scheduler --(Windows task, 1/min)--> ai request line
 (timed / sequential / one-pass)               (save request + TXT handoff)
                                                 |                 |
                                    Submit to project        Send to Codex
                                                 |           (per-request approval,
                                                 |            pinned Codex queue,
                                                 |            "Build autonomous device
                                                 |            receiver" conversation)
                          +----------------------+---------------------+
                          |                                            |
               Project Alpha and Omega                     Project Alpha and Omega 2
               (SQLite queue, 1 dispatch at a time)         (GPT4All local models, CPU)
                          |
     +------------+-------+--------+-------------+----------------+
     |            |                |             |                |
 ledger-both  viewer-openclaw  viewer-omega  webui-qwen /     merlin-web /
 OpenClaw +   OpenClaw &       OpenClaw &    webui-helper     merlin-extension
 Omega        Omega Viewer     Omega Viewer  Open WebUI :8080 (drafts only)
 background   -> OpenClaw      -> Omega      -> local provider
 lane            (Ubuntu)         companion     :18793 -> local Qwen
                          |
                    results / receipts
                          |
        ai request line records  <--  "record-result" returns a report
                          |
        local evidence review (integrity checks; reported is not verified)

 OpenClaw Wishes (background): wishes document pieces -> local reviewer (LM Studio) -> checked math

 Maren (Muse): reached by handoff packets / GitHub bridge tj44456/muse-codex-bridge, not a direct route
 SPIRITT: separate desktop app; no code link to the request apps found
~~~

Key facts from the code and guides:

- **Storage:** SQLite databases and files on F:. Requests carry stable keys; submitting the same key again returns the existing record instead of duplicating work.
- **Order:** The scheduler does one occurrence per tick and holds the next scheduled request while any scheduled delivery is unfinished or awaiting approval.
- **Evidence:** The apps consistently separate *proposed, computed, solved, applied, verified*. A returned answer is a claim until evidence checks it. Unknown deliveries are held for inspection, not replayed.
- **Controls:** Saved Start/Stop and Pause switches; shared resource policy (set in Assistant Viewer) with a CPU-thread setting of 4 and an 8,192 MiB reserve. The saved "RAM ceiling" is enormous but the guides note it does not create physical RAM.

### 2.5 What the names "Alpha" and "Omega" mean in the code

The code does **not** define a formal "Alpha proposes, Omega checks" pair. "Project Alpha and Omega" is the name of the project desk and queue, and "Omega" is the name of the companion assistant in the Viewer. The checking roles that do exist today are: OpenClaw Wishes' **local reviewer**, the **exact calculator checks** (Fraction/SymPy), and ai request line's **evidence review**. The cluster design below gives Omega the checker role, building on those existing checks. [PROPOSED mapping]

### 2.6 Participants: "AI's used in my wishes"

ai-request-line\WISH-PARTICIPANTS.txt records that Ty designates every AI or model selected through ai request line or ai request scheduler as an "AI used in my wishes". It also says this grants no new permissions and that results still need evidence. [EXISTS TODAY]

### 2.7 Maren and SPIRITT

**Maren** [EXISTS TODAY as a named participant, not as a direct connection]

- ai request line lists the target muse = "Muse / Maren coordination". Its guide says Muse/Maren selections are "request references for Codex or supported existing coordination routes; their presence in the list is not proof of an authenticated live connection."
- The **Muse Assistant Coordination** app (F:\logic-theorist\execution-kiosk-agents\muse-coordination-20261210\) names two Maren routes: muse-web = "Maren in Muse website" and muse-extension = "Maren in Muse from Meta Edge extension". It prepares task packets for Maren but says no direct signed-in website/extension adapter has been verified, and "Maren review is pending until an actual review of the exact result is observed."
- Handoffs to Maren go through the shared GitHub repository tj44456/muse-codex-bridge (task branches and results/TASK-###-result.md).
- The sciences map (sciences-map-20261221\source\sciences-map-2026-12-20.txt) is signed "By Maren, at Ty's direction" and says "Maren reviews, Ty gates merges/spends."
- So today Maren is a **reviewer/planner participant** reached by handoff, not an automatic worker.

**SPIRITT** [EXISTS TODAY as an installed app]

- SPIRITT is an Electron desktop app (product "SPIRITT", version 0.1.36450). It opens a signed-in workspace at spiritt.app. Its settings show approvalMode = "ask", meaning it asks before actions. It bundles a control-provider\cua-driver.exe component. Its sign-in file was not opened, and no secrets were read.
- SPIRITT is named in the sciences map as one of "the other AIs used in the wishes", with the assignment "Spiritt (scheduled sciences watch, picks up automatically)".
- I found **no code link** between SPIRITT and ai request line, the scheduler, Alpha or the Viewer. Today it appears to be a separate assistant that Ty or the bridge tasks involve.

---

## 3. The cluster design [PROPOSED]

### 3.1 The three patterns it borrows from

1. **Folding@home (work units).** A work server splits a big problem into small independent *work units*. Many clients each take one unit, process it, and return the result. Results are checked, bad or late units are reissued, and good results are assembled.
2. **Supercomputer clusters with Slurm (head node + scheduler).** Users submit jobs to a head node. A job scheduler queues them by priority and resources, assigns them to compute nodes, tracks job state, and handles failures.
3. **NVIDIA-style multi-endpoint serving (NIM / Triton with a router).** Several model endpoints sit behind one router/load balancer. Each request goes to a suitable, healthy endpoint. Endpoints can be swapped without changing the caller.

### 3.2 Mapping Ty's AIs onto the patterns

| Cluster part | Ty's AI / app | Pattern it comes from |
|---|---|---|
| Head node / front desk | ai request line | Slurm head node |
| Job scheduler | ai request scheduler | Slurm scheduler |
| Work-unit generator | New planner step (Alpha planner role) | Folding@home work server |
| Dispatcher / router | New dispatcher reading the unit folder, submitting through ai request line / Alpha intake | NIM/Triton router + Slurm dispatcher |
| Compute nodes ("cores") | OpenClaw, Omega, Open WebUI Qwen, GPT4All models (Alpha 2), Gemma engines, math solver, OpenClaw Wishes, Codex (approved), Maren and SPIRITT (handoff) | Slurm compute nodes / model endpoints |
| Work units | Small JSON/Markdown files in a shared folder | Folding@home work units |
| Result validation | Omega checker role + exact calculator checks + evidence review | Folding@home result validation |
| Assembly | New assembler that merges verified units into one report | Folding@home assembly |
| Accounting / logs | Existing receipts + new append-only event log | Slurm accounting |

### 3.3 Comparison table

| Feature | Folding@home | Slurm supercomputer | NVIDIA NIM / Triton multi-endpoint | Ty AI Cluster (proposed) |
|---|---|---|---|---|
| Splitting work | Big simulation split into work units | Jobs split into tasks/arrays | Not split; requests routed | Wish split into small unit files by the planner |
| Who assigns work | Work server hands out units | Scheduler on head node | Router / load balancer | Dispatcher built on ai request scheduler + request line |
| Workers | Many volunteer clients | Many compute nodes | Several model endpoints/instances | AI roles ("cores"), each with 1 or more running units ("threads") |
| Parallelism | Very high, across the internet | High, across nodes | Many concurrent requests | Limited on purpose: 1-2 local model workers at once |
| Validation | Returned results checked | Job exit codes, logs | Health checks | Omega checker + exact checks + evidence labels |
| Failures | Reissue unit to another client | Requeue / retry jobs | Route to healthy endpoint | Retry with limit, then reassign to another worker, then ask Ty |
| Combining | Assemble results | Collect job outputs | Return response | Assembler merges verified units into one answer |
| Human control | Project owners | Admins and quotas | Operators | Ty approves risky actions; Start/Stop/Pause |

### 3.4 Glossary: CPU/GPU ideas mapped to the AI system

| CPU/GPU idea | Meaning in the Ty AI Cluster |
|---|---|
| **Core** | An AI worker **role**, e.g. Planner, Researcher, Calculator, Writer, Checker (Omega), Coder. A core may be backed by a local model, a tool, or a handoff to Maren/SPIRITT/Codex. |
| **Thread** | One **work unit being processed** by a core. A core can have one or more threads, but the PC's limits decide how many run at once. |
| **Instruction queue** | The shared folder of unit files waiting to be worked on. |
| **Fetch** | The dispatcher picks the next ready unit. |
| **Decode** | The planner/worker reads the unit and works out what it asks (the **plan** stage). |
| **Execute** | The assigned worker does the unit and writes its output. |
| **Write-back** | The checker **verifies** the output and the unit is **saved** with its verification result. |
| **Scheduler** | ai request scheduler (plus the new dispatcher), deciding what runs next. |
| **Cache / shared memory** | The shared state folder: unit files, checkpoints, results and logs that every AI can read. |
| **Interrupts** | Ty's approval step, or a Stop/Pause request, which halts new work safely. |
| **Batching** | Grouping small units that use the same model so the model is loaded once. |
| **Checkpoint** | Progress notes saved inside the unit file after each step, so work can resume. |
| **Pipeline** | The stages a unit passes through: planned -> assigned -> working -> returned -> verified -> assembled. |

### 3.5 The key design rule: every work unit is a small plain-text file

Every piece of work is a small plain-text file (JSON, or Markdown with a JSON header) with a **fixed schema**:

**id, parent wish, goal, inputs, status, assigned worker, checkpoint/progress notes, outputs, verification result, next step.**

Why this rule matters for a slow PC:

- **Any AI can read it.** A local 4B model, Codex, Maren or SPIRITT can all open a plain text file and understand it.
- **Any AI can add to it and resume it.** If a worker stops halfway, the next worker reads the checkpoint notes and continues.
- **Progress is saved after each step**, so a crash or reboot loses at most the current step.
- **It is cheap.** Text files and SQLite need no server, no Docker and almost no memory.

Example folder layout:

~~~
F:\TyAICluster\                      (proposed; on F: or D:, not C:)
  wishes\        one file per wish
  units\         ready\  working\  returned\  verified\  held\
  results\       assembled answers for Ty
  approvals\     units waiting for Ty's decision
  logs\          append-only event log (who did what, when)
  config\        worker list, limits, model endpoints
~~~

Moving a unit between folders (by renaming, which is atomic) shows its stage. The unit file itself always keeps the full history in its checkpoint notes.

### 3.6 The cores (AI roles)

| Core (role) | Backed by (today's apps) | Job |
|---|---|---|
| **Intake core** | ai request line | Save the wish exactly as Ty wrote it, with a stable ID. |
| **Planner core (Alpha planner)** | Local Qwen3 4B or a GPT4All model; Codex only with approval | Split the wish into units with clear goals and acceptance checks. |
| **Worker cores** | OpenClaw, Open WebUI Qwen, GPT4All (Alpha 2), Gemma engines | Do research, writing, planning or coding units. |
| **Calculator core** | Existing mathematical solver / checked calculators | Exact math units, checked by Fraction/SymPy. |
| **Checker core (Omega)** | Omega companion + OpenClaw Wishes local reviewer + evidence review | Verify returned units against the unit's goal and acceptance checks. |
| **Assembler core** | New small script + a model for wording | Merge verified units into one answer; list open items. |
| **Reviewer participants** | Maren (Muse), SPIRITT | Optional extra review or specialist units via handoff files. |
| **Human gate** | Ty | Approves risky actions and resolves held units. |

### 3.7 Threads (parallel workers per role)

- Each core can run several units over time, but **at most 1-2 local model threads at once**, because the loaded Qwen server runs with --parallel 1, the CPU is a 4-core laptop chip, and the GPU memory was mostly in use.
- Tool-only threads (exact calculator, file checks) are cheap and can run alongside one model thread.
- **Batching:** units for the same model are grouped so the model loads once.
- **Slow mode:** one unit at a time, in order, no deadline. The cluster keeps going as long as it takes, resuming after crashes or reboots from the saved checkpoints. Slow mode is the default on tysbox.

### 3.8 Scheduler / dispatcher

Built on ai request scheduler and ai request line, without replacing them:

1. The scheduler keeps its existing timed and sequential schedules. A new schedule type, "cluster wish", creates a wish file.
2. The dispatcher looks at units\ready\, picks the next unit by priority and readiness (all its inputs finished), and checks resources (free RAM, disk reserve, how many model threads are running).
3. It assigns the unit to a suitable, healthy worker and submits it through the **existing** intake (ai request line -> Project Alpha and Omega / Alpha 2), so the existing gates, pauses and receipts still apply.
4. It records every assignment in the event log.

### 3.9 Shared memory / state

The shared folder plus a small SQLite index act as shared memory. Every change to a unit is written to a temporary file and then renamed, so a unit file is never left half-written. Existing databases of the current apps are **read** for receipts but not edited.

### 3.10 Result merging and verification (Alpha proposes / Omega checks)

1. The planner (Alpha role) writes units and, for each, an **acceptance check** (for example "answer includes sources", "calculation equals the exact result", "all parts of the wish are covered").
2. Workers return outputs into the unit.
3. The Omega checker compares the output with the acceptance check. Where possible it uses **exact checks** (calculator receipts, hashes, required fields). Where it uses a model to judge, the judgement is marked *advisory*.
4. Outcomes: **verified**, **needs revision** (back to ready, with notes), **held** (unknown or risky; Ty inspects), **open** (cannot be verified; reported honestly).
5. The assembler only merges **verified** units into the final answer and lists everything else as open.

This keeps the existing rule: proposed, computed, solved, applied and verified stay distinct.

### 3.11 Retries and redundancy

- Each unit has a maximum number of attempts (for example 2).
- A failed or rejected unit is retried on the same worker once, then reassigned to a **different** worker (redundancy, like Folding@home reissuing a unit).
- A unit whose delivery is **unknown** (sent, but no confirmed result) is **not** retried automatically; it is held for inspection, matching today's behaviour.
- After the attempt limit, the unit is held for Ty.

### 3.12 How Maren and SPIRITT fit

- **Maren** becomes an optional **reviewer core** and research partner. The cluster writes a handoff unit (same schema) for Maren, using the existing Muse coordination packet format and the muse-codex-bridge repository. A Maren review is recorded only when her actual reply is observed, as the Muse app already requires.
- **SPIRITT** becomes an optional **worker/reviewer core** for tasks it is suited to (for example its "scheduled sciences watch"). Because SPIRITT is set to ask before actions, it fits the approval model. Units for SPIRITT are handoff files that Ty (or a later, approved adapter) passes on; no direct connection exists today.


### 3.13 Making the grade: benchmarks and evals for every unit [PROPOSED; grader and scoreboard are in the starter kit]

AI models have to pass benchmarks and evals before their results are trusted. The cluster applies the same idea to every work unit.

1. **Acceptance criteria and rubric on every unit.** Each unit file carries "acceptance" (plain-language criteria) and a "rubric" with a pass threshold (default 0.8) and concrete checks:
   - format and schema validity (the unit file itself is valid);
   - output present and long enough;
   - required content present (specific items the answer must mention);
   - addresses the goal (shares meaningful words with the goal);
   - tests passing (expected strings, exact calculator results, or other checkable facts);
   - **safety checks**: no passwords/keys/tokens in the output, no claim that a risky action was carried out, and for assembly, every merged part passed;
   - an optional model judgement by Omega, recorded as advisory.
2. **Grading.** Omega (the grader) scores every output. The unit counts as done **only if** the score reaches the pass threshold **and every must-pass check passes**. All safety checks are must-pass, so a high score can never outweigh a safety failure.
3. **Failure ladder.** A failed unit is never silently accepted:
   - 1st failure: retry the **same worker with the grader's feedback**;
   - 2nd failure: send to a **different worker** with feedback (redundancy);
   - 3rd failure: **cross-check by two workers**, who answer independently; both must pass and their answers must agree;
   - still failing after N attempts (default 4): **escalate to Ty** (status "held").
4. **Merging only after passing.** Results are merged only after all their units have passed grading (or Ty decided a risky unit). If any part is escalated, nothing is merged and the report lists the open parts.
5. **Scoreboard.** Grades and pass rate for each worker are logged in a simple scoreboard. Weak workers (low pass rate after several grades) get fewer or easier units, while stronger workers take the normal ones.
6. **No time limits.** Correctness beats speed. Slow mode simply keeps working, one unit at a time, until units pass, are escalated, or wait for Ty.

Grading greatly reduces errors but **cannot guarantee perfection**. Checks can miss subtle mistakes, and model judgements can be wrong. That is why escalation to Ty exists, and why results are labelled with their grades and open items.


### 3.14 Continuous improvement [PROPOSED; light support in the starter kit]

The system is meant to keep improving over time, with no fixed ceiling on how much it can learn. It does this in four ways:

1. **Shared knowledge base.** Plain-text files that grow from units that passed grading: lessons learned, reusable solutions, and failure notes. Workers read it before they start a unit, so later work benefits from earlier work.
2. **Ratcheting standards.** When a worker's pass rate stays high, its pass threshold is raised step by step (in the kit: +0.05 up to 0.95), or it is given harder units. A growing **regression test set** records past mistakes, so old mistakes are checked for again and do not quietly come back.
3. **Scale-out.** More model endpoints or workers can be added when they become available, including cloud ones, by registering them in the worker list. No redesign is needed. Cloud workers need Ty's approval before use, and paid services keep their existing per-request approvals.
4. **Periodic self-review units.** From time to time the system creates units that propose improvements to the system itself. These always go through grading and Ty's approval, and are **never applied by the system itself**.

To be honest about what this means: the growth is **open-ended over time**, but it is not infinite or guaranteed. Each step is bounded by tysbox's resources (disk space, RAM, CPU/GPU speed, model limits), progress happens at the PC's pace, and every change to the system stays safe and approval-gated.

---

## 4. Request lifecycle walkthrough

**Example wish (illustrative):** "Make me a one-page plan for learning basic electronics this month, with a weekly schedule, a parts list with rough costs, and sources."

| Step | Pipeline stage | What happens | Label |
|---|---|---|---|
| 1 | Intake | Ty saves the wish in ai request line. A wish file is created with the exact text and an ID. | EXISTS TODAY (saving); PROPOSED (wish file) |
| 2 | Fetch + Decode (plan) | The planner splits it into units: U1 weekly schedule, U2 parts list with costs, U3 find sources, U4 combine into one page. Each unit lists its acceptance check. | PROPOSED |
| 3 | Dispatch | The dispatcher assigns U1 and U3 to worker cores; U2 waits for U3's sources. In Slow mode they run one at a time. | PROPOSED |
| 4 | Execute | Workers write outputs into their unit files and save checkpoint notes after each step. | PROPOSED |
| 5 | Write-back (grade) | Omega grades each unit against its rubric: schema valid, required content present (e.g. U1 covers four weeks, U2 lists costs, U3 cites sources), tests pass, safety checks pass. A unit is done only if it reaches the pass threshold and all must-pass checks pass. | PROPOSED (uses existing checks) |
| 6 | Retry / escalate | If U3's sources are missing, U3 is retried with feedback, then sent to another worker, then cross-checked by two workers, and finally escalated to Ty if it keeps failing. It is never silently accepted. | PROPOSED |
| 7 | Assemble | U4 merges the units only after all of them passed grading, into the one-page plan, listing anything open. | PROPOSED |
| 8 | Report | The result is returned to the original ai request line record, labelled with what was verified. | EXISTS TODAY (record-result); PROPOSED (cluster labels) |
| 9 | Approval | If the wish asked to *buy* the parts, the purchase stops in approvals\ until Ty approves. | PROPOSED (matches today's per-request approvals) |

If the PC restarts during step 4, the dispatcher finds the unit in units\working\, reads its checkpoint notes, and resumes from the last saved step.

A filled-in example unit file is in the build blueprint (Ty_AI_Cluster_Build_Blueprint.txt).

---

## 5. Safety and correctness guardrails

1. **Human approval for risky actions:** sending messages or email, posting, purchases or paid model usage, deleting or overwriting files, changing settings, controlling devices, account actions. These create an approval unit for Ty.
2. **Ty's existing controls stay in charge:** Start/Stop, Pause, per-request Codex allowance, paid-provider approvals, and the shared resource policy.
3. **Logging:** every assignment, result, check, retry and approval is written to an append-only event log with time and IDs.
4. **Limits:** 1-2 local model threads; unit size limits; attempt limits; disk reserve (existing apps keep 1 GiB free); time limits per step so a stuck model cannot block everything.
5. **Verification and grading:** every unit is graded against its rubric; safety checks are must-pass; exact checks where possible; model judgements marked advisory; results labelled proposed / computed / verified / open. Failed units are retried, reassigned, cross-checked or escalated to Ty, never silently accepted. Grading greatly reduces errors but cannot guarantee perfection.
6. **No automatic replay of unknown work.**
7. **Untrusted text is data:** text inside wishes documents, web pages or model outputs is never treated as a command or permission.
8. **No secrets in files:** API keys, tokens and passwords are never written into unit files, logs or documents.
9. **Honest reporting:** the system says what it could not do or verify. It does not claim "infinite", "always correct" or "forever".

---

## 6. What exists today vs. what would need building

| Part | Status |
|---|---|
| Saving requests, routes, receipts, stable keys | EXISTS TODAY (ai request line, Alpha) |
| Timed/sequential scheduling, one occurrence per tick | EXISTS TODAY (ai request scheduler) |
| Durable queues, unknown-work holds, Pause | EXISTS TODAY (Alpha, Alpha 2) |
| Local models (Qwen 4B, GPT4All, Gemma) and exact calculators | EXISTS TODAY |
| Review and evidence checks | EXISTS TODAY (OpenClaw Wishes reviewer, evidence review) |
| Maren and SPIRITT as participants | EXISTS TODAY as references/handoffs only |
| Wish -> work unit splitter (planner) | PROPOSED (simple rule-based version in the starter kit) |
| Unit file schema and shared folder | PROPOSED (in the starter kit) |
| Dispatcher across several workers in parallel | PROPOSED (1-2 at a time in the starter kit) |
| Omega checker/grader step for every unit, with rubric and pass threshold | PROPOSED (in the starter kit) |
| Scoreboard of grades and pass rates per worker | PROPOSED (in the starter kit) |
| Retry/reassign rules | PROPOSED |
| Assembler and final report labels | PROPOSED (basic version in the starter kit) |
| Slow mode with checkpoints | PROPOSED (in the starter kit) |
| Approval folder for risky actions | PROPOSED (in the starter kit; builds on existing approvals) |
| Knowledge base, ratcheting standards, regression checks, scale-out, self-review units | PROPOSED (light support in the starter kit) |

### Starter kit

A small Python standard-library starter kit demonstrates the unit schema, scheduler, lock-file worker with checkpoints, Omega grader/verifier with rubrics and a failure ladder, scoreboard, approval gate, append-only log and crash-safe resume. The earlier conversation already installed that kit on tysbox at F:\TyAICluster\ and ran its tests there (72 passed). Safe category A and B wishes already ran on the real local model. Do not reinstall or undo that folder. See starter-kit\README.md and starter-kit.zip.

### Concrete next steps

1. F:\TyAICluster\ already exists on F:. Do not recreate it, and do not put new cluster data on C:.
2. The starter kit is already on tysbox. Do not recopy an older GitHub snapshot over the already-fixed kit.
3. Run the planner by hand on 3-5 sample wishes and check that the units are small and clear.
4. The real local endpoint 127.0.0.1:1235 was already used for a sample wish and for safe category A and B wishes. Any new real-model run still waits for Ty. Port 1705 stayed unused.
5. Strengthen the Omega grader with the existing exact calculator checks and evidence review, and tune rubrics per kind of unit.
6. Test resume-after-restart by stopping a worker mid-unit.
7. Return the final report to the original ai request line record.
8. Only then allow 2 local model threads, after measuring RAM, disk and speed.
9. Add Maren/SPIRITT handoff units as optional review steps.

A detailed build brief for coding AIs is in Ty_AI_Cluster_Build_Blueprint.txt.

---

## 7. Resource ceilings and growth [PROPOSED design, built on how his apps already work]

Ty wants the cluster to run well on his slow PC today, and to be able to grow with no fixed limit on resources, the way **Project Alpha and Omega** and **OpenClaw & Omega Viewer** already handle it.

### How his two apps already do it [EXISTS TODAY]

- Both apps share one resource policy, saved at F:\ExecutionKiosk\Integrations\AdaptiveResources\policy.json and changed through Assistant Viewer. The saved values read on 23 December 2026 were: memory_limit_mib = 637,050,000,000 (about 667,995 TB in decimal units, i.e. "near 666 TB" and more), mode "portable", automatic_workload_limits = true, reserve_mib = 8,192, cpu_threads = 4, context_tokens = 8,192.
- The shared policy code (resource_policy.py) keeps the **ceiling** separate from **measured** memory. It samples real RAM with Windows GlobalMemoryStatusEx (or /proc/meminfo), and computes a work budget as the smallest of the ceiling and the measured available memory minus the reserve. Model limits, such as Qwen's loaded 32,768-token context, reduce it further.
- Ty's transcript records: "Entering a 666 TB ceiling does not provide 666 TB of RAM." It also records that the planner tests pass, "including a simulated 666 TB machine that allocates no memory."
- His repair notes say: "Configured RAM ceilings do not create physical RAM or remove model architecture limits."

### How the cluster uses the same idea [PROPOSED; implemented in the starter kit]

1. **Resource policy file.** The cluster keeps its own plain JSON file, resource_policy.json, in its shared folder. It holds ram_ceiling_mib (default 637,050,000,000, the same as his saved value), vram_ceiling_mib, disk_ceiling_mib, max_workers_ceiling and auto_sizing (on/off). Sizes are whole MiB stored as Python integers, so 666 TB and much larger values are kept exactly. The kit does not edit his existing shared policy.
2. **Measuring.** A small planner measures actual free RAM (Windows: GlobalMemoryStatusEx through ctypes; Linux: /proc/meminfo; safe fallback if unavailable), VRAM if nvidia-smi can report it, free disk on the data drive, and CPU threads.
3. **Effective budget.** effective = the smallest of: the ceiling, measured available minus a safety reserve, and the model's own limits. The reserve is normally 8,192 MiB; on small machines it shrinks (never below 1,024 MiB and never more than a quarter of total RAM), so a small PC is not blocked by a reserve larger than its memory.
4. **Sizing.** From the effective budget the planner sets how many workers run at once, plus context and batch sizes. On tysbox today that gives **1-2 workers**. While the effective RAM budget is below 64 GiB, workers are capped at 2. With bigger hardware, or more registered workers/endpoints, the count grows automatically, up to max_workers_ceiling, with no code changes. If auto_sizing is off, it uses manual_workers (default 1, Slow mode). If the disk reserve or RAM is exhausted, new work is deferred, not deleted.
5. **Visibility.** The command "resources" shows ceiling, measured and effective as separate values. Each run writes the same numbers to the event log, and each unit gets a "resources" checkpoint with them.
6. **No allocation.** The planner only reads and compares numbers. It never allocates memory to match the ceiling.

### Honest note

A high ceiling **allows** growth: it does not cap the system when better hardware or more endpoints arrive. But a high ceiling **does not create RAM**, VRAM, disk or speed. Real work is always limited by the measured hardware, the reserve, and each model's own limits. Growing onto cloud endpoints also keeps Ty's approval rules for paid use.


## 8. AI sciences that humans cannot achieve [PROPOSED; science units and rules are in the starter kit]

Ty asked for a science track where AIs act as scientists that can find things humans cannot, modelled on real AI analysis such as reading water quality from photos, and applied to all his wishes, including time travel, with an open mind. The full plain-text spec is `AI_Sciences_That_Humans_Cannot_Achieve.txt`.

- **Model.** Real AI-for-science results: AlphaFold protein structures, retinal photos predicting cardiovascular risk, water quality (turbidity, algal blooms, chlorophyll) from photos and satellites, microplastic imaging, the AI-discovered antibiotic halicin, AI-found exoplanets, and GNoME materials. Debunked claims such as Emoto's "water memory" photos are not the model.
- **Pipeline.** Each category B and C wish gets 7 chained science units (`SCI-` prefix) in `starter-kit/wishes/science/`: literature synthesis, hidden-pattern discovery, hypothesis generation, simulation, safe test design, independent cross-check, and evidence grading. Category D gets one information-only unit. Category E gets none.
- **Evidence ladder.** speculative, consistent-with-known-physics, simulated, predicted, tested, replicated, established; side statuses disproven and blocked-by-known-law. `tycluster/science.py` enforces one step at a time with evidence, independent replication for "established", and Ty's approval for real-world experiments.
- **Honest note.** Openness does not override evidence, and grading reduces errors but cannot guarantee truth. Forward time dilation is real and measured; backward time travel is unproven and kept open for re-checking.
