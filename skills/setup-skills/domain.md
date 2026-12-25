# Domain Docs

How the engineering skills should consume this repo's domain documentation when exploring the codebase.

## Before exploring, read these

- **`GLOSSARY.md`** at the repo root, or
- **`GLOSSARY-MAP.md`** at the repo root if it exists: it points at one `GLOSSARY.md` per context. Read each one relevant to the topic.
- **`docs/adr/`**: read ADRs that touch the area you're about to work in. In multi-context repos, also check `src/<context>/docs/adr/` for context-scoped decisions.

Prefer the modern names and follow the repository's configured layout. When the corresponding `GLOSSARY` file is absent, use a legacy `CONTEXT.md` or `CONTEXT-MAP.md` only if its contents and use establish it as a glossary or map. Check configured references and relevant links and symlinks, and classify each linked legacy context separately. Skip instruction-only, mixed-purpose, or unclear files as glossary sources, even if the domain guide links to them. `/setup-skills` can offer a content-preserving rename for genuine legacy domain docs.

If any of these files don't exist, **proceed silently**. Don't flag their absence; don't suggest creating them upfront. The `/domain-modeling` skill (reached via `/grill-with-docs` and `/improve-codebase-architecture`) creates them lazily when terms or decisions actually get resolved.

## File structure

Single-context repo (most repos):

```
/
├── GLOSSARY.md
├── docs/adr/
│   ├── 0001-event-sourced-orders.md
│   └── 0002-postgres-for-write-model.md
└── src/
```

Multi-context repo (presence of `GLOSSARY-MAP.md` at the root):

```
/
├── GLOSSARY-MAP.md
├── docs/adr/                          ← system-wide decisions
└── src/
    ├── ordering/
    │   ├── GLOSSARY.md
    │   └── docs/adr/                  ← context-specific decisions
    └── billing/
        ├── GLOSSARY.md
        └── docs/adr/
```

## Use the glossary's vocabulary

When your output names a domain concept (in an issue title, a refactor proposal, a hypothesis, a test name), use the term as defined in `GLOSSARY.md`. Don't drift to synonyms the glossary explicitly avoids.

If the concept you need isn't in the glossary yet, that's a signal: either you're inventing language the project doesn't use (reconsider) or there's a real gap (note it for `/domain-modeling`).

## Flag ADR conflicts

Follow replacement links to identify the current governing approved ADR. Treat superseded or abandoned ADRs, and proposals without recorded approval, as historical or proposed context rather than governing decisions. Surface contradictions with the current governing approved ADR, and report when shipped code disagrees with it or approval evidence disagrees about which decision governs. Ask the maintainer to resolve a missing or broken replacement link, an incomplete or conflicting replacement chain, or conflicting approval evidence before treating a replacement as governing.

If your output contradicts the current governing approved ADR, surface it explicitly rather than silently overriding:

> _Contradicts ADR-0007 (event-sourced orders), but worth reopening because…_
