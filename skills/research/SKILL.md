---
name: research
description: Investigate a question against high-trust primary sources and capture the findings as a Markdown file in the repo. Use when the user wants a topic researched, docs or API facts gathered, or reading legwork delegated to a background agent.
---

For a new independent research task, spin up a **background agent** in a fresh conversation context without inherited coordinator history, so you keep working while it reads. Inspect the active dispatch tool and explicitly set `fork_turns: none` when exposed; otherwise use a documented non-fork worker mechanism. Distinguish exposed controls, documented behavior, and unknown capability; do not invent harness parameters or count an instruction to ignore history as fresh context. Fresh context retains governing instructions and permissions and does not isolate the filesystem.

Give the worker a self-contained brief: the bounded research question and scope, constraints, relevant settled decisions, primary-source expectations, required instructions or accessible context pointers, and the findings file's destination and naming convention. Instruct it to apply `research` to the assigned pass. It returns the file path, concise findings, sources, and limitations to this coordinator in its final response. A worker already assigned this research pass performs it directly. Same-task follow-ups carry only that question's evidence and clarifications, not unrelated coordinator history.

If fresh delegation is unavailable or its capability is unknown, use an in-session research pass only when the invoking workflow explicitly permits one, and identify it as lacking context isolation. Otherwise report the dispatch limitation and leave the research task incomplete.

Its job:

1. Investigate the question against **primary sources** (official docs, source code, specs, first-party APIs), not a secondary write-up of them. Follow every claim back to the source that owns it.
2. Write the findings to a single Markdown file, citing each claim's source.
3. Save it where the repo already keeps such notes; match the existing convention, and if there is none, put it somewhere sensible and say where.
