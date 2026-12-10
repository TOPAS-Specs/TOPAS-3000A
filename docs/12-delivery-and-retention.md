# Delivery, Staleness and Retention

[← Data Access and History](11-data-access-and-history.md) · [Specification contents](../README.md#specification-contents) · [Security →](13-security.md)

## Message Timeliness and Staleness

Messages include timestamps to enable subscribers to determine data freshness. Subscribers MUST implement staleness checking on their message timeliness.

**Staleness Rules:**

The threshold for a message is the timeliness stated for it in the use-case tables. A message older than its threshold is *stale*. What a subscriber does with a stale message is governed by the *Implementation* rules below: checking is a MUST, discarding or flagging is a SHOULD, and using stale data for a critical operation is a MUST NOT. Whether discarding should itself become mandatory is an open question for the working group.

| Timeliness Requirement | Staleness Threshold | Stale when |
|------------------------|---------------------|------------|
| <1s | 1 second | Older than 1 second |
| <3s | 3 seconds | Older than 3 seconds |
| <5s | 5 seconds | Older than 5 seconds |
| 10s | 10 seconds | Older than 10 seconds |
| <1m | 1 minute | Older than 1 minute |
| <5m | 5 minutes | Older than 5 minutes |
| <15m | 15 minutes | Older than 15 minutes |
| <30m | 30 minutes | Older than 30 minutes |
| <1h | 1 hour | Older than 1 hour |

**Implementation:**
- Each message MUST include a timestamp indicating when the data was generated
- Subscribers MUST compare message timestamp against current time
- If message age exceeds the timeliness requirement, the message SHOULD be discarded or flagged as stale
- Stale data MUST NOT be used for critical operations (e.g., strategy decisions, real-time displays)

**Example:** A `trafficSignalMeasurement` message with timeliness requirement of <3s that arrives 5 seconds after generation is considered stale and should not be used for strategy input.

## Error Handling for Subscribers

A subscriber MUST keep working when something goes wrong, and MUST NOT damage the broker or other subscribers while it does so. The rules below are the whole of the normative requirement; *Implementation guidance* after them is informative.

**Requirements:**
- A subscriber MUST attempt automatic reconnection after a connection failure, and MUST NOT assume the broker is available.
- A subscriber MUST discard a message that is not valid JSON or does not validate against its schema, and MUST continue processing the messages that follow.
- A subscriber MUST ignore a message type it does not know (AC7-2, forward compatibility).
- A subscriber MUST NOT block the broker. If it cannot keep up with the message rate, it handles that locally.

**Implementation guidance (informative):**
- *Reconnection.* Exponential backoff is the usual approach: retry after 1 second, doubling to a maximum of 60 seconds. Log each failure for operational monitoring.
- *Invalid messages.* Log the error with the message id so an operator can trace it. Alert an operator if the data is critical.
- *Missing data.* If expected periodic messages stop arriving, alert an operator after about twice the expected interval, or, for critical data such as `trafficSignalMeasurement`, once the failure tolerance period is exceeded. A subscriber MAY request a full state synchronisation (see [*State Synchronization*](06-state-synchronization.md#state-synchronization)) when it detects a gap.
- *Duplicates.* The broker delivers at least once (see [*AMQP Broker Requirements*](10-broker-requirements.md#amqp-broker-requirements)), so a subscriber SHOULD deduplicate using message ids, process each unique message once, and log detected duplicates for monitoring.
- *Backpressure.* Use local queuing with overflow handling. When the queue is full, discard the oldest non-critical messages first, and prioritise critical ones (faults, commands).

## Message Retention and Durability

The broker configuration determines message retention and durability characteristics:

**Broker Responsibilities:**

| Aspect | Requirement | Level |
|--------|-------------|-------|
| Message persistence | Messages SHOULD be persisted to disk | SHOULD |
| Retention period | Minimum 24 hours for all message types | SHOULD |
| Queue durability | Queues SHOULD survive broker restart | SHOULD |
| Message acknowledgment | Support AMQP acknowledgment mechanism | MUST |
| Delivery guarantee | At-least-once delivery | MUST |

**Retention Guidelines by Message Type:**

| Message Category | Minimum Retention | Rationale |
|------------------|-------------------|-----------|
| Definition messages | 7 days | Rarely change, needed for new subscribers |
| Configuration messages | 7 days | Infrequent changes, needed for synchronization |
| Dynamic/measurement messages | 24 hours | High frequency, historical access via separate system |
| Fault messages | 7 days | Important for audit trail and analysis |
| Command messages | 24 hours | Audit trail for operational actions |

**Subscriber Catch-Up:**
- When subscriber reconnects after disconnection, it SHOULD receive messages retained during outage
- Retention period limits maximum catch-up window (per AC7-1)
- If disconnection exceeds retention period, subscriber MUST request full state synchronization
- Broker MAY implement per-subscriber queue limits to prevent resource exhaustion

**Publisher Responsibilities:**
- Publisher SHOULD wait for broker acknowledgment before considering message sent
- Publisher MAY implement local buffering for broker unavailability
- Publisher SHOULD alert operator if broker unavailable for extended period (>5 minutes)

**Operational Monitoring:**
- Broker SHOULD expose metrics for queue depth, message rates, and retention usage
- Operators SHOULD monitor these metrics to ensure system health
- Alerts SHOULD be configured for queue depth exceeding thresholds

---

[← Data Access and History](11-data-access-and-history.md) · [Specification contents](../README.md#specification-contents) · [Security →](13-security.md)
