---
name: implement
description: "Implement one approved issue or spec through verification, fixed-point review, commit, and tracker closeout."
disable-model-invocation: true
triggers:
  - user
---

# Implement

Implement exactly one approved issue or spec. The requested issue defines delivery scope and uses either its directly referenced approved parent/spec for architectural authority or, on a tracker that supports standalone authority, the issue itself when it carries a complete, trusted Agent Brief as `docs/agents/issue-tracker.md` defines.

This is a self-contained worker. Finish the ticket through commits, review, and tracker closeout, but never pull downstream tickets into the change. A parallel orchestrator must give each worker one ticket and an isolated working copy; frontier selection and scheduling stay outside this skill.

Sequential runs for different tickets on one existing non-default branch are supported. Each run keeps its own `BASELINE`, start gates, claim, review cycle, commits, and closeout, and `/write-pr` can later prepare one pull request for every ticket implemented on the branch.

This skill consumes the working copy it is started in, which may have a detached HEAD. It never creates, replaces, switches to, or cleans up worktrees or other working copies, and it does not ask the user to do so as part of its normal flow. Creating, isolating, and disposing of that working copy belongs to the harness or orchestrator that launched it.

## 1. Resolve the work and its authority

Read the repository instructions first. Then read `docs/agents/issue-tracker.md`, `docs/agents/domain.md` when present, the applicable `GLOSSARY.md`, and ADRs governing the area. When `GLOSSARY.md` is absent, use the legacy `CONTEXT.md` only if it clearly serves solely as a glossary. Check its contents, configured domain references (including `docs/agents/domain.md` when present), and relevant incoming links and symlinks, including where `AGENTS.md` or `CLAUDE.md` symlinks resolve.

For a ticket-driven run, require `docs/agents/issue-tracker.md` to define all six implementation operations: implementation-ready state, direct parent or spec lookup, blocker checks, claim, resolve, and frontier promotion. If the file is missing or predates this contract, stop and tell the user to re-run `/setup-skills` to migrate it. Do not infer missing tracker behavior. The tracker's standalone authority mode matters only for a parentless ticket, as below; a parent-backed ticket never depends on it, even when that configuration is stale.

Resolve the user's reference through the configured tracker workflow. For a ticket:

- Fetch its current body with author identity, comments with author identity and creation time, state, labels or status, blockers, and parent relationship.
- If the issue declares a direct parent/spec or has a native parent, follow it and read it completely, including its approval record. For a direct `## Parent` section, resolve the canonical issue reference or spec path, including older reference-only sections. Ignore any separate `Title:` line, even if it contains another issue reference. A `## Parent` section without a usable issue reference or spec path is an unresolvable parent declaration. A missing, unapproved, or unresolvable parent fails closed; never fall back to standalone authority, even when the issue carries an Agent Brief.
- If it has no parent/spec declaration and no native parent, apply the standalone authority mode `docs/agents/issue-tracker.md` states:
  - **Parent-only**: the file states that standalone authority is unsupported, or that every implementation ticket has or requires a parent/spec. Stop and report that this tracker requires a parent/spec and the ticket has none. Do not look for an Agent Brief, add one, or send the user to `/setup-skills`; the fix is to give the ticket its governing parent/spec.
  - **Stale**: the file still defines the retired standalone authority comment record (a `## Standalone implementation authority` comment), claims standalone support without the complete Agent Brief rule (completeness, trusted sources, precedence, and fail-closed parent handling), states no mode at all, or states both modes. Stop and tell the user to re-run `/setup-skills` to migrate it; do not guess which rule applies.
  - **Standalone-capable**: the file defines the complete Agent Brief rule. Resolve the issue's Agent Brief as that file defines: the newest complete trusted brief comment when one exists, otherwise the complete trusted issue-body brief. A brief is trusted only when its author (the comment author, or the issue author for the body) is a human account with effective `write` (including `maintain`) or `admin` repository permission; reject bots, lower permissions, and permission lookups that fail. `author_association` is supplemental context only. Recognize a brief by its completeness and author, never by a `/triage` disclaimer or other workflow marker. The issue is standalone-authoritative only when that brief exists and the issue is in the implementation-ready state, or in the branch-local readiness step 2 defines when every open blocker is branch-satisfied; the ready label alone, an incomplete or untrusted brief, conversation history, or a historical standalone authority comment is not authority.
