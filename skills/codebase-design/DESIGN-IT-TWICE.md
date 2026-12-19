# Design It Twice

When the user wants to explore alternative interfaces for a chosen deepening candidate, use this parallel sub-agent pattern. Based on "Design It Twice" (Ousterhout): your first idea is unlikely to be the best.

Uses the vocabulary in [SKILL.md](SKILL.md): **module**, **interface**, **seam**, **adapter**, **leverage**.

## Process

### 1. Frame the problem space

Before spawning sub-agents, write a user-facing explanation of the problem space for the chosen candidate:

- The constraints any new interface would need to satisfy
- The dependencies it would rely on, and which category they fall into (see [DEEPENING.md](DEEPENING.md))
- A rough illustrative code sketch to ground the constraints, not a proposal, just a way to make the constraints concrete

Show this to the user, then immediately proceed to Step 2. The user reads and thinks while the sub-agents work in parallel.

### 2. Spawn sub-agents

Use the current harness's available delegation or subagent mechanism to run 3+ sub-agents in parallel, each in a fresh conversation context without inherited coordinator history. Explicitly set `fork_turns: none` when the active tool exposes it; otherwise use a documented non-fork worker mechanism. Distinguish tool-exposed controls, documented behavior, and unknown capability; do not invent parameters or count an instruction to ignore history as isolation. Fresh context retains governing instructions and permissions and does not isolate the filesystem. If fresh delegation is unavailable or unknown, run the alternatives as three clearly separated in-session passes and identify their lack of context isolation. Each must produce a **radically different** interface for the deepened module.

Prompt each sub-agent with a separate technical brief (file paths, coupling details, dependency category from [DEEPENING.md](DEEPENING.md), what sits behind the seam). The brief is independent of the user-facing problem-space explanation in Step 1. Give each agent a different design constraint:

- Agent 1: "Minimize the interface: aim for 1–3 entry points max. Maximise leverage per entry point."
- Agent 2: "Maximise flexibility: support many use cases and extension."
- Agent 3: "Optimise for the most common caller: make the default case trivial."
- Agent 4 (if applicable): "Design around ports & adapters for cross-seam dependencies."

Include both [SKILL.md](SKILL.md) vocabulary and the project's domain glossary vocabulary in the brief so each sub-agent names things consistently. When `GLOSSARY.md` is absent, use the legacy `CONTEXT.md` only if it clearly serves solely as a glossary. Check its contents, configured domain references (including `docs/agents/domain.md` when present), and relevant incoming links and symlinks, including where `AGENTS.md` or `CLAUDE.md` symlinks resolve.

Make each brief self-contained: state the design objective, scope, settled decisions, constraints, required outputs below, and accessible pointers for code, ADRs, and dependency details. Instruct each worker to apply `codebase-design` and supply its contract or an accessible pointer. Return the design as a final response to this coordinator. Same-task clarifications use only that worker's brief and evidence; keep other alternatives and unrelated coordinator history out of them.

Each sub-agent outputs:

1. Interface (types, methods, params, plus invariants, ordering, error modes)
2. Usage example showing how callers use it
3. What the implementation hides behind the seam
4. Dependency strategy and adapters (see [DEEPENING.md](DEEPENING.md))
5. Trade-offs: where leverage is high, where it's thin

### 3. Present and compare

Present designs sequentially so the user can absorb each one, then compare them in prose. Contrast by **depth** (leverage at the interface), **locality** (where change concentrates), and **seam placement**.

After comparing, give your own recommendation: which design you think is strongest and why. If elements from different designs would combine well, propose a hybrid. Be opinionated: the user wants a strong read, not a menu.
