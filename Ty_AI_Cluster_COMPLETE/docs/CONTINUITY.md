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

## Firm lines

- No getting past other people's or services' security.
- No AI porn-video generation.
- No category E work. Category E stays excluded permanently.
- Never weaken safety checks or delete tests.
- No real-world step and no Ty-PC step without Ty.