- Treat the issue's acceptance criteria and boundaries as scope. For parent-backed work, treat the approved parent/spec as authority for architecture, public seams, and settled decisions. For standalone work, the resolved Agent Brief is the authority; do not require or invent a synthetic spec.

For a directly requested spec, read the complete spec and its approval record. If a required source cannot be resolved unambiguously, stop before making changes and report exactly what is missing.

## 2. Pass the start gates

Before any write to the tracker or worktree:

1. Verify either that the governing parent/spec carries the approval required by the upstream workflow, or, on a standalone-capable tracker, that the parentless issue carries the complete, trusted Agent Brief required by `docs/agents/issue-tracker.md` and is in the implementation-ready state or its branch-local equivalent below. A user override of the ticket-state gate below waives neither that brief nor the implementation-ready state standalone authority requires.
2. For a ticket, verify it is open, every blocker is resolved, and it is in the implementation-ready state defined by `docs/agents/issue-tracker.md`. A user may explicitly override a failed ticket-state gate.

   When `docs/agents/issue-tracker.md` defines the optional branch-satisfied blockers operation, an open blocker may instead be satisfied for this run only, exactly as that operation defines:
   - Validate each direct open blocker against the current `HEAD` before any write. When any condition fails, stop and report the blocker, the failed condition, and the commits involved; do not repair or re-implement the blocker.
   - Branch satisfaction substitutes only for the blockers it validates; every other gate in this step applies unchanged. The implementation-ready state is evaluated as `/reconcile` would classify the ticket if its branch-satisfied blockers were closed, never more broadly, for parent-backed and standalone tickets alike.
   - Branch satisfaction is a run-local fact: write nothing for it beyond the normal claim and closeout, so the run never adds the implementation-ready label to any issue and never changes a blocker.
   - Keep each validated blocker, its commits, and its evidence source for the closeout.

   A tracker without the operation keeps the default gate: every blocker must be closed. When the file names the operation but omits any of its conditions, ignore it, keep that default gate, and report the incomplete operation so the user can complete or remove it with `/setup-skills`. Its absence is not a stale configuration, so do not send the user to `/setup-skills` for it. The user override of a failed ticket-state gate remains available and unchanged.
3. Require `git status --porcelain` to be empty. Continue from a dirty worktree only when the user explicitly authorizes that exact starting state.
4. Capture `git rev-parse HEAD` as `BASELINE`. Keep this exact commit SHA fixed for the whole run.
5. Apply the `implementation-review` skill's reviewer preflight by name, with both Standards and Spec required. It checks fresh-context support and reviewer authorization after the authority and ticket-state gates and before any branch creation, claim, or file change. When the preflight stops the run, stop with no tracker or working-copy write. Otherwise continue and carry both reviewer preflight outcomes to the closeout report.
6. Resolve the repository's default branch before changing the worktree or tracker. Use this chain: the local symbolic remote `HEAD` for the repository's configured primary remote; the provider/tracker's authoritative default branch (for GitHub, `gh repo view --json defaultBranchRef --jq '.defaultBranchRef.name'`); the repository's explicitly documented default branch; then stop if none resolves. A failed or empty provider lookup proceeds to the next fallback; it does not weaken the stop condition. Then inspect the current branch with `git branch --show-current`. When it prints nothing, HEAD is detached only if `git symbolic-ref -q HEAD` fails.
   - If the current branch is the default branch, create and switch to a new branch following the repository's naming and branching conventions before claiming, editing, or committing; never commit implementation work on a default branch such as `main` or `master`.
   - If HEAD is detached, as in an isolated working copy a harness or orchestrator provided, it is a valid starting state. Before claiming, editing, or committing, create and switch to a new implementation branch at `BASELINE` (for example, `git switch -c <branch>`) following the repository's naming and branching conventions, without asking the user for permission. `BASELINE` stays the commit the run started from, so `<BASELINE>...HEAD` still contains exactly the ticket's work.
   - If the current branch is any other non-default branch, continue on it.
   - If the branch name is empty without a detached HEAD, or branch creation fails (for example, because the chosen name already exists or Git refuses the operation), stop before changing the worktree or tracker and report the exact Git state and failure. Never delete, reset, force, or overwrite an existing branch to make room for the new one.
