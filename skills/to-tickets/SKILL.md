---
name: to-tickets
description: Break a plan, spec, or the current conversation into tracer-bullet tickets with declared blocking edges, published as text edges locally or native blocking links on a real tracker.
disable-model-invocation: true
triggers:
  - user
---

# To Tickets

Break a plan, spec, or conversation into a set of **tickets**: tracer-bullet vertical slices, each declaring the tickets that **block** it.

The issue tracker and triage label vocabulary should have been provided to you. Require `docs/agents/issue-tracker.md` to define implementation-ready and planned states, canonical blocker checks, and frontier promotion. If the file is missing or predates that contract, tell the user to run `/setup-skills` to configure or migrate it, then stop.

## Process

### 1. Gather context

For GitHub, run the GitHub destination preflight in `docs/agents/issue-tracker.md` before resolving issue references for the batch or making publication writes. If the guide lacks that section, apply `setup-skills` for its GitHub destination preflight only, using this project's tracker settings. Use the verified repository to resolve bare issue references.

Work from whatever is already in the conversation context. If the user passes a reference (a spec path, an issue number or URL) as an argument, fetch it and read its full body and comments. A spec published by `to-spec` is an issue titled `Spec: <name>` on a remote tracker, or `.scratch/<feature-slug>/spec.md` on the local markdown tracker. A spec published earlier under another name stays resolvable by its exact reference.

If the source is a spec with an `Implementation Decisions` section that proposes modules, require an **Approved** verdict from `/design-review` before drafting or publishing tickets. If that verdict is absent or is **Rework**, stop and send the spec back through `/design-review`. This gate keeps `ready-for-agent` reserved for executable tickets.

Classify the source separately from the tickets' governing authority. A source issue becomes a governing parent/spec only when its full body and comments establish the approval required by the upstream workflow and it governs the proposed slices. Approval of the breakdown alone does not approve the source as a parent/spec. An informational, unapproved, missing, or unresolvable source grants no parent authority: on a standalone-capable tracker, draft standalone follow-ups with an informational `## Source` reference, and report any source lookup or approval gap. Use only verified context to draft them; when the available context cannot support a complete brief, stop rather than invent requirements. The spec design-review gate above still applies.

This classification applies to publishing new follow-ups. A ticket's already-declared direct or native parent continues to fail closed when unapproved, missing, or unresolvable; never remove or reclassify that parent to obtain standalone authority.

### 2. Explore the codebase (optional)

If you have not already explored the codebase, do so to understand the current state of the code. Ticket titles and descriptions should use the project's domain glossary vocabulary, and respect ADRs in the area you're touching.

Look for opportunities to prefactor the code to make the implementation easier. "Make the change easy, then make the easy change."

### 3. Draft vertical slices

Break the work into **tracer bullet** tickets.

<vertical-slice-rules>

- Each slice cuts a narrow but COMPLETE path through every layer (schema, API, UI, tests): vertical, NOT a horizontal slice of one layer
- A completed slice is demoable or verifiable on its own
- Each slice is sized to fit in a single fresh context window
- Any prefactoring should be done first

</vertical-slice-rules>

Give each ticket its **blocking edges**: the other tickets that must complete before it can start. A ticket with no blockers can start immediately.

**Wide refactors are the exception to vertical slicing.** A **wide refactor** is one mechanical change (rename a column, retype a shared symbol) whose **blast radius** fans across the whole codebase, so a single edit breaks thousands of call sites at once and no vertical slice can land green. Don't force it into a tracer bullet; sequence it as **expand–contract**. First expand: add the new form beside the old so nothing breaks. Then migrate the call sites over in batches sized by blast radius (per package, per directory), each batch its own ticket blocked by the expand, keeping CI green batch to batch because the old form still exists. Finally contract: delete the old form once no caller remains, in a ticket blocked by every migrate batch. When even the batches can't stay green alone, keep the sequence but let them share an integration branch that all block a final integrate-and-verify ticket; green is promised only there.

### 4. Quiz the user

Present the proposed breakdown as a numbered list. For each ticket, show:

- **Title**: short descriptive name
- **Blocked by**: which other tickets (if any) must complete first
- **What it delivers**: the end-to-end behaviour this ticket makes work

Ask the user:

- Does the granularity feel right? (too coarse / too fine)
- Are the blocking edges correct: does each ticket only depend on tickets that genuinely gate it?
- Should any tickets be merged or split further?

Iterate until the user approves the breakdown.

### 5. Publish the tickets to the configured tracker

Publish the approved tickets. **How** depends on the tracker `/setup-skills` configured; the tickets are the same either way, only the shape of the blocking edges changes:

- **Local files**: write one file per ticket under `.scratch/<feature-slug>/issues/<NN>-<slug>.md`, numbered from `01` in dependency order (blockers first). Each file's "Blocked by" lists the numbers or titles it depends on. Use the per-ticket file template below: one ticket per file, never a single combined file.
- **A real issue tracker (GitHub, Linear, etc.)**: publish one issue per ticket in dependency order so blocking edges can reference real identifiers. Use native blocking relationships as the canonical gate where the tracker supports them; use body text only as the configured fallback.

For GitHub, confirm that the destination verified in step 1 still matches the user's intent before the first write. If the intended destination changed, repeat the GitHub destination preflight and recheck the approved source and relationships for that destination. Use the verified repository explicitly for issue creation and all related operations for this batch, including the initial frontier.

