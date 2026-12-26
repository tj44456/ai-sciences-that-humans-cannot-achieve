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

Never delete or weaken tests or safety checks to make something pass.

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

These classroom calculators are already on `main`. Each result is labelled `computed` and is at most `simulated` on the evidence ladder. They do not design proteins, molecules, pathogens, or organisms. Membrane, heat, flow, enzyme, binding, neuron, lever, cardiac-output, mean-arterial-pressure, systemic-vascular-resistance, pulmonary-vascular-resistance, cardiac-index, and stroke-volume-index results are not medical advice. Biostatistics uses published plant measurements, not personal or biometric data. Cardiac output, mean arterial pressure, systemic vascular resistance, pulmonary vascular resistance, cardiac index, and stroke volume index use published textbook examples, not personal measurements.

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

Next planned calculator: systemic vascular resistance index, one missing classroom physiology calculator. Confirm on `main` that it is still absent before implementing it. Tissue heat, cardiac output, mean arterial pressure, systemic vascular resistance, pulmonary vascular resistance, cardiac index, and stroke volume index are already on `main`. Systemic vascular resistance index uses published textbook mean-arterial-pressure, right-atrial-pressure, and cardiac-index examples, not personal measurements. Biometrics is not next: it would use only Ty's own consented local data, and no biometric extra exists in this repo yet.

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

## Firm lines

- No getting past other people's or services' security.
- No AI porn-video generation.
- No category E work. Category E stays excluded permanently.
- Never weaken safety checks or delete tests.
- No real-world step and no Ty-PC step without Ty.
