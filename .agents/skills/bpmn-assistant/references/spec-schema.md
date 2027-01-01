# Spec JSON Schema (input to build_bpmn.py)

The script owns layout. You only describe semantics. Keep node order = flow order
within each pool (the script places nodes left-to-right in the order listed).

## Top level
```jsonc
{
  "process_name": "string",              // required, human title
  "orientation": "horizontal|vertical",  // optional, default horizontal
  "pools": [ Pool, ... ],                // required, >=1
  "flows": [ Flow, ... ],                // sequence flows (within pools)
  "message_flows": [ MessageFlow, ... ]  // optional, cross-pool
}
```

## Pool
```jsonc
{
  "id": "string",            // starts with a letter; unique across pools, lanes and nodes
  "name": "string",
  "lanes": [ {"id":"...","name":"..."} ],  // optional; omit for single-lane pool
  "nodes": [ Node, ... ]     // ordered = column order along the flow
}
```
To make a **black-box pool** (external party, no internals), give it a pool with
no `nodes` and no `lanes`, then use the pool id as the `source` or `target` of a
message flow.

## Node
```jsonc
{
  "id": "string",            // unique across ALL pools
  "type": "startEvent|endEvent|intermediateCatchEvent|intermediateThrowEvent|
           boundaryEvent|task|userTask|serviceTask|sendTask|receiveTask|manualTask|
           businessRuleTask|scriptTask|callActivity|subProcess|
           exclusiveGateway|parallelGateway|inclusiveGateway|
           eventBasedGateway|complexGateway",
  "name": "string",
  "lane": "laneId",          // which lane; defaults to first lane
  "event": "message|timer|error|signal|escalation|conditional|
            compensation|cancel|terminate|link",   // only for event types
  "multiInstance": true,     // optional marker
  "sequential": true,        // optional, with multiInstance
  "loop": true,              // optional loop marker
  "attachedTo": "taskId",    // required for boundaryEvent
  "interrupting": false      // optional, boundaryEvent is interrupting by default
}
```

## Flow (sequence flow)
```jsonc
{
  "source": "nodeId",
  "target": "nodeId",
  "name": "string",          // label; for XOR outputs use the answer ("yes"/"no")
  "condition": true,         // marks a conditional flow
  "condition_expr": "string" // optional expression text
}
```

## MessageFlow
```jsonc
{ "source": "nodeId", "target": "nodeId", "name": "string" }
```
Source and target must live in **different** pools.

## Validation checklist before building
The script rejects unknown ids, duplicate ids and flows that break pool rules.
Check the rest yourself:
- Exactly one start event per participating process (or a clear reason not to).
- Each split gateway has a matching join of the same type where applicable.
- Every element has a name.
