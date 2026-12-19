---
name: wait-what
description: Stop. That last message did not land; re-pitch it.
disable-model-invocation: true
triggers:
  - user
---

Wait, I don't understand where you've got to here. Re-pitch that: give me a little bit of context, talk in ASD-STE100 Simplified Technical English, and use the ubiquitous language from `GLOSSARY.md` (follow `GLOSSARY-MAP.md` to the right one if the repo has more than one). When the corresponding modern file is absent, use a legacy `CONTEXT.md` or `CONTEXT-MAP.md` only if it clearly serves solely as a glossary or map. Check its contents, configured domain references (including `docs/agents/domain.md` when present), and relevant incoming links and symlinks, including where `AGENTS.md` or `CLAUDE.md` symlinks resolve. Apply the same check to linked legacy contexts before using them.