On a real tracker, publish every ticket without a parent/spec only after the user has approved the proposed breakdown, using the parentless issue template below: a complete Agent Brief as `docs/agents/issue-tracker.md` defines it, followed by the blocking references. That issue-body brief is the ticket's standalone implementation authority, so write no separate authority comment. On GitHub, the brief is trusted only when the publishing account is a human with effective repository permission `write` (including `maintain`) or `admin`; verify this with the tracker's permission check. `author_association` is supplemental context only. If permission is missing or cannot be verified, still publish the approved tickets, but report that standalone authority was not established for those issues and keep every one of them out of the frontier below, in the planned or non-ready state, even when it is unblocked. Tickets with a parent/spec keep the issue template and their parent's approval; never infer authority from a ready label. When `docs/agents/issue-tracker.md` states that standalone authority is unsupported, as the local-markdown tracker does, every ticket gets its parent/spec: never use the parentless template or add an Agent Brief there, and if no approved parent/spec exists, stop and ask for one instead of publishing parentless tickets.

For an approved, resolvable governing spec that is not a tracker issue, such as a local spec file, use a direct `## Parent` spec reference as the normal authority mechanism, including on GitHub when native sub-issues are supported. Read the referenced spec and verify its approval before publishing. This is not a native-operation fallback and requires no synthetic parent issue. A governing spec reference that is unapproved, missing, or unresolvable fails closed; never reclassify it as informational or downgrade its tickets to standalone authority.

For each ticket whose verified, approved governing parent is an issue on that tracker, use the native sub-issue operation defined in `docs/agents/issue-tracker.md` when that capability is available, and verify the resulting parent relationship. On GitHub, native linking requires a governing GitHub issue. Use the configured parent-reference fallback for issue parents only when native sub-issue support is confirmed unavailable. Permission, API, validation, network, and other operational failures are failures, not evidence that the capability is unavailable. Stop publication before frontier promotion on a native-operation or verification failure and report the failed operation, error, every issue already created, and which parent relationships are confirmed or unverified. Do not silently fall back or claim a relationship or fallback succeeded. An informational source gets only the `## Source` reference, never a native parent link or a governing `## Parent` reference.

After every ticket and blocking edge exists, compute the initial **frontier**: every open, unblocked, unclaimed ticket whose authority is established. A parentless ticket qualifies only when its issue-body brief is trusted, so an untrusted publishing account leaves no parentless ticket ready. Put only frontier tickets in the implementation-ready state configured by `docs/agents/issue-tracker.md`. Put blocked tickets in that tracker's configured planned or non-ready state. For a purely linear chain, only the first ticket begins ready.

Do not close or edit the governing parent's body or approval record. Creating the approved native sub-issue relationships is the parent update this publication step authorizes.

<local-ticket-template>

# <NN>: <Ticket title>

**Parent:** ../spec.md

**What to build:** the end-to-end behaviour this ticket makes work, from the user's perspective, not a layer-by-layer implementation list.

**Blocked by:** the numbers/titles of the tickets that gate this one, or "None (can start immediately)".

**Status:** <ready-for-agent when Blocked by is None; planned otherwise>

- [ ] Acceptance criterion 1
- [ ] Acceptance criterion 2

</local-ticket-template>

Use this issue template for a ticket with a parent/spec. Put the canonical issue reference or direct spec path for the verified, approved governing parent/spec on the first line under `## Parent`. Use the referenced issue's verified tracker title as single-line display text and escape Markdown formatting as needed. Omit the title line for a direct spec path or when the issue title could not be verified.

<issue-template>

## Parent

<parent reference>

Title: <verified issue title>

## What to build

The end-to-end behaviour this ticket makes work, from the user's perspective, not layer-by-layer implementation.

## Acceptance criteria

- [ ] Criterion 1
- [ ] Criterion 2

## Blocked by

- A reference to each blocking ticket, or "None (can start immediately)".

</issue-template>

Use this parentless issue template for a ticket without a parent/spec:

<parentless-issue-template>

## Agent Brief

**Category:** bug / enhancement
**Summary:** one-line description of the end-to-end behaviour this ticket makes work

**Current behavior:**
What happens now, the status quo this ticket builds on.

**Desired behavior:**
What should happen once the ticket is done, from the user's perspective, including edge cases and error conditions.

**Key interfaces:** (optional)
- A type, signature, or config shape that changes, and why

**Acceptance criteria:**
- [ ] Criterion 1
- [ ] Criterion 2

**Out of scope:**
- Adjacent work this ticket must not take on, including work owned by other tickets in the breakdown

## Blocked by

- A reference to each blocking ticket, or "None (can start immediately)".

</parentless-issue-template>

When a standalone follow-up has an informational source, append this section outside its Agent Brief. Use the source issue's canonical tracker reference when the issue can be resolved. Apply the same title rule as for `## Parent`. Omit the section when there is no source reference:

```markdown
## Source

Informational source: <issue reference>. This reference grants no governing parent authority.

Title: <verified issue title>
```

In either form, avoid specific file paths or code snippets: they go stale fast. Exception: if a prototype produced a snippet that encodes a decision more precisely than prose can (state machine, reducer, schema, type shape), inline it and note briefly that it came from a prototype. Trim to the decision-rich parts, not a working demo, just the important bits.
