"""Ty AI Cluster starter kit.

A tiny, standard-library-only demonstration of the multi-AI cluster design:
a wish is split into small work-unit files, a scheduler queues and assigns them,
workers process them (mock or a local OpenAI-compatible model), Omega verifies
Alpha's output, risky actions wait for Ty's approval, and everything is logged.

This is software orchestration only. It is not hardware, and it makes no
guarantee that every wish can be fulfilled.
"""

__version__ = "0.1.0"
