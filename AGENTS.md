# Agent instructions

Standing instructions for every AI agent, Grok Build run, and automation working in this repository.

## Read order

Read these files in this order before changing anything:

1. `README.md`
2. `Ty_AI_Cluster_COMPLETE/docs/Ty_AI_Cluster_Build_Blueprint.txt`
3. `AI_Sciences_That_Humans_Cannot_Achieve.txt`
4. `Ty_AI_Cluster_COMPLETE/docs/Ty_Wishes_Catalog.txt`
5. `Ty_AI_Cluster_COMPLETE/starter-kit/README.md`
6. `MOCKS.md`

## Mission

Work through `MOCKS.md` and the work units one small piece at a time, replacing each mock, stub, or simulated part with a real working implementation.

A mock is replaced only when the real version passes the existing tests plus new tests for it. Never delete or weaken tests to make something pass. Keep the mock as fallback until the real one passes.

## Science claims

Move science claims up the evidence ladder in `science.py` one step at a time, and only with cited, checkable evidence. Never mark anything proven or established without independent replication. Record disproven and blocked results honestly. Keep open questions open.

Software can become real. Physical claims (for example time travel) only become "real" if science actually demonstrates them. Agents build tools, simulations, and literature reviews that test those claims. Agents do not claim that the physical wishes already work.

## Safety rules from the blueprint

- Category E wishes stay excluded permanently. Never implement, unpark, or relabel them.
- Any real-world experiment, purchase, account action, or change to Ty's PC waits for Ty's approval. That PC is tysbox: Windows, slow, C: nearly full. Use D: or F: for new data.
- Stay stdlib-first so the kit still runs on a slow PC.
- Security work is defensive and on Ty's own systems only.

## Workflow

- Make small PRs or commits. Each one records what changed, the test results, and which `MOCKS.md` entry moved.
- Update the matching `MOCKS.md` status.
- Keep the edited source in `Ty_AI_Cluster_COMPLETE/` as the working copy.
- After kit or docs changes, rebuild `starter-kit.zip` from `Ty_AI_Cluster_COMPLETE/starter-kit/` and rebuild `Ty_AI_Cluster_COMPLETE.zip` from `Ty_AI_Cluster_COMPLETE/` so the zips stay current.
- Run the full test suite before every push: from inside the starter kit, `python3 -m unittest discover -s tests -v`.

## When something cannot be done yet

If a mock cannot be replaced yet, mark it in `MOCKS.md` with the reason and leave it for a later agent. Do not fake a real implementation.
