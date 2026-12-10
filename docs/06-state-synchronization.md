# State Synchronization

[← Transport Architecture](05-transport-architecture.md) · [Specification contents](../README.md#specification-contents) · [Command Messages →](07-command-messages.md)


A Data Subscriber needs current state when it first connects, when it has been disconnected for longer than Broker retention, or when it wants a filtered snapshot such as every active fault. None of these depend on whether the messages involved are deltas.

The specified method is a request on the domain's `sync-request` channel:

1. A Data Subscriber requires an up-to-date view of the current state of a set of objects
2. It publishes a `SyncRequest` on `<domain>.sync-request`, supplying an AMQP `reply-to` and filters if it wants a subset
3. The Data Publisher publishes the matching current state to the Broker as a sync batch
4. The Broker delivers the batch to that reply node, so it reaches the requester alone

A Data Publisher MAY additionally support an out-of-band trigger for the same effect — see *Vendor-Specific Synchronization Trigger* below — but a conformant deployment MUST support the `sync-request` channel, so that a subscriber can reach current state without depending on a mechanism this specification does not define.

**Requesting a sync.** A Data Subscriber that needs current state without waiting — joining for the first time, recovering from an outage longer than Broker retention, or wanting a filtered snapshot such as every active fault — publishes a `SyncRequest` on the domain's `<domain>.sync-request` channel.

| Field | Meaning |
|-------|---------|
| `syncCorrelationId` | Caller-assigned; the Data Publisher echoes it in the batch's `x-sync-request-id` header |
| `requestTime` | When the request was issued |
| `categories` | Restrict to `definition`, `configuration`, `measurement`, `fault`, `type` or `status`. Omitted means every category |
| `objectIds` | Restrict to named objects. Omitted means all |
| `subArea` | Restrict to one sub-area |
| `typeId` | Restrict to one object type |
| `activeOnly` | Restrict to objects in an active state — for faults, those not yet cleared |
| `since` | Restrict to objects changed at or after this time |

Filters combine with AND, and a request carrying none of them asks for the domain's complete current state — the common case on first connection.

**The response is addressed to the requester, not broadcast.** A `SyncRequest` carries an AMQP `reply-to` exactly as a command does, and the Data Publisher sends the batch there. The same rules apply: `correlation-id` mirrors the request's `message-id`, the reply node is dynamic or provisioned, and the reply address MUST be one the authenticated requester may receive from.

The payloads are unchanged — a synced traffic signal is the same `trafficSignalMeasurement` a delta carries, tagged `x-message-mode: sync` with the `x-sync-id` / `x-sync-sequence` / `x-sync-total` triple and `x-sync-request-id`. **The distinction is routing, not payload.** A normal update goes to the domain's channel; a requested sync of the identical object goes to the requester's reply node.

This matters because a sync can be large. Fanning 10,000 objects out to every subscriber because one asked would make **one subscriber's recovery change the traffic every other subscriber receives** — and AC6-4 requires that data export not degrade real-time control.

**Ending the batch.** The publisher closes every sync with a `SyncComplete` message to the same reply node:

```json
{ "syncCorrelationId": 1234, "syncId": "3f2a...", "status": "success",
  "objectCount": 10037, "completedTime": "2026-08-28T12:04:11+01:00" }
```

The `x-sync-sequence`/`x-sync-total` pair tells a subscriber when a batch is complete, but only once there is at least one message to carry it. A filtered sync matching nothing — "every active fault", when there are none — would otherwise be indistinguishable from a request that was never answered, leaving *"I have heard nothing for five seconds"* as the end-of-batch protocol. `SyncComplete` is sent after the last object, or instead of any objects when none matched, and also reports `rejected` (declined, typically rate-limited) and `failed` (started but not finished, so discard what arrived).

**Publisher-initiated republication is a different operation.** Two things are easily confused, and this specification keeps them separate:

| Operation | Meaning | Routing |
|-----------|---------|---------|
| **Sync request** | "give *me* current state" | Addressed to the requester's reply node |
| **State republication** | "rebuild *everyone's* state now" | The domain's normal channels, as usual |

A Data Publisher MAY republish state nobody asked for — on restart, or after a disconnection longer than its own delta buffer — so that every subscriber holding stale state is corrected. That is a broadcast and belongs on the normal channels. Such a batch carries `x-message-mode: sync` **without** `x-sync-request-id`; that absence is how a subscriber distinguishes a republication of state it may already hold from a new event, and from a batch some other subscriber requested.

**Load.** Answering a sync costs the Data Publisher work, and AC6-4 requires that data export not degrade real-time control. Data Publishers SHOULD therefore rate-limit sync requests and MAY enforce a minimum interval per subscriber, rejecting or deferring requests that arrive faster. Subscribers SHOULD treat a sync as an exceptional operation — on connection, after a detected gap, or on operator action — and not as a substitute for consuming deltas.

**Vendor-Specific Synchronization Trigger:**

Besides the `sync-request` channel, a full state publish MAY also be triggered out of band. This is retained because it reflects how deployments already operate and needs no subscriber-side implementation, but it is an addition to the specified channel rather than a substitute for it. A publish triggered this way is a republication to the domain's normal channels, so every subscriber receives it (see *Publisher-initiated republication*). Examples include:
- Telephone call from subscriber operator to publisher operator who manually triggers the send
- Management API call from Data Subscriber to Data Publisher
- Web interface action by publisher operator
- Scheduled automatic full publish at configured intervals


```mermaid
sequenceDiagram
    participant Sub1 as Data Subscriber 1 (requester)
    participant Sub2 as Data Subscriber 2
    participant Publisher as Data Publisher
    participant Broker as TOPAS 3000A Broker

    Note over Sub1: Needs current state
    Sub1->>Broker: SyncRequest on <domain>.sync-request<br/>(reply-to, syncCorrelationId, filters)
    Broker->>Publisher: Deliver SyncRequest

    Note over Publisher: Gathers matching current state
    Publisher->>Broker: Sync batch addressed to Sub1's reply-to<br/>(x-message-mode: sync, x-sync-id, -sequence, -total)
    Publisher->>Broker: SyncComplete to the same reply-to
    Broker->>Sub1: Deliver batch and SyncComplete

    Note over Sub2: Receives nothing extra:<br/>one subscriber's recovery does not<br/>change what others receive
```

---

[← Transport Architecture](05-transport-architecture.md) · [Specification contents](../README.md#specification-contents) · [Command Messages →](07-command-messages.md)