7. Claim the ticket using the configured tracker workflow when claiming is supported. Claiming is the first write and happens only after the preceding gates pass.

## 3. Separate implementation choices from contradictions

Resolve ordinary deferred implementation choices from existing code patterns and the simplest design that satisfies the ticket. Examples include local naming, private helper shape, or choosing between equivalent established utilities.

Stop when implementation would require changing an approved public seam, contradicting the ticket, parent spec, repository instructions, the domain glossary, or an ADR, inventing a product or architecture decision, passing an unresolved external gate, or satisfying acceptance criteria that are impossible as written. Leave the ticket open and record a precise report on it through the configured tracker workflow when supported.

## 4. Implement one vertical slice at a time

Apply the `tdd` skill for behavior that can be exercised at a public seam. Public test seams explicitly established by the approved ticket or spec are already confirmed for this run. Record those seams and proceed without asking again. Ask the user only when the implementation materially requires a new or changed public seam.

Stay inside the requested ticket. Do not implement downstream tickets, adjacent cleanup, future extension points, or speculative abstractions. Use each red-green cycle to add only the behavior needed for the current acceptance criterion.

Run the repository's configured targeted checks during development. At the end, run every required check and the full verification the repository or ticket defines. Discover commands from repository instructions and tool configuration. Do not add a typechecker, linter, test runner, or other tooling merely because a generic workflow mentions one.

## 5. Commit, review, and converge

After the implementation and required verification pass:

1. Inspect the diff and stage only files belonging to this ticket.
2. Confirm `git branch --show-current` is non-empty and is not the resolved default branch. If this invariant is false, stop without committing and report it.
3. Commit the implementation to the current non-default branch, referencing the ticket or spec. The commit must exist before review so `<BASELINE>...HEAD` contains the work.
4. Compose the `implementation-review` skill natively with `BASELINE` and the originating source bundle: the issue plus its approved parent/spec, the issue plus its resolved Agent Brief, or the directly requested spec. On a harness that cannot compose installed skills, read `implementation-review/SKILL.md` from the active skill root and follow it directly.
5. Treat documented-standards violations and every missing, partial, incorrect, or out-of-scope Spec finding as blocking. Smell-baseline findings are advisory unless they demonstrate a documented or correctness violation.
6. Fix every blocking finding that is within the approved scope, rerun the affected targeted checks and required final verification, commit the fixes on the same non-default branch, then repeat review against the same `BASELINE` and source bundle.

Continue the loop while findings produce actionable, in-scope progress. If a finding exposes a product or architecture decision, external gate, impossible criterion, or contradiction, use the stop path in step 3 instead of improvising.

## 6. Close out

Success requires all acceptance criteria satisfied, required verification passing, no blocking review findings, and a clean worktree: no uncommitted changes, with this ticket's work committed. Commits from earlier tickets on the branch are allowed; they precede `BASELINE` and stay outside this run's `<BASELINE>...HEAD` review diff.

For a ticket run, perform the configured tracker closeout exactly as `docs/agents/issue-tracker.md` describes. Local tickets may be resolved and their frontier refreshed. For GitHub issues, record the implementation commit and verification evidence, leave the issue open, and record the PR/merge handoff obligation, including the issue number and required `Closes #<issue>` reference. The separately authorized PR/merge owner owns adding and verifying that reference, confirming auto-closure, and invoking `/reconcile <ticket-ref>` to refresh the frontier. Do not promote GitHub-dependent frontier tickets before that reconciliation. When the run started with branch-satisfied blockers, the closeout lists each branch-satisfied blocker with its commits and evidence source, and states that this ticket must not be resolved before those blockers, so the PR/merge owner and `/write-pr` see the in-PR dependency; a later dependent can validate this ticket only when its record names them. Report the ticket or spec, approved authority, `BASELINE`, commits, verification, review result, reviewer preflight outcomes, any branch-satisfied blockers, and any newly available frontier work.

If the run stops, leave the ticket open and report the completed work, current commits, failed or unrun checks, and the precise decision, gate, contradiction, or impossible criterion. Never claim completion from partial evidence.

Do not push, merge, or create a pull request without separate user authorization.
