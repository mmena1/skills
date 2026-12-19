---
name: setup-skills
description: "Configure or migrate a target repository for these engineering skills: set up its issue tracker workflow, triage label vocabulary, and domain doc layout."
disable-model-invocation: true
triggers:
  - user
---

# Setup Skills

Configure the target repository after this skill collection has been installed. This workflow is not an installation mechanism.

Scaffold the per-repository configuration that the engineering skills assume:

- **Issue tracker**: where issues live and how implementation readiness, parent lookup, claiming, resolution, reconciliation, and frontier promotion work (GitHub by default; local markdown is also supported out of the box)
- **Triage labels**: the strings used for the five canonical triage roles
- **Domain docs**: where the glossary and ADRs live, and the consumer rules for reading them

This is a prompt-driven skill, not a deterministic script. Explore, present what you found, confirm with the user, then write.

When a publication skill applies `setup-skills` for its GitHub destination preflight only, run the [bundled preflight](./issue-tracker-github.md#github-destination-preflight) in full. Use the project's tracker guide for settings such as its configured repository. The bundled preflight governs even when the project guide contains its own preflight. Return the verified destination or pause without publication writes and report the reason. Tracker configuration stays in the setup workflow below.

## Required implementation-workflow capabilities

This is the one canonical list of capabilities a complete `docs/agents/issue-tracker.md` defines. It is the union of what `/to-tickets`, `/implement`, and `/reconcile` require from the tracker. The exploration check and the post-write validation both use this list, so check every entry each time; never stop at the first gap.

- **Implementation-ready state**: the label or status that marks an open, unblocked, unclaimed implementation ticket as executable.
- **Planned/non-ready state**: the explicit state, or the explicit absence of the ready state, that every blocked or otherwise non-executable ticket has.
- **Direct parent or spec lookup**: how to follow a ticket to its governing parent or spec and read its approval.
- **Canonical blocker checks**: which blocker references are canonical (native dependencies or exact `Blocked by` references, and the fallback when native data is unavailable) and the rule that every blocker must be resolved.
- **Direct dependent discovery**: how to enumerate the resolved trigger's direct open downstream dependents through canonical dependency references, independently of ready markers or titles, with native data taking precedence over fallback text.
- **Affected reconciliation scopes**: how to resolve each dependent's own authority, select the trigger's normal scope and each valid dependent's scope, deduplicate those scopes, and confine readiness mutations to them without recursive dependency traversal. Retain the full trusted standalone set when that scope is selected; parent-only trackers never gain standalone authority. Preserve mapped non-agent triage states in every selected scope.
- **Claim and assignment semantics**: how a ticket is claimed or assigned so it leaves the frontier.
- **Resolution and resolved-state verification**: how a ticket is resolved, and how a later step verifies the resolved state before acting on it.
- **Deterministic child/sibling enumeration and ordering**: how to enumerate every implementation child or sibling of a parent, and the order to use.
- **Idempotent ready-state mutation**: how readiness is set or removed, changing only states that differ, so a rerun with unchanged tracker state makes no writes.
- **Frontier promotion**: when unblocked, unclaimed tickets are promoted to ready and blocked or claimed tickets are demoted.
- **`/reconcile` contract**: how `/reconcile <ticket-ref>` validates a resolved trigger and recomputes every independently validated affected frontier, reports authority failures, and makes no writes for an open trigger.

## Process

### 1. Explore

Look at the current repo to understand its starting state. Read whatever exists; don't assume:

- `git remote -v`: which repositories do the fetch and push remotes name? Use Git's output in ordinary checkouts and linked worktrees.
- Supported instruction files at the repository root, especially `AGENTS.md` and `CLAUDE.md`: which already exist, and does one already contain an `## Agent skills` section?
- Domain configuration in `docs/agents/domain.md`, root `GLOSSARY.md` and `GLOSSARY-MAP.md`, possible legacy `CONTEXT.md` and `CONTEXT-MAP.md`, and the files a map identifies as per-context glossaries. Classify legacy candidates as described in Section C. Read ADRs at their configured locations or under `docs/adr/` and `src/*/docs/adr/`.
- Representative domain models and workflows. Look for concepts with different meanings, lifecycles, or business rules in different parts of the repo, and for shared meanings and rules across workflows. Assess these signals independently of programming language, package manager, package boundaries and counts, and deployment topology. Record what supports one domain language or distinct bounded contexts, and where the evidence is inconclusive, for Section C.
- `docs/agents/`: does this skill's prior output already exist?
- `.scratch/`: a sign that a local-markdown issue tracker convention is already in use
- Is the `triage` skill installed? (a `triage` skill folder alongside this one, or `triage` in your available skills.) This decides whether Section B runs at all.

When `docs/agents/issue-tracker.md` already exists, identify its tracker choice, custom state names, commands, fallbacks, and user-authored notes. Then check it against every entry in the required implementation-workflow capabilities above, not only the first gap you notice, and record the complete set of missing capabilities. Template wording that clarifies an existing capability without adding one, such as the multi-ticket PR/merge handoff, is not a missing capability: a tracker without it stays current, and the clarification is only an optional refresh. The optional branch-satisfied blockers operation is not a required capability either: a tracker without it, including the local Markdown template and an existing GitHub configuration, stays current, so never report its absence as a gap; offering it to a GitHub tracker is only an optional refresh. When the file names the operation but omits any of its conditions, that incomplete operation is a remaining gap: propose completing it from the GitHub seed or removing it, because an incomplete copy grants nothing and `/implement` ignores it. Finally, classify its standalone authority mode, judged by what the file states in its own vocabulary:

- **Parent-only (current)**: the file states that standalone authority is unsupported, or that every implementation ticket has or requires a parent/spec. This is a complete, current contract. It needs no Agent Brief rule; never propose one for it.
- **Standalone-capable (current)**: the file defines the complete Agent Brief rule: completeness, trusted sources and their verification, precedence, and fail-closed parent handling.
- **Retired (stale)**: the file defines the retired record contract, recognizable by a required `## Standalone implementation authority` comment and its upstream approval values.
- **Incomplete (stale)**: the file claims standalone support for parentless tickets without the complete Agent Brief rule.
- **Undeclared (stale)**: the file states neither mode.
- **Ambiguous (stale)**: the file states both modes.

Also scan the file for **legacy spec terminology**: the former names of the spec, `PRD`, `PRD.md`, and `to-prd`. The artifact `/to-spec` produces is a spec, named by the spec naming convention: a remote tracker's spec issue title starts with `Spec: ` followed by the spec name, and the local markdown tracker's spec is always `.scratch/<feature-slug>/spec.md`. A file that still uses a legacy term for the current artifact has a spec naming gap. It is a stale wording gap, not a missing capability, and it is separate from the standalone authority mode.

An older contract that refreshes only the trigger's normal scope is missing affected reconciliation scopes even if it already has a `/reconcile` paragraph. Direct dependent discovery and the expanded reconciliation contract must migrate together. Check native discovery and fallback precedence, each dependent's own approval or complete trusted Agent Brief, scope deduplication, held triage states in both branches, read versus mutation boundaries, direct-only traversal, deterministic frontiers, and idempotence. A dependency never supplies parent authority.

### 2. Present findings and ask

Summarise what's present and what's missing. Then take the sections in order. One section, one answer, then the next.

Lead each section with the recommended answer so the user can accept it in a word. Give a one-line explainer only when the choice genuinely branches. Skip questions that exploration already settled.

**Section A: Issue tracker.**

> Explainer: The "issue tracker" is where issues live for this repo. Skills like `to-tickets`, `triage`, and `to-spec` read from and write to it. They need to know whether to call `gh issue create`, write a markdown file under `.scratch/`, or follow some other workflow you describe. Pick the place you actually track work for this repo.

Default posture: these skills were designed for GitHub. If a `git remote` points at GitHub, propose that. Otherwise (or if the user prefers), offer:

- **GitHub**: issues live in the repo's GitHub Issues (uses the `gh` CLI)
- **Local markdown**: issues live as files under `.scratch/<feature>/` in this repo (good for solo projects or repos without a remote)
- **Other** (Jira, Linear, etc.): ask the user to describe the workflow in one paragraph; the skill will record it as freeform prose

Record the choice in `docs/agents/issue-tracker.md`. The GitHub template carries a "PRs as a request surface" flag, defaulted **off**. Leave it off and don't raise it: a user who wants external PRs in the triage queue can flip the flag in the file later.

If an existing tracker file already makes the choice clear, treat this as a migration instead of configuration. Preserve the tracker choice and every customization, show additions for every missing capability, any standalone authority replacement, and any legacy spec terminology rewrite, and do not ask the user to choose the tracker again.

For the GitHub choice, apply [GitHub destination preflight](./issue-tracker-github.md#github-destination-preflight) now, including when the existing GitHub guide otherwise appears current. Verify the intended repository before proposing changes or validating existing setup. An explicit destination works without a GitHub remote. When the target is missing or ambiguous, ask which repository the user intends to track issues in. When the lookup fails or returns a different identity, report the reason and pause setup. Local Markdown and other trackers skip the GitHub preflight.

**Section B: Triage label vocabulary.** Skip this section entirely if the `triage` skill isn't installed (exploration told you), since an uninstalled skill needs no labels.

If it is installed, ask exactly one question:

> Do you want to keep the default triage labels? (recommended: **yes**)

The defaults are the five canonical roles, each label string equal to its name: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`. On **yes**, write them as-is. Only if the user says no, usually because their tracker already uses other names (e.g. `bug:triage` for `needs-triage`), collect the overrides so `triage` applies existing labels instead of creating duplicates.

**Section C: Domain docs.** Use the domain evidence recorded in exploration. If a layout is already configured in the domain guide or established by existing glossary files, retain it, including glossary links and ADR locations. Handle legacy names through Glossary migration below.

For a new layout:

- When the evidence supports one domain language, use the **single-context** default with a root `GLOSSARY.md` and proceed to the draft in step 3.
- When the evidence supports distinct bounded contexts, explain what distinguishes their domain languages, offer **multi-context** with a root `GLOSSARY-MAP.md` linking to per-context `GLOSSARY.md` files, and confirm which layout the user wants before applying it.
- When the evidence is inconclusive, explain what is unclear. Ask the user to clarify if the answer could change the layout. Otherwise use the single-context default.

Use existing ADR locations for either layout. For a new ADR location, follow the domain template.

**Glossary migration.** Classify each legacy candidate before offering a rename. Read its contents for domain vocabulary and definitions, or for a map of bounded contexts and their glossaries. Check its purpose against the configured domain-doc references and relevant incoming links and symlinks. In particular, resolve existing supported instruction files to check whether they use the candidate as their target. A name or link from the domain guide is evidence to check against the contents and actual use.

- Keep instruction-only and mixed-purpose files at their current paths, including their instruction symlinks. If evidence is missing or conflicting, report the path and the reason and ask the user to clarify before proposing any affected rename or reference edit. A map migration includes checking each linked context document independently. Hold the affected map and context renames and reference edits if an entry is ambiguous, serves as instructions, or cannot be resolved.
- Offer an in-place rename only for confirmed glossary material with a free destination. If a `GLOSSARY` file already exists beside its genuine legacy twin, show both, report the duplicate, and let the user decide. Preserve both files. Check destinations for the map and each linked context to be renamed, and hold the affected map migration when any destination is occupied.
- List the exact renames and affected references before asking for explicit confirmation. The rename may include confirmed legacy map entries. Update only affected path references in the map and references known to have been written by setup in the `## Agent skills` block of the selected instruction file or in `docs/agents/domain.md`. Before proposing a migration that would update the selected block through a symlink, establish and show its target and the exact reference edit as described in step 4. If either is unclear, ask before proposing the affected migration. Report all other relevant references, including those of uncertain authorship, and leave them in place.
- After confirmation, check that the source paths, references, and destination availability still match the approved plan. Use `git mv` (or a plain rename outside Git) to rename the confirmed files in place and preserve their contents except for the listed map path edits. Apply only the confirmed reference edits to the listed files. If the plan changed or would write to a path outside the approved scope, ask before proceeding.
- If the user declines, leave filenames, contents, references, and symlinks as they are. Genuine legacy glossaries remain usable through the fallback. Migration never creates glossary compatibility symlinks.

### 3. Confirm and edit

Show the user a draft of:

- The `## Agent skills` block to add to the selected existing instruction file, or to `AGENTS.md` when none exists (see step 4 for selection rules)
- The contents of `docs/agents/issue-tracker.md`, `docs/agents/domain.md`, and `docs/agents/triage-labels.md` (the last only when `triage` is installed)
- Any glossary migration renames and reference updates, as a separate list of old and new paths for explicit confirmation under Section C

Let them edit before writing.

For GitHub, include the verified GitHub destination in the draft. A missing or nonmatching destination line and absent or incomplete publication safeguards are migration gaps. Include the fixes in the migration diff, using the GitHub seed and preserving custom instructions. If the user changes the proposed destination, verify the replacement before writing and show the updated draft.

For a migration, show only the proposed changes to `docs/agents/issue-tracker.md` as a diff before any edit. One diff adds every missing capability from the exploration check. When the file defines the retired standalone record contract, the diff replaces only its standalone authority wording (the authority rule, the record and its verification text) and its `/reconcile` contract and standalone reconciliation wording with the Agent Brief equivalents from the matching seed template, adapted to the file's vocabulary. When its standalone authority is incomplete, the diff adds the missing Agent Brief wording from the matching seed template. When it is undeclared, the diff adds the matching seed template's standalone authority statement; for an Other tracker, ask the user whether parentless implementation tickets are supported first. When it is ambiguous, ask the user which mode applies, and the diff removes the other mode's wording. Do not re-propose configuration that already exists. When the file contains legacy spec terminology, the same diff proposes rewriting it to the spec naming convention for the file's tracker, adapted to its vocabulary. The rewrite changes only the legacy terms and the wording that names or locates the spec, so every other customization stays untouched. It renames nothing in the target repository: existing spec files and issues keep their names, and explicit `Parent:` paths and references keep them resolvable. Do not rewrite legacy terms that the file uses to document an existing spec's name on purpose; ask the user when a mention is ambiguous. When no gaps remain, including the GitHub destination and publication safeguards when applicable, the file contains no legacy spec terminology, and it already states a current standalone authority mode, parent-only or standalone-capable, report that it is already up to date and make no edits.

### 4. Write

**Pick the file to edit:**

- Preserve an existing supported instruction file. If exactly one of `AGENTS.md` or `CLAUDE.md` exists, edit that file.
- If both exist and one already contains the `## Agent skills` block, update that file.
- If both exist without the block, use `AGENTS.md` as the cross-harness default.
- If neither exists, create `AGENTS.md`.

Do not create or prefer `CLAUDE.md` merely because of historical harness behavior. Do not replace an existing supported instruction file with a new one.

In tracker migration mode, edit only `docs/agents/issue-tracker.md`. Limit the confirmed diff to GitHub destination and publication safeguards when applicable, missing implementation-workflow capabilities, legacy spec terminology, and stale standalone authority wording. The stale authority changes cover the retired standalone record's authority and `/reconcile` wording, an incomplete Agent Brief rule, an undeclared mode, or the losing side of an ambiguous one. Preserve every existing tracker customization and unrelated line. Leave the instruction file, domain configuration, and triage labels unchanged unless the user separately asks to reconfigure them. A confirmed glossary migration (Section C) is such a request, limited to the renames and name updates it lists.

If an `## Agent skills` block already exists in the chosen file, update its contents in-place rather than appending a duplicate. Don't overwrite user edits to the surrounding sections.

If the selected instruction file is a symlink, resolve its target before drafting the edit. Show the target path, any other supported instruction files that share it, and the exact scope of the edit. Apply only the edit authorized for that target. Recheck that the link still resolves to the approved target, then edit the target in place, preserving its path, other contents, and all existing instruction links. If the target cannot be resolved to a regular file or the authorization for that path or edit is unclear, leave it untouched and ask. Approval of a glossary migration covers only its listed renames and reference edits. Get separate authorization for any other change to the `## Agent skills` block.

The block:

```markdown
## Agent skills

### Issue tracker

[one-line summary of where issues are tracked]. See `docs/agents/issue-tracker.md`.

### Triage labels

[one-line summary of the label vocabulary]. See `docs/agents/triage-labels.md`.

### Domain docs

[one-line summary of layout: "single-context" or "multi-context"]. See `docs/agents/domain.md`.
```

Include the `### Triage labels` sub-block, and write `docs/agents/triage-labels.md`, only when `triage` is installed and Section B ran. When it isn't, both are omitted.

Then write the docs files using the seed templates in this skill folder as a starting point:

- [issue-tracker-github.md](./issue-tracker-github.md): GitHub issue tracker
- [issue-tracker-local.md](./issue-tracker-local.md): local-markdown issue tracker
- [triage-labels.md](./triage-labels.md): label mapping (only if `triage` is installed)
- [domain.md](./domain.md): seed for new domain doc guidance. Use the layout and paths from Section C and retain any existing configuration.

For "other" issue trackers, write `docs/agents/issue-tracker.md` from scratch using the user's description.
Define every entry in the required implementation-workflow capabilities above. Also state its standalone authority mode: parent-only, or standalone-capable with the complete Agent Brief rule from the GitHub seed adapted to that tracker. Tracker-specific commands and state names belong in that file so `/implement` and `/reconcile` do not need tracker-specific branches.

For GitHub setup, record the canonical destination returned by the preflight.

For a migration, apply the confirmed tracker diff in place within the migration limits above.

When direct dependent discovery or affected reconciliation scopes are missing, add their tracker-specific operations and update the existing `/reconcile` and resolution/frontier wording needed to use them in the same migration diff. Preserve commands, custom state names, fallback conventions, notes, and the configured authority mode. A parent-only tracker still rejects parentless dependents; do not add an Agent Brief rule or standalone support. Show this complete diff in step 3 before writing, then recheck every capability and the authority mode after the edit.

### 5. Validate

After writing `docs/agents/issue-tracker.md`, re-read the file from disk and validate it against every entry in the required implementation-workflow capabilities. Judge each capability by what the file defines in its own vocabulary, not by matching the seed template's wording.

Also rescan it for legacy spec terminology; any remaining use of a legacy term for the current artifact is a remaining gap.

Also classify its standalone authority mode again. A parent-only or standalone-capable mode is valid; a retired, incomplete, undeclared, or ambiguous mode is a remaining gap.

Validate the expanded reconciliation behavior as well as capability presence: direct-dependent discovery and the existing `/reconcile` contract must agree on native/fallback precedence, dependent authority, selected-scope boundaries, held states in both authority branches, and readiness-only idempotent mutations. A new discovery paragraph beside an unchanged trigger-only reconciliation contract is still incomplete.

If any capability is still missing, report the setup or migration as incomplete and name each remaining missing capability. Never report it as complete while a gap remains.

When the file was already up to date and no edit was made, the exploration check is this validation.

For GitHub, validation also requires the successful read from the preflight and an on-disk tracker guide with the matching canonical destination and publication safeguards. Report a missing or conflicting destination or safeguards as incomplete.

After a glossary migration, verify the approved paths and reference edits and that the renamed documents have no other content changes. After editing a symlinked instruction file, verify that its instruction links still resolve to the same target and that only the approved lines changed.

### 6. Done

Only after validation passes, tell the user the setup or migration is complete and which engineering skills will now read from these files. Mention they can edit `docs/agents/*.md` directly later; re-run this skill when a downstream skill reports that an older configuration is missing a required contract, or when they want to switch issue trackers or restart from scratch.
