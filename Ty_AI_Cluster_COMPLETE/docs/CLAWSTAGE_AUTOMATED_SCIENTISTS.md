# ClawStage automated scientists

Software-only map for this repository. Ty's 26 December 2026 instruction adds this loop to the existing rules and replaces none of them.

This repo does not contain a file named `PROJECT_RULES_AND_SCIENCE_AIS.md`, and it does not name extras `clawstage`. The extras below are the science-specialty calculators, science-pipeline roles, and GPT4All entries **as this repo represents them**. `AGENTS.md`, `MOCKS.md`, the science spec, and the life-science limits already written into the calculator modules still apply.

## Standing limits

- Software only. No change to Ty's PC, no real-world experiment, purchase, or account action without Ty's approval.
- Category E stays excluded permanently.
- Category C stays parked. Category D stays information-only.
- Stdlib-first, slow-PC friendly.
- A mock stays labeled `mock` and **real in potential** in `MOCKS.md` until tests against cited published data pass.
- Science claims move one evidence-ladder step at a time. Nothing is marked proven. `established` still needs independent replication.
- Life-science calculators stay classroom arithmetic: labelled `computed`, at most `simulated`. They do not design proteins, molecules, pathogens, or organisms. Membrane-potential results are not medical advice.
- Biometrics, if added later, would use only Ty's own consented local data, never identify other people, never collect anyone else's data, never bypass biometric locks, and never count as medical advice. No biometric extra exists in this repo yet.

## Continuous loop

The software-only scheduler in `tycluster/clawstage_scientists.py` runs this loop. Existing `Runner` / `Scheduler.assign_next` behavior is unchanged unless a caller asks for the scientist loop.

When something blocks one of Ty's wishes, the loop uses whatever other software, tools, and AIs it is allowed to use to make the blocked work happen and to clear the blocker. Allowed means repo tooling, free CI, its own threads, other projects' outputs, and documented handoffs to Ty's local AIs, VS Code/Codex, GPT4All, scheduler/viewer, and Maren via notices. It never acts on his PC directly. The loop also does the same enabling for any other AI in the system that needs it. This follows Ty's eyes/ears/hands directive and the wishes in Untitled document.txt. Those two texts are not present in this repository, so this note does not quote them. Boundaries stay unchanged: all safety lines and gates stay, category E stays excluded, nothing that costs money, no writes to Ty's PC or C:, no bypassing approvals or security, and never weaken or delete tests.

Keep causing Ty's wishes from the catalog in a standing loop, scientifically, building on things already made by earlier wishes wherever possible. Check and re-check that each wish is implemented the way Ty meant it. Treat differently worded entries that describe the same wish, for example ways around blocked things and the blocker-clearing directive, as one wish. Differences in wording must never cause conflicts or duplicates. When a check finds something that is not as it should be, fix it in a pull request with tests, and confirm it now runs correctly. This is Ty's 26 December 2026, 8:56 AM AKT standing directive. It adds to the blocked-wish enabling note and replaces none of the existing rules. Untitled document.txt is not present in this repository, so this note does not quote it. Boundaries stay unchanged: all safety lines and gates stay, category E stays excluded, nothing that costs money, no writes to Ty's PC or C:, no bypassing approvals or security, never weaken or delete tests, one pull request at a time, and a later pull request merges only after the local full suite and the GitHub workflow pass.

Work together with the other AIs, including as one of the AIs Maren works with, to cause or help cause everything Ty wanted in the catalog wishes, in complete accordance with them. Every wish, not only an example. Continuous loop, scientifically, correctly and safely, and literally in reality wherever that can be done. Abliterated models may be used for calculation and compute, and may run webpages or devices like other AIs, guided by non-abliterated AIs. Every abliterated output is checked by a non-abliterated AI and by tests before anything is acted on or merged. Abliterated models get no extra permissions. Their webpage or device actions go through the same approval gates as anything else. This is Ty's 26 December 2026, 11:16 AM AKT standing directive. It adds to the blocked-wish enabling note and the standing wish loop, and replaces none of the existing rules. Untitled document.txt is not present in this repository, so this note does not quote it. This change does not install or run an abliterated model. Boundaries stay unchanged: category E and excluded wishes stay out, no getting past other people's or services' security, no adult-content generation work, nothing that costs money, no writes to C: or Ty's PC, no weakening safety checks or deleting tests, one PR at a time with full suite plus CI before merge. Held wishes F004, F023, F151, F229, and F165 stay held. F004 stays unfinished.

Each cycle first runs the resilience check in `tycluster/resilience.py`. That check confirms `CONTINUITY_STATE.json` last-merged PR and mock statuses match `main` and `MOCKS.md`. On a branch that is not `main`, the recorded merge commit must equal `origin/main`. On `main`, the recorded commit may be `main` itself, or `main`'s first parent when `main` is a merge commit and the recorded PR number matches that parent merge. An older record is rejected. The check also confirms that no file exceeds the 5 MiB cap, and that no paid-service or secret config was introduced. Drift stops the cycle and asks for a small software-only fix PR. Same auto-merge rules. No Ty PC step.

1. **Pick the next mock.** Choose the next software-only `MOCKS.md` item that is still `mock`, does not need Ty for the software change, is not blocked, and is not a keep-as-fallback test double.
2. **Research established science.** The assigned scientist role gathers cited, checkable sources. Speculation stays labelled.
3. **Implement.** Write the real stdlib path. Keep the mock as fallback until the real path passes.
4. **Test against published reference values.** Existing tests stay. New tests compare with cited published numbers or documented fixtures.
5. **Independent cross-check.** A different scientist role re-checks the result without copying it. Numeric or claim mismatch fails the check.
6. **Open a PR.** One small PR records the change, the test results, and which `MOCKS.md` entry moved.

