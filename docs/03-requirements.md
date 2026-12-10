# Requirements and Acceptance Criteria

[← Roles and Architectural Qualities](02-roles-and-qualities.md) · [Specification contents](../README.md#specification-contents) · [Data Model and Message Types →](04-data-model-and-messages.md)

## Requirements Notation

Keywords follow BCP 14 ([RFC 2119](https://www.rfc-editor.org/info/rfc2119), [RFC 8174](https://www.rfc-editor.org/info/rfc8174)):
- **MUST**, **MUST NOT**, **REQUIRED**, **SHALL**, **SHALL NOT** - Absolute requirements
- **SHOULD**, **SHOULD NOT**, **RECOMMENDED** - Strong preference with valid exceptions
- **MAY**, **OPTIONAL** - Truly optional

## Acceptance Criteria

### AC1 - Publication
The interface MUST be published to the UTMC group and/or TOPAS for industry stakeholder review.

### AC2 - Data Model
The interface MUST contain a data model replacing UTMC Object Model (UTMC-TS004.006) for:
- Traffic Signals
- Detectors
- Transport Link
- Fault

### AC3 - Extensibility
Additional data objects MAY be agreed between vendors.

### AC4 - Data Transfer
| Ref | Requirement |
|-----|-------------|
| AC4 | Clearly defined data transfer methodology |
| AC4-1 | Transfer data at different cadences (1 second to event-driven) |
| AC4-2 | Reasonably efficient network bandwidth usage |
| AC4-3 | Data need not be human readable in transport |

### AC5 - Security
| Ref | Requirement |
|-----|-------------|
| AC5 | Authenticated and encrypted system-to-system communication using TCP/IP |
| AC5-1 | Secure data in transport over the internet |
| AC5-2 | VPN MUST NOT be required |
| AC5-4 | Transport encryption MUST use TLS 1.3 (RFC 8446). TLS 1.2 and earlier MUST NOT be offered or accepted. |
| AC5-3 | Where requester identity affects command semantics, a deployment MUST demonstrate a trusted propagation mechanism from the authenticated messaging context to the command processor. Sender-controlled message fields are explicitly insufficient. |

**Transport authorisation and application identity are separate concerns.**
Authenticating a connection answers *"may this client send here?"*. It does
not, by itself, answer *"who issued this command?"* at the point the command
is processed:

```
Producer
   |
   |  SASL / mTLS
   v
Broker
   |
   |  "user-a may SEND here"       <- transport authorisation
   v
queued command
   |
   v
Command Processor
   |
   |  "who issued this command?"   <- application identity
```

The first does not deliver the second. A broker may authenticate a producer
for access control while the consuming application receives a message whose
identity-bearing fields remain producer-controlled — verified behaviour on
the reference broker, not a theoretical concern.

This boundary is not specific to idempotency. Anything that attributes a
command to a requester meets it: audit trails, operational accountability
logging, per-originator rate limiting, and command approval rules all
require an identity the requester could not have chosen.


### AC6 - Scalability
| Ref | Requirement |
|-----|-------------|
| AC6 | A conformant deployment MUST scale to at least 10,000 definitions per object type (e.g. 10,000 traffic signals, 10,000 detectors) |
| AC6-1 | Costs scale linearly at worst; economies of scale preferred |
| AC6-2 | Either system can provide data to multiple consumers without performance impact |
| AC6-3 | A conformant deployment MUST scale to at least 100,000 objects in aggregate across all object types, recognising that some types — most notably detectors — carry a multiplier relative to junction count |
| AC6-4 | Data Publisher real-time control performance MUST NOT be impacted by data export at these scale targets |

### AC7 - Robustness
| Ref | Requirement |
|-----|-------------|
| AC7 | Handle failure gracefully |
| AC7-1 | Catch up with missed data after communication failure (configurable limit) |
| AC7-2 | Ignore unknown data types |
| AC7-3 | Data reliability is more important than speed |

### AC8 - Backwards Compatibility
| Ref | Requirement |
|-----|-------------|
| AC8 | Future changes remain backwards compatible and easily extensible |
| AC8-1 | Support vendor-specific data model extensions |
| AC8-2 | Aim to fully replace the UTMCv1 CORBA interface in the future |

### AC9 - Language Independence
Avoid lock-in to specific programming languages.

### AC10 - Code Generation
Enable code generation using modern, widely accepted technologies.

### AC11 - Open Source
Use appropriate Open-Source Software and tools for standardising the test process.

---

[← Roles and Architectural Qualities](02-roles-and-qualities.md) · [Specification contents](../README.md#specification-contents) · [Data Model and Message Types →](04-data-model-and-messages.md)
