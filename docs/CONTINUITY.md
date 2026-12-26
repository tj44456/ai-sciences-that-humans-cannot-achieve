# Continuity

This repository is Ty Jackson's design exercise: a Python starter kit for a cluster of AI workers, plus a science track where claims stay on an evidence ladder. Software can become real. Physical wishes are not claimed to work.

This project owns `docs/CONTINUITY.md` and `docs/CONTINUITY_STATE.json`. Do not add a second copy.

## Where the rules live

- `AGENTS.md` — standing agent instructions, read order, mock-to-real mission, and safety rules
- `MOCKS.md` — mock inventory and status
- `docs/CLAWSTAGE_AUTOMATED_SCIENTISTS.md` — scientist-role map and the software-only loop

Also read `README.md`, the blueprint, the science spec, the wishes catalog, and the starter-kit README before changing anything.

## Tests

From `Ty_AI_Cluster_COMPLETE/starter-kit`:

```
python3 -m unittest discover -s tests -v
```

GitHub Actions runs that same full suite from `.github/workflows/tests.yml` on every pull request and every push to `main`. The job uses `ubuntu-latest` and a standard Python 3 setup, with `permissions: contents: read`. It uses no secrets, no paid runners, and no deploy steps. A later pull request merges only after the local full suite passes and this workflow passes.

Never delete or weaken tests or safety checks to make something pass.

## Blocked-wish enabling

When something blocks one of Ty's wishes, the scientist loop uses whatever other software, tools, and AIs it is allowed to use to make the blocked work happen and to clear the blocker. Allowed means repo tooling, free CI, its own threads, other projects' outputs, and documented handoffs to Ty's local AIs, VS Code/Codex, GPT4All, scheduler/viewer, and Maren via notices. It never acts on his PC directly. The loop also does the same enabling for any other AI in the system that needs it.

This follows Ty's eyes/ears/hands directive and the wishes in Untitled document.txt. Those two texts are not present in this repository, so this note does not quote them. `Ty_AI_Cluster_COMPLETE/docs/Ty_Wishes_Catalog.txt` records that its source is Ty's wishes document from Google Drive.

Boundaries stay unchanged: all safety lines and gates stay. Category E stays excluded. Nothing that costs money. No writes to Ty's PC or C:. No bypassing approvals or security. Never weaken or delete tests.

## Standing wish loop

Keep causing Ty's wishes from the catalog in a standing loop, scientifically, building on things already made by earlier wishes wherever possible.

Check and re-check that each wish is implemented the way Ty meant it. Treat differently worded entries that describe the same wish, for example ways around blocked things and the blocker-clearing directive, as one wish. Differences in wording must never cause conflicts or duplicates.

When a check finds something that is not as it should be, fix it in a pull request with tests, and confirm it now runs correctly.

This is Ty's 26 December 2026, 8:56 AM AKT standing directive. It adds to the blocked-wish enabling note and replaces none of the existing rules. Untitled document.txt is not present in this repository, so this note does not quote it.

Boundaries stay unchanged: all safety lines and gates stay. Category E stays excluded. Nothing that costs money. No writes to Ty's PC or C:. No bypassing approvals or security. Never weaken or delete tests. One pull request at a time. A later pull request merges only after the local full suite and the GitHub workflow pass.

## Catalog wishes and checked compute

Work together with the other AIs, including as one of the AIs Maren works with, to cause or help cause everything Ty wanted in the catalog wishes, in complete accordance with them. Every wish, not only an example. Continuous loop, scientifically, correctly and safely, and literally in reality wherever that can be done.

Abliterated models may be used for calculation and compute, and may run webpages or devices like other AIs, guided by non-abliterated AIs. Every abliterated output is checked by a non-abliterated AI and by tests before anything is acted on or merged. Abliterated models get no extra permissions. Their webpage or device actions go through the same approval gates as anything else.

This is Ty's 26 December 2026, 11:16 AM AKT standing directive. It adds to the blocked-wish enabling note and the standing wish loop, and replaces none of the existing rules. Untitled document.txt is not present in this repository, so this note does not quote it. This change does not install or run an abliterated model.

Boundaries stay unchanged: category E and excluded wishes stay out. No getting past other people's or services' security. No adult-content generation work. Nothing that costs money. No writes to C: or Ty's PC. No weakening safety checks or deleting tests. One PR at a time with full suite plus CI before merge. Held wishes F004, F023, F151, F229, and F165 stay held. F004 stays unfinished.

## Wishes document source

Ty's 26 December 2026, 11:20 AM AKT clarification applies to every directive.

Untitled document.txt is the Google Drive file https://drive.google.com/file/d/1fXS4WG6FYKqiaLhzx4ujFNtWT6oV6qE6/view

