---
name: wayfinder
description: Plan work too large for one agent session as a shared map of decision tickets, then resolve them until the way to the destination is clear.
disable-model-invocation: true
triggers:
  - user
---

A loose idea has arrived, too big for one agent session, and wrapped in fog: the way from here to the **destination** isn't visible yet. Wayfinding is about finding that way, not charging at the destination. This skill charts the way as a **shared map** on the repo's issue tracker, then works its **decision tickets** (questions whose resolution is a decision, not slices of a build to execute) one at a time until the route is clear.

The destination varies per effort, and naming it is the first act of charting: it shapes every ticket. It might be a spec to hand off and iterate on, a decision to lock before planning starts, or a change made in place like a data-structure migration. The map is domain-agnostic: engineering work, course content, whatever fits the shape.

## Plan, don't do

Wayfinder is **planning** by default: each ticket resolves a decision, and the map is done when the way is clear, with nothing left to decide before someone goes and does the thing. The pull to just do the work is usually the signal you've reached the edge of the map and it's time to hand off. An effort can override this in its **Notes**, carrying execution into the map itself, but absent that, produce decisions, not deliverables.

## Refer by name

Every map and ticket is an issue, so it has a **name**: its title. In everything the human reads (narration, the map's Decisions-so-far), refer to it by that name, never by a bare id, number, or slug. A wall of `#42, #43, #44` is illegible; names read at a glance. The id and URL don't vanish; a name wraps its link, but they ride _inside_ the name, never stand in for it.

## The Map

The map is a single issue on this repo's issue tracker, labelled `wayfinder:map`, the canonical artifact. Its tickets are child issues of the map.

The map is an **index**, not a store. It lists the decisions made and points at the tickets that hold their detail; a decision lives in exactly one place, its ticket, so the map never restates it, only gists it and links.

**Where the map, its child tickets, blocking, and frontier queries physically live is tracker-specific.** The issue tracker should have been provided to you. If not, tell the user to run `/setup-skills`. Consult the tracker doc's "Wayfinding operations" section for how _this_ repo expresses them. If no tracker has been provided, default to the local-markdown tracker.

### The map body

The whole map at low resolution, loaded once per session. Open tickets are **not** listed: they are open child issues, found by query.

```markdown
## Destination

<what reaching the end of this map looks like: the spec, decision, or change this effort is finding its way to. One or two lines; every session orients to it before choosing a ticket.>

## Notes

<domain; skills every session should consult; standing preferences for this effort>

## Decisions so far

<!-- the index: one line per settled decision or completed step on the route; zoom the link for detail -->

- [<closed ticket title>](link): <one-line gist of the answer>

## Not yet specified

<!-- see "Fog of war": in-scope fog you can't ticket yet; graduates as the frontier advances -->

## Out of scope

<!-- see "Out of scope": work ruled beyond the destination; closed, never graduates -->
```

### Tickets

Each ticket is a **child issue** of the map; the tracker's issue id is its identity. Its body is the question, sized to one 100K token agent session:

```markdown
## Question

<the decision or investigation this ticket resolves>
```

Each ticket carries a `wayfinder:<type>` label, one of `research`, `prototype`, `grilling`, `task` (see [Ticket Types](#ticket-types)).

The `wayfinder:<type>` label selects the ticket's workflow. Before claiming or working a ticket, read its current labels and require exactly one recognized `wayfinder:<type>` label. Follow that type's workflow below; if the label is missing, duplicated, or unrecognized, stop and ask the map driver to correct it. Do not infer a type from the title or body.

Maps and all their child tickets use the Wayfinder lifecycle, not the implementation lifecycle. Never add an implementation-ready state such as `ready-for-agent` just because a map or ticket is open, unblocked, or unassigned. Claiming a Wayfinder ticket means assigning it to the driver as described here; it does not make the ticket eligible for implementation.

A session **claims** a ticket by assigning it to the dev driving the map, **first**, before any work, so concurrent sessions skip it. That assignee _is_ the claim: an open, unassigned ticket is unclaimed.

Blocking uses the tracker's **native** dependency relationship: essential because it renders the frontier _visually_ in the tracker's own UI, so the human sees what's takeable without opening the map. Only a tracker that lacks native blocking falls back to a body convention. A ticket is **unblocked** when every ticket blocking it is closed; the **frontier** is the open, unblocked, unclaimed children, the edge of the known.

Create issues before writing references between them. Use only tracker identifiers and URLs returned for issues that have actually been created. In the second pass, wire parent and blocker references using those confirmed identifiers. Never write placeholder, guessed, or not-yet-created issue references in a body, dependency edge, or map link.

When publishing a GitHub map or children, use the verified repository explicitly for creation, labels, and parent and blocker links.

The answer isn't part of the body; it's recorded on resolution (see [Work through the map](#work-through-the-map)). Assets created while resolving a ticket are linked from the issue, not pasted in.

## Ticket Types

Every ticket is either **HITL** (human in the loop, worked _with_ a human who speaks for themselves) or **AFK**, driven by the agent alone. A HITL ticket only resolves through that live exchange; the agent never stands in for the human's side of it (a grilling agent that answers its own questions has broken this).

- **Research** (AFK): Reading documentation, third-party APIs, or local resources like knowledge bases to surface facts. Apply `research` in a delegated or in-session pass when knowledge outside the current working directory is required.
- **Prototype** (HITL) tickets ask how something should look or behave. Apply the `prototype` skill using the active harness's skill-loading mechanism before building. If the skill cannot be loaded, report the blocker and leave building pending. Link the resulting prototype from the ticket as an asset.
- **Grilling** (HITL): Conversation. The default case. Apply `grilling`, then `domain-modeling`.
- **Task** (HITL or AFK): Manual work that must happen before a _decision_ can be made: nothing to decide, prototype, or research, but the discussion is blocked until it's done. Signing up for a service so its API can be judged, provisioning access, moving data so its shape can be seen. This is the one type that _does_ rather than decides, and it earns its place by unblocking a decision, not by delivering the destination. The agent drives it alone where it can (AFK); otherwise it hands the human a precise checklist (HITL). Resolved when the work is done; the answer records what was done and any resulting facts (credentials location, new URLs, row counts) later tickets depend on.

## Research prerequisites

When a research result could materially change a decision's premise, options, or recommendation, make the research a blocker of the actual decision or other ticket that needs the finding. During the create-then-wire pass, use the configured blocker mechanism and link the confirmed research ticket from each consumer so it can find the evidence after the blocker closes. If a consumer is still in **Not yet specified**, keep the known prerequisite with that entry. Name the fact and link the research ticket and any follow-up once their references are confirmed. For a result that refers to fog, check its current entry and any graduation records, including partial graduation. Wire the prerequisite for every applicable live consumer and preserve it for any applicable portion still in fog. Defer closeout if any affected association cannot be confirmed.

Keep new consumers with known research prerequisites unavailable for work from creation, including when charting the map, adding tickets later, or graduating fog. Create them outside the map's child list or create them with a temporary claim, using the configured tracker mechanism. Wire and verify all research and follow-up dependencies before publishing membership or releasing the claim. Before closing a ticket whose resolution makes fog specifiable, record the planned graduation and affected entry on that ticket. At graduation, add each confirmed consumer and its hold to that record. Re-read the fog entry and transfer each consumer's applicable evidence links and blockers. Clear the graduated portion only after verifying the links and edges for every consumer it produced, then release those consumers. Retain any remaining unspecified work and its prerequisites in the entry.

When a research pass finishes, record its findings, sources, limitations, and any unsettled material facts on the research ticket. Keep this evidence out of **Decisions so far**. Close informational research with its evidence when there is no consumer. For decision-bearing research, close when it has settled the material facts or when any remaining ones are covered by open blockers. Before closing with a fact still unsettled, use the create-then-wire workflow for each needed follow-up that can establish the fact. Keep a new follow-up open and unavailable for work during this handoff, using delayed map membership or a temporary claim from creation. Before reserving an existing follow-up with the configured claim, arrange exclusive control of its selection and closeout with the map driver and any session that may already be selecting, working, or closing it. If that control cannot be established, leave the original research open until the evidence settles the fact or a verified handoff can take place.

Record the unsettled facts, original research reference, and affected consumers or fog entries on the follow-up itself. Wire the follow-up as a blocker of each affected ticket and link it from the original research record and each consumer. Carry its confirmed link into any affected **Not yet specified** entry. Read back the links and configured blocker edges, and verify that the follow-up is open while the hold is in place. Close the original research before releasing the follow-up for work. Before closing a follow-up of any ticket type, or changing or removing it in a way that would drop its blocker, check those associations and apply the same verified handoff if the material fact still affects live consumers or fog.

Give one session ownership of shared writes during prerequisite publication and fog graduation. The charting coordinator owns them during the initial fan-out. In later sessions, coordinate ownership with the map driver before editing records shared with concurrent sessions. Route all writes to the same stored body or file through that writer, including local evidence appends and map edits to other sections such as **Decisions so far**. If exclusive ownership cannot be established, preserve evidence separately from the shared record and defer shared writes and any closeout that depends on them. The writer re-reads each affected record before editing, merges confirmed additions into its current links and configured blockers, and verifies the saved result before moving to the next update.

Record the purpose of a temporary claim on the held ticket when the hold begins so selection can distinguish it from an ordinary claim. Record the trigger and pending release on the held ticket and preserve its confirmed reference on the research ticket, graduation trigger, or map if charting. Keep this record until release is verified. If creation, wiring, or verification is incomplete, keep any original research awaiting handoff open and leave publication holds in place. When resuming, re-read these records and complete missing updates using confirmed references. If creation may already have succeeded, locate the existing ticket by its recorded trigger before trying to create it again. If its state cannot be confirmed, retain the hold and report the uncertainty.

Before selecting or claiming a consumer, including one named by the user, check research prerequisites from the configured blocker references and the consumer's evidence links. Read research records even when closed and read any follow-up outcomes regardless of ticket type. Hold the consumer while a research prerequisite has an open blocker or the available evidence leaves a material fact unsettled. Once the fact is established and its blockers are closed, the consumer still follows its own ticket workflow, including the user's confirmation for HITL decisions.

Check current prerequisites and publication holds again after claiming a ticket and before recording a resolution or closing it, including closeout by the charting coordinator and resumed closeout. Pause if the ticket is held or still blocked. Coordinate the final check and closeout with the shared writer when another session may be publishing prerequisites for the ticket.

## Fog of war

The map is _deliberately_ incomplete: don't chart what you can't yet see. Beyond the live tickets lies the **fog of war**: the dim view of decisions and investigations you can tell are coming but can't yet pin down, because they hang on questions still open. Resolving a ticket clears the fog ahead of it, graduating whatever's now specifiable into fresh tickets, one at a time, until the way to the destination is clear and no tickets remain.

The map's **Not yet specified** section is where that dim view is written down: the suspected question, the area to revisit later. It's the undiscovered frontier _toward_ the destination: everything here is in scope, just not sharp enough to ticket. Write as loosely or as fully as the view allows; it doubles as a signpost for collaborators reading where the effort is headed.

**Fog or ticket?** The test is whether you can state the question precisely now, _not_ whether you can answer it now.

- **Ticket when** the question is already sharp, even if it's blocked and you can't act on it yet.
- **Not yet specified when** you can't yet phrase it that sharply. Don't pre-slice the fog into ticket-sized pieces: it's coarser than a ticket, and one patch may graduate into several tickets, or none, once the frontier reaches it.

**Not yet specified** excludes what's already decided (Decisions so far), what's already a live ticket, and what's out of scope (the next section).

## Out of scope

Fog only ever gathers _toward_ the destination. The destination fixes the scope, so work beyond it is **out of scope**: it isn't fog, and it doesn't belong in **Not yet specified**. It gets its own **Out of scope** section on the map: work you've consciously ruled out of _this_ effort. Scope, not sharpness, lands it here.

Out-of-scope work never graduates (the frontier stops at the destination), so it returns only if the destination is redrawn, and then as a fresh effort, not a resumption.

Ruling something out of scope is a scoping act, not a step on the route. When a ticket that already exists turns out to sit past the destination (mis-scoped in while charting, or exposed by a resolution), **close it** (a closed ticket is unambiguously off the frontier) and leave one line in the **Out of scope** section: the gist plus why it's out of scope, linking the closed ticket. It stays out of **Decisions so far**, which records the route actually walked; a scope boundary isn't a step on it.

## Invocation

Two modes. Either way, **never resolve more than one ticket per session**, with the exception of research tickets.

### Chart the map

User invokes with a loose idea.

Apply the `grilling` completion and confirmation rules to the decisions needed to establish the destination and chart the map. Pause if those decisions are pending, blocked, or conditional, including before deciding that a map is unnecessary. Decisions to be worked later can still be charted as tickets or fog.

1. **Name the destination.** Apply `grilling`, then `domain-modeling`, to pin down what this map is finding its way to: the spec, decision, or change. The destination fixes the scope, so it's settled first.
2. **Map the frontier.** Grill again, **breadth-first** this time: fan out across the whole space rather than deep on any one thread, surfacing the open decisions and the first steps takeable now. **If this surfaces no fog** (the way to the destination is already clear, the whole journey small enough for one session), you don't need a map. Stop and ask the user how they'd like to proceed.
3. For GitHub, apply `setup-skills` for its GitHub destination preflight only before any writes to publish the map and its children. **Create the map** (label `wayfinder:map`) with Destination and Notes filled in, Decisions-so-far empty, and the fog sketched into **Not yet specified**.
4. **Create the tickets you can specify now**, then wire blocking edges in a **second pass** (issues need ids before they can reference each other). Apply [Research prerequisites](#research-prerequisites) to hold and verify new consumers before releasing them as map children. Everything you can't yet specify stays in **Not yet specified**.
5. **Fire the research passes.** The coordinator claims each newly created `research` ticket on the frontier that passes the research prerequisite check before dispatching its pass. Start a fresh conversation context without inherited coordinator history for each pass and gather evidence in parallel.

   Explicitly set `fork_turns: none` when the active dispatch tool exposes it; otherwise use a documented non-fork worker mechanism. Distinguish tool-exposed controls, documented behavior, and unknown capability; do not invent parameters or call an instruction to ignore history isolation. Fresh context retains governing instructions and permissions and does not isolate the filesystem. If fresh delegation is unavailable or unknown, resolve the tickets as separate in-session passes and identify their lack of context isolation.

   Supply each worker a self-contained brief: its research question and scope, constraints and governing decisions, the map's Destination and relevant Notes, confirmed map and ticket identifiers/URLs, source expectations, findings destination, and accessible pointers to relevant decisions and artifacts. Include the [Research prerequisites](#research-prerequisites) rules and the known consumers, including those in **Not yet specified**. Instruct it to apply `research` to that pass and supply the contract or an accessible pointer, including any applicable skills named in Notes. Each worker returns findings, sources, limitations, artifact links, and any proposed follow-ups with the unsettled facts and affected consumers or fog entries. The coordinator handles all tracker writes. Same-task continuations stay within that ticket's evidence.

   When a pass uses a disposable `research/<name>` branch, the worker returns its reference and findings. The coordinator records them on the research issue and links a context pointer from that issue. Do not open a pull request for a disposable research branch.

   The coordinator processes results serially as they arrive. It records each result on its research ticket, re-reads the map and affected consumers, creates and wires any needed follow-ups, and applies the verification and closeout rules in [Research prerequisites](#research-prerequisites). A missing or incomplete result leaves that research open while other results can proceed.
6. Stop: charting is one session's work; it hand-resolves nothing.

### Work through the map

User invokes with a map (URL or number). A ticket is **optional**: without one, you pick the next decision, not the user.

1. Load the **map**: the low-res view, not every ticket body. Before resolving a bare GitHub map number, apply `setup-skills` for its GitHub destination preflight only and use the verified repository explicitly. For a map URL, use the repository in the URL. Use the loaded map's repository explicitly for map operations.
2. Choose the ticket. If asked to resume publication, use the recorded map, trigger, or held ticket to find the pending handoff, including one whose trigger is already closed. Establish shared write ownership. For GitHub, apply the `setup-skills` destination preflight before resuming writes, reusing it only while it matches the current intent, and require the map to belong to the verified repository. Verify current links and configured edges, then complete missing publication steps or release the verified hold. Keep this path limited to publication.

   For ordinary selection, if the user named a ticket, verify that it is a map child and has no publication hold before checking [Research prerequisites](#research-prerequisites). A claim used for publication still holds the ticket when the assignee is the current driver. Otherwise take the first frontier ticket in order with no publication hold that passes the research prerequisite check. On GitHub, scope existing child operations to each child's own repository using its canonical issue URL. If a bare number matches children in several repositories, ask for the child's URL before checking or claiming it. **Claim it**: assign it to yourself before any work. Apply the rechecks in [Research prerequisites](#research-prerequisites).
3. Resolve it according to its `wayfinder:<type>` label. **Zoom as needed**: fetch the full body of any related or closed ticket on demand; apply whichever model-invoked skills the `## Notes` block names. If in doubt, apply `grilling`, then `domain-modeling`.
   When resolving a ticket through `grilling`, go on to step 4 only after grilling is complete and the user confirms shared understanding. For a pending, blocked, or conditional outcome, report the unsettled prerequisites and affected decisions, preserve any agreed conditions, and leave the ticket open without recording a resolution or advancing the map from it.
4. When the resolution surfaces new GitHub tickets to publish, apply `setup-skills` for its GitHub destination preflight only before recording the resolution. Reuse a result from that preflight if it still matches the current intent. Confirm that the map belongs to the verified repository. If they differ, report both and pause for the user's direction. Record the resolution according to the ticket type. For research, record the evidence, create and wire any required follow-up blockers, and apply the closure conditions in [Research prerequisites](#research-prerequisites). For other tickets, record the answer and close the ticket through the tracker, then append a context pointer to **Decisions so far** under the shared write rule in that section.
5. For a GitHub batch, require the verified destination and matching map from step 4 before the first write. Add remaining newly-surfaced tickets (create-then-wire), applying [Research prerequisites](#research-prerequisites) to them. Graduate any fog the answer has made specifiable using the shared write and graduation rules in that section. If the answer reveals that a ticket (this one or another) sits beyond the destination, **rule it out of scope** rather than resolving it on the route. If the decision invalidates other parts of the map, update or delete those tickets.

The user may run unblocked tickets in parallel, so expect other sessions to be editing the tracker concurrently.
