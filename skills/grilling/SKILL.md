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

The session is done when the frontier is empty: every branch of the design tree visited, nothing left silently assumed. Do not act on it until the user confirms you have reached a shared understanding.
