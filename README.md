# AI sciences that humans cannot achieve

This is a design exercise by Ty Jackson: a plan and Python starter kit for a cluster of AI workers (organized like CPU/GPU cores and Folding@home work units) that work through his wishes list, plus a science track where AIs act as scientists, every claim graded on an evidence ladder, safe and approval-gated.

## Files

- [CHAT_TRANSCRIPT.txt](CHAT_TRANSCRIPT.txt) — copy of the chat from Dec 24, 2026, 1:55 PM Alaska time onward
- [AI_Sciences_That_Humans_Cannot_Achieve.txt](AI_Sciences_That_Humans_Cannot_Achieve.txt) — spec for the science track
- [Ty_AI_Cluster_COMPLETE.zip](Ty_AI_Cluster_COMPLETE.zip) — everything: blueprint, design doc, wishes catalog, full starter kit with science units
- [starter-kit.zip](starter-kit.zip) — just the code kit
- [Ty_AI_Cluster_COMPLETE/](Ty_AI_Cluster_COMPLETE/) — the complete zip unpacked so you can browse every file in the browser

## How to download

- One file: click the file name, then click the download button on that page.
- Everything: click **Code**, then **Download ZIP**.

## Starter kit

The starter kit is stdlib Python (no extra installs). Unzip `starter-kit.zip` (or open `Ty_AI_Cluster_COMPLETE/starter-kit/`), go inside the starter-kit folder, and run the tests:

```
python3 -m unittest discover -s tests -v
```

The earlier conversation already installed the cluster kit on tysbox at `F:\TyAICluster\` and ran its tests there (72 passed). Safe category A and B wishes already ran on the real local model. Do not reinstall or undo that folder. Category C stays parked. Category E stays excluded. Physical wishes are not claimed to work.

## For AI agents

Read [AGENTS.md](AGENTS.md) and [MOCKS.md](MOCKS.md) before changing this project.

The software-only scientist-role map and mock-to-real loop are in [docs/CLAWSTAGE_AUTOMATED_SCIENTISTS.md](docs/CLAWSTAGE_AUTOMATED_SCIENTISTS.md).

Resume and handoff notes are in [docs/CONTINUITY.md](docs/CONTINUITY.md). Current mock progress is in [docs/CONTINUITY_STATE.json](docs/CONTINUITY_STATE.json).