A mock is not relabelled `real` because a PR was opened. It stays `mock` and real in potential until the cited tests pass.

## Science-specialty extras

| Extra as the repo represents it | Scientist role | Methods | Owns |
| --- | --- | --- | --- |
| `tycluster/hardy_weinberg.py` | population-geneticist | Exact `fractions.Fraction` allele and genotype frequencies; tests against published Hardy-Weinberg counts | Biology calculator checks; supports M-024 SIM arithmetic |
| `tycluster/population_growth.py` | population-ecologist | Exact exponential and logistic steps; classroom reference values | Biology calculator checks; supports M-024 |
| `tycluster/nernst.py` | membrane-biophysicist | Nernst equation with stated CODATA `R` and `F`; Kandel squid-axon `E_K = -75 mV` within 1.0 mV | Biophysics calculator checks; supports M-024 |
| `tycluster/goldman.py` | membrane-biophysicist | Goldman-Hodgkin-Katz equation; Kandel resting balance usually `-60 mV` within 1.0 mV | Biophysics calculator checks; supports M-024 |
| `tycluster/diffusion.py` | diffusion-biophysicist | Fick flux and mean squared displacement; Berg random-walk time and Goldenberg membrane-flux references | Biophysics calculator checks; supports M-024 |
| `tycluster/hill.py` | binding-biochemist | Hill fractional saturation and Hill-plot slope; Stryer hemoglobin `P50 = 26 torr`, `n = 2.8` | Biochemistry calculator checks; supports M-024 |
| Science units `SCI-*-LIT` (`role`: researcher) | literature-researcher | Cited literature synthesis; established vs open vs speculative | M-037, M-012, M-014 |
| Science units `SCI-*-PAT` (`role`: analyst) | pattern-analyst | Hidden-pattern plans with held-out data, blinding, and multiple-comparison care | M-037 |
| Science units `SCI-*-HYP` (`role`: scientist) | hypothesis-scientist | Speculative hypotheses with falsifiable predictions | M-037, open science claims |
| Science units `SCI-*-SIM` (`role`: simulator) | domain-simulator | Desk simulation or calculation; uses the specialty calculators when the field matches | M-024, M-025 |
| Science units `SCI-*-TEST` (`role`: experiment_designer) | test-designer | Falsifiable prediction and desk test first; real-world tests wait for Ty | M-026 (gate already real) |
| Science units `SCI-*-XCHK` (`role`: reviewer) | independent-reviewer | Re-derive without copying; report agreement and disagreement | M-030 (agreement check already real) |
| Science units `SCI-*-GRADE` (`role`: grader) | evidence-grader | One ladder step with cited evidence; never marks proven | M-027 (ladder wiring already real), M-014 |
| Pipeline roles in `scheduler.py` / `runner.py` / `verifier.py` | cluster-operator | Pick, assign, grade, cross-check, assemble; Slow mode default | M-007, M-031, M-036 and the mock-to-real queue |

Life-science specialties fill the domain-simulator, pattern-analyst, and independent-reviewer roles. New calculators need tests against known reference values.

## GPT4All extras

These are represented in the blueprint, design doc, and `MOCKS.md`. They are not connected in this GitHub kit. Mapping them as scientist roles does not start GPT4All or touch tysbox.

| Extra as the repo represents it | Scientist role | Methods | Owns |
| --- | --- | --- | --- |
| GPT4All models in `D:\GPT4ALL` (design doc) | local-model-scientist | Local CPU inference only after Ty approves; small quantized models preferred | M-038 (blocked) |
| DeepSeek-R1-Distill-Qwen-7B Q4 | reasoning-scientist | Desk reasoning drafts; still graded; not evidence by itself | M-038, M-009 |
| Qwen2.5-Coder-7B Q4 | implementation-scientist | Stdlib code drafts for mock replacement; tests decide | M-036, M-023 |
| Mistral-7B Q4 | literature-assistant | Local draft of literature notes; citations still required | M-037 |
| Hermes-13B Q4 | heavy-local-scientist | Blueprint says 13B is too heavy for this PC; stays unused unless Ty later says otherwise | M-038 |
| 15 GB f16 model | unused-heavy-model | Blueprint says too heavy; not a current scientist | M-038 |
| Project Alpha and Omega 2 GPT4All desk | gpt4all-desk-operator | Documented local desk only; no start/stop without Ty | M-038, M-028 |
| `tycluster/endpoints.py` (`mock`, `openai_compatible`) | endpoint-adapter | Localhost OpenAI-compatible path; remote refused by default | M-001, M-006, M-038 |

## Cross-check pairs

The implementer role and the cross-check role must differ.

- population-geneticist ↔ independent-reviewer
- membrane-biophysicist ↔ independent-reviewer
- diffusion-biophysicist ↔ independent-reviewer
- binding-biochemist ↔ independent-reviewer
- domain-simulator ↔ independent-reviewer
- literature-researcher ↔ evidence-grader
- implementation-scientist ↔ cluster-operator
- local-model-scientist stays blocked until Ty approves a tysbox connection

## Forward look

Roles may expand as AI and science advance. A later extra can be added to this map when the repo actually contains it and tests exist. This note does not claim capabilities that do not exist yet, and it does not mark any physical wish as working.

## Code

- Registry and loop: `Ty_AI_Cluster_COMPLETE/starter-kit/tycluster/clawstage_scientists.py`
- Additive scheduler hook: `Scheduler.next_scientist_step()` (not used by the default run loop)
- Tests: `Ty_AI_Cluster_COMPLETE/starter-kit/tests/test_clawstage_scientists.py`
