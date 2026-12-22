---
name: grilling
description: Grill the user relentlessly about a plan, decision, or idea. Use when the user wants to stress-test their thinking, or uses any 'grill' trigger phrases.
---

Interview the user relentlessly until you reach a shared understanding. Map this as a **design tree**: every decision branches into the decisions that hang off it.

Work the tree in **rounds**. The **frontier** is every decision whose decision and factual prerequisites are already settled. Before sending a round, resolve any facts that could materially change an included question's premise, options, or recommendation. Revise or remove proposed questions that the evidence has already invalidated. Ask all ready, independent questions in one round. Number each question and give your recommended answer.

Once sent, keep the round's membership, numbering, wording, and recommendations fixed while the user answers. A partial reply or a research result does not start a new round. Wait for the user to finish with the active round before sending another batch.

Format a round like so:

```
❓ **Q1** - **<question title>**: <question body, might be multiple paragraphs, including multiple choices>

➡️ <your recommended answer>

---

❓ **Q2** - **<question title>**: <question body, might be multiple paragraphs, including multiple choices>

➡️ <your recommended answer>
```

After the user finishes the active round, handle any new evidence that materially invalidates a sent question before sending another round or declaring the session complete. Explain the evidence, identify the question by its original number and round, explicitly withdraw or reopen it, and treat affected answers as provisional.

If an affected answer was already recorded in an ADR, glossary, or other durable record, identify the affected record to the user and reconcile it under the caller's existing persistence contract so it reflects that the answer is provisional. Preserve the historical rationale and any prior approval. Record a replacement as settled only after the user approves it.

Carry forward unaffected answers and records. Recompute the frontier using the answers that are still settled and the new evidence. Defer follow-up questions until both their decision and factual prerequisites are settled.

Finding _facts_ is your job, never the user's. When a question needs a fact from the environment (filesystem, tools, etc.), dispatch a sub-agent to find it. Hold questions affected by an unsettled fact and ask the rest of the ready frontier together. Unrelated fact-finding can continue while the user answers. The _decisions_ are the user's: put each to them and wait.

Start each independent fact-finding task in a fresh conversation context without inherited coordinator history. Explicitly set `fork_turns: none` when the active dispatch tool exposes it; otherwise use a documented non-fork worker mechanism. Distinguish tool-exposed controls, documented behavior, and unknown capability; do not invent parameters or call an instruction to ignore history isolation. Fresh context retains governing instructions and permissions and does not isolate the filesystem.

Supply a self-contained brief with the bounded factual question, scope and constraints, relevant settled decisions, required instructions or accessible context pointers, source expectations, and the expected evidence and limitations. Ask for a final response to this coordinator; the worker finds facts and leaves decisions to the user. Same-task clarifications stay within that question's evidence. If fresh delegation is unavailable or unknown, report the limitation, leave the affected prerequisite unsettled, and continue the independent frontier.

## Completion

Before declaring the session complete, check the whole design tree within the agreed scope. Every material factual prerequisite must be verified, and the user must have settled every load-bearing decision. Use the fact-finding workflow above to check readily accessible material facts. Recording an unchecked assumption does not settle it.

An empty frontier can still leave work open. Identify each unsettled material prerequisite and the decisions that depend on it:

- **Pending** while evidence is being gathered. Keep the session open and use the evidence to revisit the affected decisions and recompute the frontier when it arrives.
- **Blocked** when required evidence cannot be established, including when fresh delegation fails, is unavailable, or cannot be verified. Report what prevented verification and leave the affected prerequisites unsettled.
- **Conditional** when the user explicitly accepts a decision subject to an unresolved fact. Preserve the agreed conditions and the uncertainty. Treat the decision as conditional until the prerequisite is verified and the affected decision is settled.

Keep pending, blocked, or conditional work distinct from completion. Once the tree meets the completion criteria, ask the user to confirm your shared understanding before acting or handing off the completed design.
