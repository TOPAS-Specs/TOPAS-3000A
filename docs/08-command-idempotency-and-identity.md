# Command Idempotency and Authenticated Identity

[← Command Messages](07-command-messages.md) · [Specification contents](../README.md#specification-contents) · [Domain Content: Plans and Faults →](09-domain-content.md)

**Duplicate commands.** AMQP may redeliver a message depending on settlement and recovery, and a requester that times out may retry. Re-executing `setPlan`, `reset` or `forceStage` is materially different from re-delivering a measurement, so command processing MUST be idempotent.

The idempotency key is the **authenticated AMQP principal** together with `commandCorrelationId` — not `x-originator`, which is self-asserted and so cannot bound anything. Given that key:

| Same principal and `commandCorrelationId`, and… | The processor MUST |
|---|---|
| the command is equivalent to the one already completed | return the stored result rather than execute again |
| the command differs — same id, `planNumber` 4 then 7 | reject it as a conflicting correlation identifier, and MUST NOT return the stored result |

**A retry is a new transport exchange.** The same application command may be re-sent with a different `message-id` and a different `reply-to` — the requester may have reconnected and opened a new dynamic reply node. The processor MUST answer each attempt using *that attempt's* transport identity:

| | |
|---|---|
| `to` | the attempt's own `reply-to` |
| `correlation-id` | the attempt's own `message-id` |
| payload | the stored result |

The **result** is replayed; the transport envelope MUST NOT be. Re-sending a stored envelope addresses a reply node that has probably gone away.

Where an equivalent command arrives while the first is still executing, the processor MUST NOT execute it again, and SHOULD register the new attempt so that the terminal response reaches its reply node too.

**Equivalence is judged on the application command**, canonically serialised after schema validation — not on the raw bytes, since `{"kind":"setPlan","planNumber":4}` and the same fields in another order are the same command. Transport properties (`message-id`, `reply-to`, `to`, `correlation-id`) are excluded. Application fields, `requestTime` included, are part of the identity: a re-send that changes one is not an exact retry and falls under the conflict rule above.

**Where the authenticated principal comes from.** Where command idempotency or authorisation depends on requester identity, that identity **MUST** originate from a trusted authentication context, and **MUST NOT** be derived solely from application-controlled AMQP message fields — including `user-id`, `x-originator`, or payload content.

A deployment **MUST** provide a mechanism by which the command processor obtains the authenticated principal. The mechanism is deployment-specific and **MAY** be supplied by the messaging implementation, by a trusted broker extension, or by a trusted ingress component:

| Pattern | Trust model |
|---|---|
| The broker exposes the validated principal to the consumer | Best case — consume that identity directly |
| A broker plugin or interceptor stamps a trusted identity property | The broker **MUST** overwrite or remove any client-supplied value of that property |
| A trusted ingress authenticates the sender and forwards the principal | The ingress becomes the security boundary |

In the second pattern, *overwrite* is the requirement, not *populate if absent*. A property that is only filled in when the client left it empty is `x-originator` with a more convincing name: a client that sets it first keeps control of it.

**If the messaging stack cannot make an authenticated principal available to the command processor, principal-dependent idempotency MUST NOT be claimed as implemented.**

**Qualifying a broker or deployment.** Before relying on a messaging stack to
supply requester identity, a deployment MUST demonstrate an identity that:

1. originates from the authenticated messaging context;
2. cannot be selected or forged by the message producer;
3. survives the asynchronous, queued delivery model;
4. is available at the point the command is actually processed.

All four must hold. The third and fourth are the ones most easily overlooked:
an identity available only while the producer's connection is open does not
survive a command that outlives it, which is why correlating a queued command
back to a live producer session is not a conformant substitute.

This is a property of the broker *and protocol path*, not of the broker
alone — the same broker may satisfy all four on one protocol and none on
another.

Implementers **MUST NOT** assume a broker provides one. Two properties are to be verified against the actual deployment rather than assumed:

- whether an authenticated identity is delivered to the *consumer* at all, and in which message section;
- whether the AMQP `user-id` field is validated. AMQP 1.0 defines `user-id` as set by the sending application; an intermediary *may* authenticate it, and is not required to. A broker that does not overwrite it offers no assurance whatever.

Verified on the reference broker (Apache Artemis 2.31.2), neither holds for an AMQP-to-AMQP path: with `populate-validated-user` enabled no validated user reaches an AMQP consumer, and a `user-id` set by a client authenticated as one principal is delivered unmodified while naming another. The broker does hold the authenticated identity — it reports `validatedUser` for the session through its management interface — so the deficiency is in **propagation to the consumer**, not in authentication.

The general conclusion, which applies well beyond this broker: **authenticating an AMQP connection does not by itself give a downstream consumer trustworthy knowledge of the producer's identity.** The broker may authenticate the producer for access control while the consuming application receives a message whose identity-bearing fields remain producer-controlled.

Correlating a queued command back to a live producer session through broker management is **NOT** a conformant substitute. A command may outlive the connection that sent it, and session identifiers are operational metadata rather than a durable property of the message.

**Idempotency retention.** A deployment MUST configure and disclose an *idempotency retention period* — how long a completed command's result remains replayable. It MUST be at least as long as the longest retry or recovery window the deployment supports; otherwise whether a retry is deduplicated or re-executed depends only on how long the caller took, which is not a property a client can reason about. This specification does not mandate a duration, because it depends on the deployment's recovery model.

Where command execution must remain idempotent across a processor restart, the store MUST be durable. An in-memory store is appropriate only where re-execution after a restart is acceptable.

The second row is what makes this retry-safety rather than mere duplicate suppression: silently returning the plan-4 result to a plan-7 request would report success for something that never happened. A canonical hash of the command payload is a straightforward way to decide equivalence.

How long a processor retains completed commands is a deployment decision, but it SHOULD exceed the subscriber's retry window.

**Security.** Authorisation belongs at the link, not in the payload:

- The `reply-to` address supplied by a requester MUST be **one of exactly two forms**, and a processor MUST reject anything else:
  - **(a)** a broker-created dynamic node established for that authenticated requester, or
  - **(b)** a provisioned node registered to that authenticated principal.

  A syntactically valid broker address is not sufficient. A command processor is typically highly privileged and can write almost anywhere, so accepting an arbitrary supplied address makes it a confused deputy: a requester authenticated as A could set `reply-to` to B's private node and have the processor deliver there on its behalf. Where provisioned nodes are used, binding them to a per-principal namespace makes the check mechanical — `replies/authority-a/...` is acceptable for principal `authority-a` and refused for `authority-b`.
- Authorisation to send commands, and to consume from a reply node, MUST be enforced against the authenticated mTLS principal.
- `x-originator` remains available for audit and tracing, but it is **not** a security primitive: it is self-asserted application data. Where it is used, a command gateway SHOULD derive it from the authenticated principal rather than trusting the value supplied, and MUST reject a value that contradicts it.

> **Note on link pairing.** OASIS also defines *AMQP Request-Response Messaging with Link Pairing*, which pairs a request and response link so `reply-to: "$me"` returns the response down the requester's own link, with no globally addressable reply node at all. It is architecturally cleaner still, but it is a separate specification rather than part of baseline AMQP 1.0 support, so this specification does not require it. A deployment whose broker and clients support it MAY use it.

---

[← Command Messages](07-command-messages.md) · [Specification contents](../README.md#specification-contents) · [Domain Content: Plans and Faults →](09-domain-content.md)
