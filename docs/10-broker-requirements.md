# Broker Requirements

[← Domain Content: Plans and Faults](09-domain-content.md) · [Specification contents](../README.md#specification-contents) · [Data Access and History →](11-data-access-and-history.md)

## Requirements

| Requirement | Level |
|-------------|-------|
| Message-driven architecture with broker pattern | MUST |
| AMQP standard version 1.0 | MUST |
| Data Publisher acts as message publisher | MUST |
| Data Subscriber acts as message subscriber | MUST |
| Broker responsibility of the Data Publisher | SHOULD |
| Broker MAY distribute to multiple Data Subscribers | MAY |
| Conformance depends on Broker-side filtering | MUST NOT |
| mTLS authentication | MUST |
| AsyncAPI specification provided | MUST |

## AMQP Broker Requirements

**Broker Agnostic Specification:**

This specification is broker-agnostic and does not mandate a specific AMQP broker implementation. Any AMQP 1.0 compliant broker MAY be used, provided it supports the required features listed below.

**Minimum Required Features:**

The AMQP broker MUST support the following features to be compatible with this specification:

| Feature | Requirement | Level | Description |
|---------|-------------|-------|-------------|
| AMQP 1.0 Protocol | Full compliance with AMQP 1.0 specification | MUST | Core protocol support |
| TLS 1.3 | Support TLS 1.3 for transport encryption, and refuse earlier versions | MUST | Secure transport. TLS 1.3 is the current recommended protocol: a faster handshake and stronger default security (RFC 8446) |
| X.509 Client Certificates | Mutual TLS authentication using client certificates | MUST | mTLS authentication |
| Publish-Subscribe Pattern | Topic-based publish-subscribe messaging | MUST | Core messaging pattern |
| Message Persistence | Durable message storage to disk | SHOULD | Reliability and catch-up capability |
| Queue Durability | Queues survive broker restart | SHOULD | System resilience |
| Message Acknowledgment | AMQP acknowledgment mechanism | MUST | Delivery confirmation |
| At-Least-Once Delivery | Guarantee message delivery at least once | MUST | Reliability requirement |
| Multiple Subscribers | Support multiple concurrent subscribers per topic | MUST | Multi-consumer support |
| Message Retention | Configurable message retention period | SHOULD | Catch-up after disconnection |
| JSON Message Support | Handle JSON payloads without transformation | MUST | Message format compatibility |

**Recommended Features:**

The following features are RECOMMENDED but not required:

| Feature | Level | Benefit |
|---------|-------|---------|
| Message TTL (Time-To-Live) | RECOMMENDED | Automatic stale message cleanup |
| Dead Letter Queues | RECOMMENDED | Handle undeliverable messages |
| Management API | RECOMMENDED | Operational monitoring and management |
| Metrics/Monitoring | RECOMMENDED | Performance and health monitoring |
| High Availability | RECOMMENDED | Broker clustering for resilience |
| Message Filtering | OPTIONAL | Subscriber-side filtering (not required by spec) |
| Message Compression | OPTIONAL | Bandwidth optimization |

**Broker Selection Considerations:**

When selecting an AMQP broker, Data Publishers SHOULD consider:

- **Scalability**: Ability to handle message volumes at the AC6 scale targets (at least 10,000 objects per type, 100,000 in aggregate)
- **Performance**: Message throughput sufficient for timeliness requirements (<1s to <5s)
- **Operational Maturity**: Production-ready with stable releases and support
- **Resource Requirements**: CPU, memory, and storage needs
- **Licensing**: Compatible with organizational requirements
- **Vendor Support**: Availability of commercial support if required

**Common AMQP 1.0 Brokers:**

Examples of AMQP 1.0 compliant brokers that MAY be suitable (non-exhaustive list):

- Apache Qpid Dispatch Router (note: project maintenance has slowed; evaluate current status)
- Apache ActiveMQ Artemis
- RabbitMQ (native AMQP 1.0 from v4.0; earlier versions require AMQP 1.0 plugin)
- Azure Service Bus
- Amazon MQ
- Red Hat AMQ

**Note:** This specification does not endorse any specific broker implementation. The choice of broker is a vendor decision based on operational requirements.

**Broker Configuration:**

Data Publishers MUST provide Data Subscribers with:
- Broker connection details (hostname, port)
- Required TLS configuration
- Topic/queue naming conventions
- AsyncAPI specification documenting available channels
- Client certificate for mTLS authentication

**Interoperability Testing:**

Implementations SHOULD be tested against multiple AMQP broker implementations to ensure true broker-agnostic compatibility.

---

[← Domain Content: Plans and Faults](09-domain-content.md) · [Specification contents](../README.md#specification-contents) · [Data Access and History →](11-data-access-and-history.md)