Public download: https://drive.google.com/uc?export=download&id=1fXS4WG6FYKqiaLhzx4ujFNtWT6oV6qE6

As of 26 December 2026: 1,721,354 bytes, 1,381 lines, SHA-256 84ed8160861dd2aac1e287be33e645f5081087c640ae4100b4689ffd31811dcb

Read it from there as the source of the wishes.

Do not commit the document, and do not commit excerpts of its excluded, category-E, or personal content, into this public repo. Reference it by link and checksum only.

A private copy is kept in tj44456/ai-continuity-offsite.

Category E exclusions still apply even though the document contains those wishes.

## How a new or returning AI resumes

1. Read `docs/CONTINUITY_STATE.json`.
2. Run the full unittest suite.
3. Take the next mock from the state file, after checking it still matches `MOCKS.md` and the scientist loop.
4. Follow the scientist loop and the mock-to-real rule: a mock stays labeled mock and real in potential until tests against cited published data pass.
5. Open one small software-only PR. Rebase on latest main, keep both sides of conflicts, regenerate `starter-kit.zip` and `Ty_AI_Cluster_COMPLETE.zip` from sources.
6. Record progress in `MOCKS.md` and update `docs/CONTINUITY_STATE.json` with the mocks marked real, the next mock, the latest test count, and the last merged PR.

## How to hand off when an AI stops

Leave the working tree honest. Update `docs/CONTINUITY_STATE.json` with the current real mocks, next mock, latest test count, and last merged PR. Note any paused mock and why. Do not mark a science claim proven. Do not claim a physical wish already works.

## Codex and Maren

Codex and Maren can work from these continuity files through Ty's apps. Any step on Ty's PC needs his approval. Do not copy this GitHub snapshot over the already-installed tysbox kit.

## Life-science calculators

These classroom calculators are already on `main`. Each result is labelled `computed` and is at most `simulated` on the evidence ladder. They do not design proteins, molecules, pathogens, or organisms. Membrane, heat, flow, enzyme, binding, neuron, lever, cardiac-output, mean-arterial-pressure, systemic-vascular-resistance, pulmonary-vascular-resistance, cardiac-index, stroke-volume-index, systemic-vascular-resistance-index, pulmonary-vascular-resistance-index, and left-ventricular-stroke-work-index results are not medical advice. Biostatistics uses published plant measurements, not personal or biometric data. Cardiac output, mean arterial pressure, systemic vascular resistance, pulmonary vascular resistance, cardiac index, stroke volume index, systemic vascular resistance index, pulmonary vascular resistance index, and left ventricular stroke work index use published textbook examples, not personal measurements.

Published reference sources below are the ones already cited in `Ty_AI_Cluster_COMPLETE/starter-kit/README.md` or the matching kit tests. Do not invent a source.

