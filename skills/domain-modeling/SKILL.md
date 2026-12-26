---
name: domain-modeling
description: Build and sharpen a project's domain model. Use when discussing codebase terminology, writing or editing a GLOSSARY.md, or recording or editing an ADR.
---

# Domain Modeling

Actively build and sharpen the project's domain model as you design. This is the *active* discipline: challenging terms, inventing edge-case scenarios, and writing the glossary and decisions down the moment they crystallise. (Merely *reading* `GLOSSARY.md` for vocabulary is not this skill: that's a one-line habit any skill can do. This skill is for when you're changing the model, not just consuming it.)

## File structure

Most repos have a single context:

```
/
├── GLOSSARY.md
├── docs/
│   └── adr/
│       ├── 0001-event-sourced-orders.md
│       └── 0002-postgres-for-write-model.md
└── src/
```

If a `GLOSSARY-MAP.md` exists at the root, the repo has multiple contexts. The map points to where each one lives:

```
/
├── GLOSSARY-MAP.md
├── docs/
│   └── adr/                          ← system-wide decisions
├── src/
│   ├── ordering/
│   │   ├── GLOSSARY.md
│   │   └── docs/adr/                 ← context-specific decisions
│   └── billing/
│       ├── GLOSSARY.md
│       └── docs/adr/
```

Create files lazily: only when you have something to write. If no `docs/adr/` exists, create it when the first ADR is needed.

### Choose the glossary

Keep the configured layout and write to the existing glossary. When a modern glossary or map and its genuine legacy twin coexist, use the modern file and tell the user about the duplicate.

When the modern file is absent, use a legacy `CONTEXT.md` or `CONTEXT-MAP.md` only if its contents and use establish it as a glossary or map. Check the configured references and relevant links and symlinks, and classify each linked legacy context separately before using it. Skip instruction-only, mixed-purpose, or unclear files even if a domain guide or map links to them. If the intended glossary or map is unclear, ask where domain terms belong before writing.

Keep writing to a genuine legacy glossary in the existing layout and suggest `/setup-skills` to migrate it. Create `GLOSSARY.md` (or `GLOSSARY-MAP.md`) only when there is no glossary for that role, when the first term is resolved.

## During the session

### Challenge against the glossary

When the user uses a term that conflicts with the existing language in `GLOSSARY.md`, call it out immediately. "Your glossary defines 'cancellation' as X, but you seem to mean Y. Which is it?"

### Sharpen fuzzy language

When the user uses vague or overloaded terms, propose a precise canonical term. "You're saying 'account': do you mean the Customer or the User? Those are different things."

When a generic noun would name different concepts within the same bounded context, qualify it with the concept that owns it. For example, use **Order status** and **Payment status** when both kinds of status exist in one context. A context already distinguishes terms used in separate bounded contexts, so don't add automatic context qualifiers there. Keep established core concepts under their bare names, such as **Order** and **Customer**.

### Discuss concrete scenarios

When domain relationships are being discussed, stress-test them with specific scenarios. Invent scenarios that probe edge cases and force the user to be precise about the boundaries between concepts.

### Cross-reference with code

When the user states how something works, check whether the code agrees. If you find a contradiction, surface it: "Your code cancels entire Orders, but you just said partial cancellation is possible. Which is right?"

### Update GLOSSARY.md inline

When a term is resolved, update the glossary chosen above. Don't batch these up: capture them as they happen. Use the format in [GLOSSARY-FORMAT.md](./GLOSSARY-FORMAT.md).

`GLOSSARY.md` should be totally devoid of implementation details. Do not treat `GLOSSARY.md` as a spec, a scratch pad, or a repository for implementation decisions. It is a glossary and nothing else.

### Offer ADRs sparingly

Only offer to create an ADR when all three are true:

1. **Hard to reverse**: the cost of changing your mind later is meaningful
2. **Surprising without context**: a future reader will wonder "why did they do it this way?"
3. **The result of a real trade-off**: there were genuine alternatives and you picked one for specific reasons

If any of the three is missing, skip the ADR. Use the format in [ADR-FORMAT.md](./ADR-FORMAT.md).

When revisiting an existing ADR, use the [decision lifecycle](./ADR-FORMAT.md#decision-lifecycle) to determine which decision governs and record any approved change.
