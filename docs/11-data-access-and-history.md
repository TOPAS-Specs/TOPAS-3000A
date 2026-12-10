# Data Access and History

[← Broker Requirements](10-broker-requirements.md) · [Specification contents](../README.md#specification-contents) · [Delivery, Staleness and Retention →](12-delivery-and-retention.md)

## Data Access Request Flow

The process for establishing data access between Data Publisher and Data Subscriber systems:

1. The Data Subscriber requests access to data, and the Data Publisher accepts or rejects the request. **This step is out of band.** It is an administrative and commercial exchange between the two organisations — it is not a TOPAS 3000A message, no channel carries it, and this specification does not define its form. Steps 2 onward are in scope and are specified here.
2. On acceptance, the Data Publisher supplies access details as an AsyncAPI specification — Broker hostname and port, TLS configuration, and the available channels
3. On acceptance, the Data Publisher issues the Data Subscriber a client certificate for mTLS
4. The Data Subscriber connects to the Broker with mTLS and subscribes to the channels it wants; it MAY subscribe to a subset rather than all of them
5. The Data Publisher publishes messages to the Broker
6. The Broker delivers messages to the Data Subscriber

If the request is rejected at step 1, no certificate is issued and no connection is possible.

```mermaid
sequenceDiagram
    participant Sub as Data Subscriber
    participant Publisher as Data Publisher
    participant Broker as TOPAS 3000A Broker
    
    Sub->>Publisher: 1. Request data access
    Publisher->>Sub: 2. Provide AsyncAPI spec<br/>& connection details
    
    alt Request Accepted
        Publisher->>Sub: 3. Issue client certificate<br/>(mTLS)
        Note over Sub: Configure subscription<br/>(optional: data subsets)
        Sub->>Broker: 4. Connect with mTLS<br/>& subscribe to topics
        Note over Broker,Publisher: Connection established
        Publisher->>Broker: 5. Publish messages
        Broker->>Sub: 6. Deliver messages
    else Request Rejected
        Publisher->>Sub: Access denied
    end
```

## Data Updates

| Update Type | Description |
|-------------|-------------|
| Full state publish | Every object of a type published in one batch. Sent on first connection, periodically as the Data Publisher is configured, and on request (see [*State Synchronization*](06-state-synchronization.md#state-synchronization)). |
| Delta Updates | Changes to measurements and faults as they occur |
| Synchronization | A sync batch delivered to a requester's reply node in answer to a `sync-request`, closed by a `SyncComplete`. A full publish triggered out of band is a permitted addition (see [*State Synchronization*](06-state-synchronization.md#state-synchronization)) |

## Historical Data Responsibility

**Fire-and-Forget Model:**

The TOPAS 3000A specification follows a fire-and-forget messaging model for data distribution:

- Data Publishers MUST NOT be required to store *previous* states of an object for this interface
- Data Publishers publish current state and events as they occur
- Once published to the Broker, the Data Publisher has fulfilled its responsibility for that message
- Historical data storage is NOT part of this specification

This is a limit on retaining history, not on serviceability. A Data Publisher MUST remain able to publish the **current** state of any object it publishes at all, on request, even where the message that first established that state was sent long ago and is no longer in Broker retention. Without that guarantee, a subscriber joining late — or recovering from an outage longer than the retention window — could never reach a complete view, and the synchronization mechanism described above would not work.

**Data Subscriber Responsibility:**

If historical data access is required for a use case:

- Data Subscribers MUST implement their own historical data storage
- Data Subscribers are responsible for capturing, storing, and managing historical records
- Data Subscribers SHOULD store messages with timestamps for temporal analysis
- Historical data retention periods are determined by Data Subscriber requirements, not this specification

**Rationale:**

- Simplifies Data Publisher implementation and reduces resource requirements
- Allows Data Subscribers to implement storage strategies suited to their specific needs
- Prevents duplication of storage across multiple subscribers
- Aligns with publish-subscribe pattern where publishers are stateless
- Enables Data Subscribers to implement different retention policies based on message criticality

**Implementation Notes:**

- Data Publishers MAY implement internal historical storage for their own operational purposes, but this is outside the scope of this specification
- Broker message retention (24 hours to 7 days) provides short-term catch-up capability only, not long-term historical access
- Data Subscribers requiring historical analysis SHOULD implement time-series databases or similar storage solutions

## Time and Time Zone Handling

Every message carries at least one timestamp, and traffic data is analysed in local wall-clock time — so how time is written on the wire, and what a subscriber may infer from it, both need stating.

**Wire format.** Timestamps use the [W3C profile of ISO 8601](https://www.w3.org/TR/NOTE-datetime), which is the subset most implementations mean when they say "ISO 8601":

- Every timestamp MUST be timezone-aware. Naive, offset-less timestamps MUST be rejected. This is already enforced: all timestamp fields resolve to a timezone-aware type and a naive value fails validation at parse time.
- A timestamp MUST carry the **local UTC offset that applied at the moment of generation** — `2026-07-15T10:30:00+01:00`, not the same instant normalised to `2026-07-15T09:30:00Z`. Both denote the same instant, but only the first records which local hour the observation belongs to. Normalising to `Z` at the publisher discards that, and it cannot be recovered downstream.

**Deployment time zone.** Offset alone does not identify a time zone — `+01:00` is BST in London and CEST in Berlin, and the two behave differently across a DST transition.

- A deployment MUST declare its IANA time zone identifier (e.g. `Europe/London`) as `x-deploymentTimezone` on the AsyncAPI server object.
- Subscribers MUST NOT infer a deployment's time zone from a message's UTC offset.
- Subscribers SHOULD use the declared identifier when bucketing or aggregating by wall-clock time.

**Why the offset matters here.** Traffic data is compared against the same local time on other days: flow at 08:15 in January against flow at 08:15 in July. Those are different UTC instants, but the same point in the traffic day, and an operator comparing them wants them in the same bucket. Carrying the generation offset plus the deployment identifier lets a subscriber do that without guessing.

**DST transitions.** The following is **guidance, not conformance**. The affected period is one hour twice a year and matters little to most subscribers; a subscriber whose use case genuinely depends on that hour will want it, and one that does not may ignore it entirely without becoming non-conformant.

- *Spring forward* — one wall-clock hour does not occur. It will contain no observations. A subscriber SHOULD treat that as "no such local time" rather than as missing or late data, so the gap is not raised as a fault.
- *Fall back* — one wall-clock hour occurs twice, giving two distinct instants for each local minute. A subscriber SHOULD retain both observations rather than letting the second overwrite the first. How they are then bucketed is the subscriber's choice: aggregating both into one wall-clock bucket and distinguishing them by offset (`01:30 BST` against `01:30 GMT`) are both reasonable, and this specification does not require either.
- Publishers need no special handling. Emitting the generation offset, as required above, already makes both hours unambiguous on the wire.

**Displays and audit.** Operator-facing displays SHOULD render times in the deployment time zone, showing the offset explicitly during a transition hour where the local time would otherwise be ambiguous. Audit logs SHOULD retain the original wire timestamp verbatim, offset included, so the original instant stays recoverable.

---

[← Broker Requirements](10-broker-requirements.md) · [Specification contents](../README.md#specification-contents) · [Delivery, Staleness and Retention →](12-delivery-and-retention.md)
