# Transport Architecture

[← Data Model and Message Types](04-data-model-and-messages.md) · [Specification contents](../README.md#specification-contents) · [State Synchronization →](06-state-synchronization.md)

## Protocol Selection: AMQP 1.0

AMQP v1.0 has been selected as the messaging protocol for TOPAS 3000A. This decision was made based on:
- Built-in error handling mechanisms
- Message queuing and exchange management
- Reduced implementation complexity
- Protocol-level efficiency for high-frequency data exchange

## Message Serialization

**JSON Format:**
- All messages MUST be serialized using JSON (JavaScript Object Notation)
- Message schemas are defined using JSON Schema format
- AsyncAPI specification defines the complete message structure and validation rules

**Rationale:**
- Human-readable for debugging and development
- Wide language support and tooling availability
- Native support in AsyncAPI specification
- Balance between efficiency and interoperability

## Architecture

The system follows a simple publish-subscribe pattern where Data Publishers publish messages to a broker, and Data Subscribers subscribe to receive them.

```mermaid
graph LR
    Publisher[Data Publisher]
    Broker[TOPAS 3000A Broker<br/>AMQP 1.0]
    Sub1[Data Subscriber 1]
    Sub2[Data Subscriber 2]
    SubN[Data Subscriber N]
    
    Publisher -->|AMQP v1.0<br/>Publish| Broker
    Broker -->|AMQP v1.0<br/>Subscribe| Sub1
    Broker -->|AMQP v1.0<br/>Subscribe| Sub2
    Broker -->|AMQP v1.0<br/>Subscribe| SubN
    
    style Publisher fill:#e1f5ff
    style Broker fill:#fff4e1
    style Sub1 fill:#e8f5e9
    style Sub2 fill:#e8f5e9
    style SubN fill:#e8f5e9
```

## Messaging Model

The TOPAS 3000A messaging architecture follows these principles:

**Simple Publish-Subscribe Pattern**
- Data Publishers publish messages to the broker
- Data Subscribers subscribe to receive messages
- The broker handles message distribution to multiple subscribers
- No special broker-side filtering is required as part of the standard

**Message Flow**
- Data Publisher → Broker → Data Subscriber(s)
- One Data Publisher can publish to multiple Data Subscribers via the broker
- Each Data Subscriber subscribes independently

**Message Scope**
- Some messages carry the complete state of an object (e.g., configuration, definitions)
- Others carry only what changed (e.g., detector state changes)
- Either way, a Data Subscriber cannot reach a complete view by waiting. It has heard nothing about an object that has not published since the subscriber connected, whatever the scope of the messages that object sends. Reaching complete current state is therefore a synchronization problem, not a consequence of any message being a delta — see [*State Synchronization*](06-state-synchronization.md#state-synchronization)

---

[← Data Model and Message Types](04-data-model-and-messages.md) · [Specification contents](../README.md#specification-contents) · [State Synchronization →](06-state-synchronization.md)