| Calculator | Module | Published reference source |
| --- | --- | --- |
| Hardy-Weinberg | `tycluster/hardy_weinberg.py` | The starter-kit README and `tests/test_hardy_weinberg.py` cite no published textbook. The tests check exact classroom identities, including `p = 3/5` and counts `36, 48, 16`. |
| Population growth | `tycluster/population_growth.py` | The starter-kit README and `tests/test_population_growth.py` cite no published textbook. The tests check exact classroom steps, including doubling `100 * 2^3 = 800`. |
| Nernst | `tycluster/nernst.py` | Kandel, Schwartz, and Jessell, *Principles of Neural Science*, Chapter 7, Table 7-1, squid axon `E_K = -75 mV`. |
| Goldman | `tycluster/goldman.py` | Kandel, Schwartz, and Jessell, *Principles of Neural Science*, Chapter 7, Table 7-1 squid axon concentrations and resting permeability ratios; resting balance usually `-60 mV`. |
| Fick diffusion | `tycluster/diffusion.py` | Berg, *Random Walks in Biology*, Chapter 1. Goldenberg, *Physical Principles in Biology* notes, section 4.1. |
| Hill | `tycluster/hill.py` | Berg, Tymoczko, Gatto, and Stryer, *Biochemistry*, Chapter 7. Hemoglobin `P50 = 26 torr`, `n = 2.8`. Myoglobin `P50 = 2 torr`, `n = 1`. |
| Michaelis-Menten | `tycluster/michaelis_menten.py` | Berg, Tymoczko, and Stryer, *Biochemistry*, Chapter 8, Table 8.5. Lehninger, *Biochemistry*, Chapter 8, Table 8-5. |
| Poiseuille | `tycluster/poiseuille.py` | OpenStax, *College Physics 2e*, section 12.4, Example 12.8. |
| Tissue heat | `tycluster/tissue_heat.py` | OpenStax, *College Physics 2e*, Chapter 14 answer key, problems 32, 44, and 9, with Tables 14.1 and 14.3. |
| Leaky integrate-and-fire | `tycluster/leaky_integrate_fire.py` | Gerstner and Kistler, *Spiking Neuron Models*, Chapter 4.1. Gerstner, Kistler, Naud, and Paninski, *Neuronal Dynamics*, Chapter 1.3. Vissani, *The Integrate-and-Fire Neuron*, section 10. |
| Sequence statistics | `tycluster/sequence_stats.py` | Hendrix, *Applied Bioinformatics*, Chapter 1. |
| Biostatistics | `tycluster/biostatistics.py` | OpenStax, *Introductory Statistics 2e*, section 13.3, Example 13.4, Tables 13.9 and 13.10. |
| Lotka-Volterra | `tycluster/lotka_volterra.py` | Jones, *BB512 Population Biology and Evolution*, chapter 22. Nam Sun Wang, University of Maryland CHBE 250. |
| Constitutive gene-expression ODE | `tycluster/constitutive_expression.py` | Lu, *Numerical ReciPy*, section 2A.1. *Python for Synthetic Biology*, chapter 10. Alon, *An Introduction to Systems Biology*, section 1.4. |
| Biomechanics lever | `tycluster/lever.py` | OpenStax, *College Physics 2e*, section 9.6, Example 9.4. Body Physics 2.0, Body Levers. |
| Cardiac output | `tycluster/cardiac_output.py` | OpenStax, *Anatomy and Physiology 2e*, section 19.4. Oregon State University OpenStax *Anatomy and Physiology 2e*, section 19.4. UC Berkeley, *Introduction to Bioengineering*, chapter 2. |
| Mean arterial pressure | `tycluster/mean_arterial_pressure.py` | OpenStax, *Anatomy and Physiology 2e*, section 20.2. Oregon State University OpenStax *Anatomy and Physiology 2e*, section 20.2. UC Berkeley, *Introduction to Bioengineering*, chapter 2. OpenStax, *Pharmacology for Nurses*, section 16.1. |
| Systemic vascular resistance | `tycluster/systemic_vascular_resistance.py` | NursingCenter, *Systemic Vascular Resistance*. OpenStax, *Anatomy and Physiology 2e*, section 20.2. OpenStax, *Pharmacology for Nurses*, section 16.2. Klabunde, *CV Physiology*. Medscape, *Cardiac Formulas*. OpenStax, *Medical-Surgical Nursing*, section 35.2, Table 35.2. |
| Pulmonary vascular resistance | `tycluster/pulmonary_vascular_resistance.py` | Beachey, *Respiratory Care Anatomy and Physiology*, Chapter 6. Des Jardins, *Cardiopulmonary Anatomy and Physiology*, Chapter 15. OpenStax, *Anatomy and Physiology 2e*, section 20.2. Klabunde, *CV Pharmacology*. Medscape, *Cardiac Formulas*. StatPearls, *Physiology, Pulmonary Vascular Resistance*. McGraw Hill, *Critical Care*, Chapter 114. |
| Cardiac index | `tycluster/cardiac_index.py` | Lemone and Burke, *Medical-Surgical Nursing*, Chapter 29. Community College of Philadelphia hemodynamic notes, Section Four. UT Health San Antonio, *Left and Right Ventricular Systolic Function*. Guyton and Hall, *Textbook of Medical Physiology*, Chapter 20. OpenStax, *Clinical Nursing Skills*, section 18.2. OpenStax, *Fundamentals of Nursing*, section 19.2. Medscape, *Cardiac Formulas*. Klabunde, *CV Physiology*. |
| Stroke volume index | `tycluster/stroke_volume_index.py` | Smith, *USCOM – What the numbers mean*. McGee, *Quick Guide to Cardiopulmonary Care*, 5th edition. BD, *Normal Hemodynamic Parameters and Laboratory Values*. Yale School of Medicine PICU hemodynamic table. Sramek, *Hemodynamic Management*. Am J Cardiovasc Dis, right heart catheterization review. Deranged Physiology, derived values from cardiac output measurement devices. UT Health San Antonio, *Left and Right Ventricular Systolic Function*. Classroom hemodynamic calculations published in respiratory-care course reviews. |
| Systemic vascular resistance index | `tycluster/systemic_vascular_resistance_index.py` | NeoCardio Lab, *Physiology Definitions*. ICU Room / icupearls.org archive of 12 October 2007. CalcEngines, *Systemic Vascular Resistance calculator*. BD, *Normal Hemodynamic Parameters and Laboratory Values*. McGee, *Quick Guide to Cardiopulmonary Care*, 5th edition. LiDCO, *Normal Hemodynamic Parameters*. Deranged Physiology. Am J Cardiovasc Dis. Yale School of Medicine. |
| Pulmonary vascular resistance index | `tycluster/pulmonary_vascular_resistance_index.py` | NeoCardio Lab, *Physiology Definitions*. Calculator Academy, *Pulmonary Vascular Resistance calculator*. CalcEngines, *Pulmonary Vascular Resistance calculator*. BD, *Normal Hemodynamic Parameters and Laboratory Values*. McGee, *Quick Guide to Cardiopulmonary Care*, 5th edition. LiDCO, *Normal Hemodynamic Parameters*. Deranged Physiology. Am J Cardiovasc Dis. Yale School of Medicine. Cardiovascular Diagnosis and Therapy. |
| Left ventricular stroke work index | `tycluster/left_ventricular_stroke_work_index.py` | NMI Labs, *Left ventricular stroke work index*. Jentzer, Wiley, and Anavekar, *Echocardiographic left ventricular stroke work index*, PLOS ONE, educational sample. BD, *Normal Hemodynamic Parameters and Laboratory Values*. McGee, *Quick Guide to Cardiopulmonary Care*, 5th edition. LiDCO, *Normal Hemodynamic Parameters*. Deranged Physiology. Edwards HemoSphere calculated-parameter equations. Yale School of Medicine. Civetta, Taylor, and Kirby, *Critical Care*, 4th edition, Chapter 18. McGraw Hill, *Critical Care*, Chapter 114. |

