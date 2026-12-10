# Roles and Architectural Qualities

[← Deferred and Won't Do](01-deferred-and-wont-do.md) · [Specification contents](../README.md#specification-contents) · [Requirements and Acceptance Criteria →](03-requirements.md)

## Roles

This specification defines three system roles and two operator roles. These terms are used consistently throughout the document and in the AsyncAPI specification.

| Role | Definition |
|------|------------|
| **TOPAS 3000A Data Publisher** (Data Publisher) | Any system publishing TOPAS 3000A conformant data. A UTC (Urban Traffic Control) system is the most common example, but a traffic event source acts in exactly the same role. |
| **TOPAS 3000A Broker** (the Broker) | The AMQP 1.0 message broker that distributes messages from Data Publishers to Data Subscribers. This is infrastructure, not a traffic management product. |
| **TOPAS 3000A Data Subscriber** (Data Subscriber) | Any system consuming TOPAS 3000A data — a UTMC Common Database, a control room dashboard, an analytics platform, or a third-party application. |
| **Publisher operator** | The person or team operating a Data Publisher. |
| **Subscriber operator** | The person or team operating a Data Subscriber. |

**Why these terms:** earlier drafts used "UTC system" for the publishing role and "UTMC system" for both the broker and the consuming role, alongside "UTMC receiver", "UTMC subscriber", "data provider" and "data subscriber" for the same concepts. Those terms carried two assumptions that do not hold:

- Not every Data Publisher is a UTC system. Traffic event and strategy data can reach the Broker from sources that are not urban traffic control systems, and later phases add more.
- A Data Subscriber is not a "UTMC system". The UTMC Common Database is one possible subscriber; the role is open to any system that wants the data.

Role names are capitalised when they refer to the defined role. Where this document names a specific product — most often the **UTMC Common Database** — it means that product and not the role in general.

## Architectural Qualities

| Quality | Description |
|---------|-------------|
| Interoperability | Open for all suppliers |
| Security | Zero trust approach by design |
| Extensibility | Backwards compatible, evolvable data model |
| Scalability | Must scale to any customer size (at least 10,000 objects per type, 100,000 in aggregate) |
| Testability | Easily testable via modern automation techniques |

---

[← Deferred and Won't Do](01-deferred-and-wont-do.md) · [Specification contents](../README.md#specification-contents) · [Requirements and Acceptance Criteria →](03-requirements.md)
