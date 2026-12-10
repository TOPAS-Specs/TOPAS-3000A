# Command Messages

[← State Synchronization](06-state-synchronization.md) · [Specification contents](../README.md#specification-contents) · [Command Idempotency and Authenticated Identity →](08-command-idempotency-and-identity.md)


Command messages (e.g., `trafficSignalCommand`, `detectorCommand`) follow a bidirectional request-response pattern that differs from the standard data publishing flow.

**Command Flow Overview:**

Unlike data messages which flow one-way from Data Publisher to Data Subscriber, command messages can flow in either direction depending on the use case:

1. **Subscriber → Publisher commands**: Data Subscriber sends a command request to the Data Publisher's `<domain>.command` channel (e.g., change traffic signal plan), supplying an AMQP `reply-to` address
2. **Publisher → requester responses**: Data Publisher sends each response to that `reply-to` address, so it reaches the requester alone. A response is not published to a channel (see *Command Response Routing*)

**Enabling Command Messaging:**

Command messaging from Data Subscriber to Data Publisher is OPTIONAL and requires explicit permission from the publisher operator. When enabled:

- Data Subscribers MAY publish command request messages to the broker, each carrying an AMQP `reply-to` address
- Data Publishers MUST consume the `<domain>.command` channel to receive commands
- Data Publishers MUST send command response messages, after processing, to the request's `reply-to` address
- A Data Subscriber that sends commands MUST attach a reply node and obtain its address before sending the first command

**Message Structure:**

Command request and response schemas follow a consistent pattern across all domains. Each domain's command schema is a discriminated union (tagged by `kind`) with domain-specific variants.

**The `kind` discriminator.** `kind` names which variant of the union a message is; it is not free-text command content and carries no parameters of its own. A command's parameters are the typed fields of the variant `kind` selects — `{"kind": "setPlan", ...}` means the message is a `SetPlanCommand` and therefore carries `planNumber`. This replaces the UTMCv1 pattern of a generic command element holding a command string plus an untyped parameter blob, so a receiver validates the whole payload rather than parsing it.

**Unknown fields are rejected.** Every union variant sets `additionalProperties: false`, so a command carrying a field the variant does not define fails validation. The union wrapper itself declares no properties — it is a `oneOf` over the variants plus a discriminator — so `additionalProperties` is not set there, and setting it would reject every message. Strictness lives on the variants, which is where the properties are.

| Field | Direction | Description |
|-------|-----------|-------------|
| `{domain}Id` | Request | Identifier of the target equipment (e.g. `detectorId`, `trafficSignalId`) |
| `commandCorrelationId` | Request | Unique integer correlating this request with its response. Not an identifier of the command itself. |
| `requestTime` | Request | ISO 8601 timestamp when command was issued |
| `kind` | Request | Discriminator selecting the command variant (e.g. `"reset"`, `"setPlan"`) — see below |
| *(variant fields)* | Request | Command-specific parameters (e.g. `thresholdUp`, `planNumber`) |
| `{domain}Id` | Response | Identifier of the target equipment |
| `commandCorrelationId` | Response | Copied verbatim from the originating request |
| `status` | Response | Outcome enum: `success`, `failed`, `timedOut`, `invalid`, `notSupported`, `pending` |
| `responseTime` | Response | ISO 8601 timestamp when this response was generated |
| `code` | Response | Optional machine-readable result code |
| `message` | Response | Optional human-readable explanation |

**Request-Response Correlation:**

The `commandCorrelationId` field MUST be used to correlate responses with their original requests. It identifies the request/response pair, not the command being issued, and is deliberately not named `correlationId` so it does not collide with the AMQP 1.0 message property of that name. Data Subscribers SHOULD:
- Generate a unique `commandCorrelationId` for each command request
- Track pending commands awaiting a terminal response
- Match incoming responses by `commandCorrelationId`
- Implement timeout handling for commands that do not receive a terminal response

**Command Flow Diagram:**

```mermaid
sequenceDiagram
    participant Sub as Data Subscriber (requester)
    participant Broker as TOPAS 3000A Broker
    participant Publisher as Data Publisher (command processor)

    Note over Sub: Attach a reply node,<br/>learn its address
    Sub->>Broker: Command request to <domain>.command<br/>(message-id, reply-to, commandCorrelationId, kind)
    Broker->>Publisher: Deliver command request

    Note over Publisher: Process command
    Publisher->>Publisher: Execute on equipment<br/>or reject

    Publisher->>Broker: Response addressed to the request's reply-to<br/>(correlation-id = message-id, commandCorrelationId, status)
    Broker->>Sub: Deliver to the requester only

    Note over Sub: Correlate by commandCorrelationId<br/>and handle result
```

**Command Response Status Values:**

The `status` field uses the `CommandResponseStatus` enum defined in `common-v1.0.json`:

| Value | Description |
|-------|-------------|
| `success` | Command was successfully executed |
| `failed` | Command execution failed |
| `timedOut` | Command execution timed out |
| `invalid` | Command was rejected as invalid |
| `notSupported` | The command is understood but this Data Publisher does not implement it |
| `pending` | Command accepted but not yet completed |

**Response Streams:**

A command produces a *stream* of responses, not a single response. The schemas have always permitted this — `pending` exists as an interim value alongside four terminal ones, and AMQP 1.0 places no limit on how many messages share a correlation — so the rules are stated here explicitly:

- A Data Publisher MAY send zero or more `pending` responses for one command, each carrying the same `commandCorrelationId`, to report progress on a long-running operation.
- A Data Publisher MUST send exactly one **terminal** response per command — `success`, `failed`, `timedOut`, `invalid` or `notSupported` — with the same `commandCorrelationId`.
- Consumers SHOULD treat *any status other than `pending`* as terminal rather than enumerating the terminal values, so that a future profile adding one does not strand them.
- `pending` responses are **additive**: each is a distinct observation of progress, and a later one does not invalidate an earlier one. Only the terminal response states the outcome.
- A Data Subscriber MUST treat a terminal response as the end of the stream for that `commandCorrelationId` and stop expecting further responses.
- A Data Subscriber SHOULD apply a deadline and surface a `timedOut`-equivalent error if no terminal response arrives.

A publisher with nothing to report between acceptance and completion simply sends the terminal response alone, which is the common case.

**Optional Commands and Conformance:**

Not every command in a domain's union is mandatory. Whether a UTC system exposes force-stage or hold-stage externally varies by supplier and by deployment policy, and a specification that required them would either exclude conformant systems or invite them to claim support they do not have.

- A Data Publisher MAY decline to implement any individual command variant and remains **conformant**.
- A Data Publisher that receives a command it does not implement MUST respond with `notSupported`. It MUST NOT stay silent, fail the request as `invalid`, or report `failed` — those mean the request was malformed and the publisher tried, respectively, and a subscriber cannot tell "this system will never do this" from "this attempt did not work".
- A Data Subscriber MUST treat `notSupported` as terminal for that `commandCorrelationId` and MUST NOT retry the same command against the same publisher. It is a statement about capability, not a transient condition.
- A Data Publisher SHOULD document which command variants it implements, so integrators need not discover capability by probing.

**Commands that change signal state SHOULD be disabled by default.** Force-stage, hold-stage and equivalents in other domains affect live traffic. A deployment SHOULD enable them only where the operator has asked for them and the authorisation model supports it, and a Data Publisher with them disabled answers `notSupported` exactly as one that never implemented them.

**Requesting status.** Several domains' command unions include `{"kind": "requestStatus"}` (traffic signal, transport link and transport route). It asks the equipment's *publisher for the equipment's own current state*. It carries no parameters beyond the common request fields.

- The command response acknowledges the request in the usual way: `success` once the publisher has accepted it and will publish the state, `notSupported` if the publisher does not implement it.
- The state itself is not in the response. The publisher answers by publishing the equipment's current measurement as an **ordinary update**: on the domain's normal `<domain>.measurement` channel with `x-message-mode: delta`, exactly as it would on a change. It is deliberately not a sync. A `sync` message states the complete current state of every object of the type, and a `sync` without `x-sync-request-id` is a publisher-initiated republication that tells every subscriber to rebuild (see [*State Synchronization*](06-state-synchronization.md#state-synchronization)); a single object sent that way would be mistaken for one or the other. Being an ordinary update, it reaches every subscriber of the channel, as any update does; a subscriber that wants the state for itself alone SHOULD use a `sync-request`.
- `requestStatus` reports the state of the equipment. It does not report the outcome of an earlier command: that is the command response, and re-sending the same `commandCorrelationId` returns the stored result (see [Duplicate commands](08-command-idempotency-and-identity.md)). No separate command-status query is defined.
- A subscriber that wants the current state of many objects, or a filtered set, SHOULD use a `sync-request` instead, which is addressed to the requester alone.
- **Status of this definition.** Implemented in the reference responder (`status_responder.py`) and exercised by a conformance scenario (`request_status.py`), which checks the acknowledgement, the delta update and the `notSupported` path, and fails nine injected defects. The reference implementation covers traffic signals only; transport link and transport route carry the same command and follow the same behaviour, but have no reference responder yet. The command's own payload documentation still says only "request the current status".

> **Open:** this specification does not yet define how a subscriber discovers supported commands ahead of sending one. Probing and receiving `notSupported` works but is awkward for an operator interface that wants to present only the commands a system will accept. A capability declaration is a candidate for a future revision.

**Security Considerations:**

- Command messaging MUST use the same mTLS authentication as data messaging
- Data Publishers SHOULD implement authorization checks before executing commands
- Data Publishers MAY restrict which Data Subscribers can send commands
- All command requests and responses SHOULD be logged for audit purposes

**Command Response Routing:**

Command responses are **not** published to a shared topic. A command carries the address its response is to be sent to, and the response goes only there. This is AMQP 1.0's own request/reply addressing; nothing in this specification needs to invent a routing mechanism for it.

| Layer | Field | Purpose |
|-------|-------|---------|
| AMQP message property | `reply-to` | The node the response is sent to. Supplied by the requester on the command. |
| AMQP message property | `message-id` / `correlation-id` | Transport-level correlation. The response sets `correlation-id` to the request's `message-id`. |
| Payload | `commandCorrelationId` | Application-level correlation, carried unchanged from request to response. |

The two correlation layers are deliberate and serve different readers: generic AMQP infrastructure can pair a response to its request without parsing JSON, while the application matches on the identifier its own schema defines.

**Normative rules.**

- A command requester MUST supply an AMQP `reply-to` address on every command.
- A command processor MUST send every response for that command — interim `pending` responses as well as the terminal one — to that address.
- Command responses MUST NOT be distributed by publish/subscribe fan-out. A response is delivered to the requesting system, not delivered to every subscriber and then filtered.
- The response SHOULD set the AMQP `correlation-id` property to the `message-id` of the command it answers.
- The payload `commandCorrelationId` MUST be copied unchanged from request to response.

**Request**

```text
to:               traffic-signal.command
message-id:       8a5c8cd0-...
reply-to:         <the requester's reply node>
```
```json
{ "trafficSignalId": "J01/123", "commandCorrelationId": 1234,
  "requestTime": "2026-08-28T12:15:00Z", "kind": "setPlan", "planNumber": 4 }
```

**Response**

```text
to:               <the request's reply-to>
correlation-id:   8a5c8cd0-...
```
```json
{ "trafficSignalId": "J01/123", "commandCorrelationId": 1234,
  "status": "success", "responseTime": "2026-08-28T12:15:00.350Z" }
```

**Reply nodes.** A reply node is not an administratively provisioned response channel per participant. In the dynamic case nothing is configured at all: the requester attaches a receiver with `dynamic=true`, the broker returns a generated address, and the requester puts that address in `reply-to`. The node exists for the life of the session.

It is worth being explicit that these three properties cannot all hold at once:

1. responses are private to the requester,
2. responses survive the requester disconnecting,
3. the broker holds no requester-specific routing state at all.

Dynamic nodes give (1) and (3). Durable delivery of a response to a requester that has reconnected needs (2), and that requires some requester-specific destination to exist. This is a genuine trade-off rather than an implementation detail, and the choice follows from how long a command may take:

| Pattern | Suits |
|---------|-------|
| **Dynamic reply node** — the requester opens a receiving link with `dynamic=true` and the broker returns a generated address | Connected requesters and commands that complete quickly |
| **Provisioned reply node** — a durable node assigned to the requester, e.g. `responses/subscriber-a` | Long-running commands, and requesters that must survive a reconnection |

A dynamic node's default expiry is tied to the session, so a requester that disconnects between `pending` and the terminal response may leave nowhere to deliver it. Deployments whose commands can outlive a connection SHOULD use provisioned reply nodes. These are private nodes protected by broker access control, not topics protected by a filter: no other subscriber consumes from them.

**A reply-to address has no destination type.** `reply-to` carries an address. Some client APIs — JMS in particular — require a destination *type* that the wire does not supply, and will infer one. A responder in such a client MUST bind the supplied address as a point-to-point destination rather than relying on that inference: a dynamic reply node is private to one requester by definition. Where the inference is wrong the response is delivered nowhere and the requester simply times out, so this failure gives no diagnostic of its own.

**Reply-node readiness is client-library specific.** An application MUST NOT infer that a dynamic reply node is usable from the fact that a receiver object has been constructed. The broker assigns the address, and the point at which a client library makes it available differs:

| Client library | Broker-assigned address becomes available |
|---|---|
| Qpid Proton (Python) | on the link-opened callback |
| Qpid JMS (Java) | immediately — `createTemporaryQueue()` is synchronous |
| AMQPNetLite (C#) | on the attach callback |
| rhea (TypeScript) | on the `receiver_open` event |
| fe2o3-amqp (Rust) | as soon as the awaited `attach()` returns |

A command sent before the address exists has nowhere to be answered, and the failure is a silent timeout rather than an error. Requesters MUST therefore obtain the assigned address before publishing the command.

Note also that these libraries name the concept differently — JMS calls it a `TemporaryQueue`, AMQPNetLite a `Source` with `Dynamic = true`. This specification's term is *dynamic reply node*; no particular client API is implied.

**Payload encoding.** A command or response payload is JSON, and SHOULD be carried as an AMQP **data section** with `content-type: application/json`. An AMQP value section containing a string is also interoperable and is what some clients produce by default. A value section containing *binary* SHOULD NOT be used: it contradicts the accompanying content-type and at least one conformant AMQP client cannot decode it. Implementations MUST be prepared to receive either a data section or a value section containing a string, since client libraries differ in which they emit by default.

**Message and correlation identifiers are typed.** AMQP 1.0 defines `message-id` and `correlation-id` as a union of `ulong`, `uuid`, `binary` and `string`. The requirement that a response's `correlation-id` equal the request's `message-id` is therefore a statement about type as well as value: a `uuid` echoed back as the `string` of its canonical rendering is **not** equal, and a conformant requester MUST NOT treat it as such. Implementations SHOULD compare the identifiers themselves rather than a textual rendering of them — client libraries differ sharply here, and in at least one a `uuid` renders as the empty string, so a rendered comparison silently reports it as absent. A responder SHOULD echo the identifier unchanged in both value and type.

**Observability is not the same as conformance.** The normative rules above constrain what appears on the wire. Whether a client library lets an application *read* a given property is a separate matter: the JMS mapping, for instance, synthesises a destination from the consumer when the AMQP `to` is absent, so a JMS requester cannot distinguish a response that carried `to` from one that did not. This does not relax the requirement on the responder, and it is a property of that client rather than of this specification — other clients observe the same responses correctly. Conformance test suites SHOULD report such a case as a declared gap rather than as a passing assertion: an assertion that cannot fail is not evidence that the requirement was met.

**Sending to an address learned at runtime.** A command processor answers addresses it did not know when it established its links. Two mechanisms are conformant:

- It **MAY** use an AMQP anonymous sender — one with no fixed target, where each message's `to` property routes it — so a single link serves every requester. This is the preferred approach where available; brokers advertise it as `ANONYMOUS-RELAY` at connection establishment.
- It **MAY** instead establish, and cache, an addressed sender per reply node.

Anonymous terminus is a negotiated capability rather than a guaranteed one, so this specification does not require it. What is required is only that the response reaches the request's `reply-to`; how the processor gets it there is an implementation matter.

---

[← State Synchronization](06-state-synchronization.md) · [Specification contents](../README.md#specification-contents) · [Command Idempotency and Authenticated Identity →](08-command-idempotency-and-identity.md)
