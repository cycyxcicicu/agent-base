# BPMN Modeling Guide (Camunda best practices + OMG semantics)

Read this when you need to decide *how* to structure a diagram, name elements,
or choose between modeling alternatives.

## 1. Naming conventions (always label every element)

| Element | Pattern | Example |
|---|---|---|
| Task | object + verb | "Create invoice", "Duyệt yêu cầu" |
| Event | object + past participle | "Invoice created", "Order received" |
| Exclusive (XOR) gateway | a question | "Order complete?", "Đúng giờ?" |
| Pool / Lane | the participant / role | "Customer", "Process Engine" |
| Sequence flow out of XOR | the answer | "yes" / "no" |

Every symbol must have a label. Unlabeled nodes are a modeling smell.

## 2. Pool & lane rules

- **One pool per participant that runs its own process.** Different participants
  interact through **message flows**, never sequence flows.
- Sequence flows stay **inside** one pool. Message flows **cross** pool boundaries.
- Separate pools when processes run at **different frequencies** (e.g. "Provide
  advice" many times/month vs "Monthly invoicing" once/month → two pools).
- A **black-box pool** (no internal detail) models an external party you only
  exchange messages with.
- Lanes subdivide one pool by role/system. Use lanes only inside a pool that you
  actually model in detail.

## 3. Choosing patterns (from Camunda examples)

- **Business rules**: keep decision logic OUT of the flow. Model a single
  "business rule task" (or a decision) rather than exploding a decision tree into
  gateways — cardinalities grow exponentially otherwise.
- **Two-step escalation**: prefer one event-based gateway with a generic timer
  when the escalation steps are similar; use two event-based gateways only when
  each step is genuinely different (more explicit but duplicates the receive event).
- **Dependent / concurrent instances**: signal event = simplest (broadcast, no
  specific target); message event = correct when you must address one instance;
  timer + loop = when instances need no communication.
- **1-to-n (batch)**: one instance of process A spawns many instances of process
  B → model as two separate pools/processes.
- **Four-eyes principle**: separate pool per approver, coordinated by message
  flows, so control ownership is explicit.

## 4. Layout / style rules (increase comprehension)

- **Avoid crossing flows.** Reorder nodes/lanes to minimise crossings.
- **Symmetric modeling**: a split gateway should have a matching join gateway of
  the same type. Open and close blocks symmetrically.
- **Equal task sizes.** Never vary box size for emphasis — size has no BPMN
  semantics but readers over-interpret it.
- **Left-to-right** flow (horizontal) is the default; top-to-bottom is acceptable
  for tall/narrow processes.

## 5. Gateway semantics quick reference

| Gateway | Split | Merge |
|---|---|---|
| Exclusive (XOR) | exactly one branch | waits for one branch |
| Parallel (AND) | all branches at once | waits for all branches |
| Inclusive (OR) | one or more by condition | waits for all active branches |
| Event-based | routed to first event/receive that fires | — |

Always pair the correct split with the correct merge. A parallel split must be
joined by a parallel gateway, not an exclusive one (would break the token count).

## 6. Event decorators (the `event` field in the spec)

`message`, `timer`, `error`, `signal`, `escalation`, `conditional`,
`compensation`, `cancel`, `terminate`, `link`.

- Start events: none / message / timer / conditional / signal.
- End events: none / message / error / escalation / signal / terminate.
- Boundary events attach to an activity (interrupting or non-interrupting).
- A throwing intermediate event *sends*; a catching one *waits*.