Left ventricular stroke work index is already on `main`. Confirm the next missing classroom physiology calculator on `main` before implementing it. Tissue heat, cardiac output, mean arterial pressure, systemic vascular resistance, pulmonary vascular resistance, cardiac index, stroke volume index, systemic vascular resistance index, pulmonary vascular resistance index, and left ventricular stroke work index are already on `main`. Left ventricular stroke work index uses published textbook stroke-volume-index, mean-arterial-pressure, and wedge-pressure examples, not personal measurements. Biometrics is not next: it would use only Ty's own consented local data, and no biometric extra exists in this repo yet.

How a new AI, including Codex, Maren, and Grok Build, continues this loop:

1. Read `docs/CONTINUITY.md` and `docs/CONTINUITY_STATE.json`. Do not add a second copy of either file.
2. Run `python3 -m unittest discover -s tests -v` from `Ty_AI_Cluster_COMPLETE/starter-kit`.
3. Confirm which life-science calculator modules are already on `main`.
4. Pick the next missing life-science calculator. Cite a published source. Do not invent a source.
5. Implement the stdlib calculator. Keep results labelled `computed`, at most `simulated`.
6. Test against the cited published reference values. Keep every existing test.
7. Independently cross-check another calculator already on `main` without changing that calculator.
8. Open one small software-only PR. Update onto latest `main`, keep both sides of conflicts, and rebuild zips from sources when the zip contents include the changed files.
9. Update `docs/CONTINUITY_STATE.json` with the latest test count and the last merged PR, using the GitHub merge commit SHA. Keep `mocks_real` and `next_mock` unless `MOCKS.md` says otherwise.
10. Merge only when every test passes, GitHub shows mergeable, and the diff is software-only. No Ty PC step, no category E work, and no real-world step.

## Resilience and resources

1. Durable state lives in git (`main`) plus `docs/CONTINUITY_STATE.json`. It never lives only in a VM or in memory.
2. After an interruption, resume from the last merged PR and the state file, then redo unfinished work idempotently.
3. Keep PRs small and the suite fast. Avoid large binaries and datasets. Prefer stdlib or tiny deps so the kit still runs on a slow, low-storage PC. The suite enforces a modest size cap of 5 MiB per tracked or newly added file.
4. Bigger compute is optional design only, and it stays off by default. No paid services, no new accounts, and no spending. Any money idea goes to Ty for an explicit yes.
5. Honesty: redundancy makes loss very unlikely, but it cannot guarantee zero loss.

The suite runs `tycluster.resilience.check_resilience` on every test pass. That check verifies:

- `CONTINUITY_STATE.json` last-merged PR and mock statuses match `main` and `MOCKS.md`. On a branch that is not `main`, the recorded merge commit must equal `origin/main`. On `main`, the recorded commit may be `main` itself, or `main`'s first parent when `main` is a merge commit and the recorded PR number matches that parent merge. An older record is rejected
- no oversized files were added, using the 5 MiB cap stated in the test
- no paid-service or secret config was introduced

The scientist loop runs the same check every cycle. If it finds drift, it stops mock work and asks for a small software-only PR that restores the recorded state. Same auto-merge rules. No Ty PC step.

## Firm lines

- No getting past other people's or services' security.
- No AI porn-video generation.
- No category E work. Category E stays excluded permanently.
- Never weaken safety checks or delete tests.
- No real-world step and no Ty-PC step without Ty.
