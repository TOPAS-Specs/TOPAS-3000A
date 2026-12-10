# TOPAS 3000A Specification For Consultation

## Overview

TOPAS 3000A is the successor to the centre-to-centre interface of the UTMC family of specifications (UTMCv1): a modern replacement for its legacy CORBA-based interface between applications and services and the Common Database. The standard aims to create an open, interoperable environment for intelligent traffic systems while addressing the limitations of the original UTMCv1 interface.

It does not address the SNMP based roadside interface, UG405, which is outside its scope and unaffected by it, nor any of the other existing legacy interfaces.

### Heritage and naming

UTMC (Urban Traffic Management and Control) is the family of UK open specifications first published from 1997, and the functional concept behind them: open interfaces between systems from different suppliers, a shared object model for traffic management data, and procurement that is not tied to a single vendor. The specifications are maintained by the UTMC group, which is the organisation, as distinct from the concept.

TOPAS 3000A is the direct successor to one part of that family, the centre-to-centre interface (UTMCv1), and continues those principles. The other parts of the family, including the SNMP-based roadside interface UG405, are not covered by this specification and are not superseded by it.

That heritage is deliberately retained:

- The data model is derived from the UTMC Object Model (UTMC-TS004.006) and its successors, and the legacy object names are preserved for traceability throughout this document.
- The **UTMC Common Database** remains a named consumer of this interface — one Data Subscriber among others, not the only one.
- The specification continues to be published to the UTMC group and TOPAS for industry review (AC1).

The change of name reflects a change of custodianship and transport, not a break with UTMC's purpose. TOPAS 3000A is the successor to the UTMCv1 centre-to-centre interface, and the only designation this specification uses for itself.

### Source of truth

The Pydantic models under `topas_3000_model/` are the **normative source of truth** for TOPAS 3000A data structures. JSON Schema, the AsyncAPI document, generated SDKs and diagram sources are **derived artefacts** and **MUST NOT** be edited independently. Any change to a derived artefact **MUST** originate from the corresponding model or from the generation pipeline.

```mermaid
flowchart TD
    M["<b>topas_3000_model/</b><br/>Pydantic models<br/><i>source of truth</i>"]
    S["<b>Schemas/</b><br/>JSON Schema, draft 2020-12"]
    A["<b>Schemas_asyncapi/</b> and <b>asyncapi.yaml</b><br/>AsyncAPI document"]
    K["<b>SDKs</b><br/>Python, Java, C#, TypeScript, Rust"]
    G["<b>Diagrams</b><br/>UML, ERD, Mermaid"]
    CI{{"CI drift gate<br/>clear, regenerate, compare"}}
    X[("UTMCv1_xml/<br/>provenance only")]

    M -- "bin/emit.py" --> S
    S -- "bin/emit_asyncapi.py" --> A
    A -- "asyncapi_clients/generator" --> K
    S -- "bin/generate_diagrams.py" --> G
    S -.-> CI
    A -.-> CI
    K -.-> CI
    G -.-> CI
    X -. "informs, never an input" .-> M

    classDef truth fill:#d9ead3,stroke:#38761d,stroke-width:2px,color:#000
    classDef derived fill:#fff2cc,stroke:#bf9000,color:#000
    classDef gate fill:#f4cccc,stroke:#990000,color:#000
    classDef prov fill:#eeeeee,stroke:#999999,color:#000
    class M truth
    class S,A,K,G derived
    class CI gate
    class X prov
```

*Derived artefacts are generated from the models and never edited by hand. Solid arrows are generation steps; dotted arrows into the gate show what it checks.*

This is enforced rather than asserted. CI clears the generated trees, regenerates them from the models, and fails if committed output differs — so a hand-edited schema, or a model change committed without regenerating, breaks the build. The trees are cleared first deliberately: `git diff` compares content, so a file the generators no longer produce would otherwise survive unchanged and escape the check.

`UTMCv1_xml/` contains historical reference material used to inform the design of these models. It is **provenance, not an input**: it takes no part in schema generation and does not override the models. A discrepancy between a UTMCv1 XSD and a TOPAS 3000A schema is not by itself a defect in the schema.

### Relationship to UTMCv1

TOPAS 3000A uses the UTMCv1 data model (UTMC-TS004.006) as a base to work from, but it is **not backwards compatible** with the original CORBA-based UTMC centre-to-centre protocol (referred to as UTMCv1 in this document).

**Source documents by domain.** UTMC-TS004.006 and its UML annex (UTMC-TS004.0061:2010) are the base for most domains. **Traffic signals are derived from UTMC-TS004.0064bis:2017 (*Objects — Traffic Signals*, Sep 17) instead**, which supersedes the 2010 traffic signal objects by direct reference. The 2010 traffic signal profile was carried alongside the 2017 one during review and has since been removed.

**What compatibility means here.** TOPAS 3000A does not interoperate with UTMCv1 on the wire, and is not intended to. The compatibility aim is narrower and about migration: a data concept that UTMCv1 could express and that is still needed SHOULD remain expressible in TOPAS 3000A, so a deployment can move across without losing information. Where the chosen source document omits something the older model carried and implementers still need, it SHOULD be added back to the TOPAS 3000A model rather than the deployment being told to drop it.

Key differences:
- **Protocol**: TOPAS 3000A uses AMQP 1.0 over TCP/IP; UTMCv1 uses CORBA/IIOP
- **Wire Format**: TOPAS 3000A uses JSON; UTMCv1 uses CORBA CDR encoding
- **Security**: TOPAS 3000A uses mTLS; UTMCv1 relies on network-level security
- **Architecture**: TOPAS 3000A uses publish-subscribe messaging; UTMCv1 uses request-response RPC

**Compliance Statement**: A system that is TOPAS 3000A compliant is not required to be UTMCv1 compliant, and vice versa. The two protocols are not interoperable without a translation gateway.

### Purpose

Replace the outdated CORBA centre-to-centre interface (UTMCv1) with a modern, secure, and scalable solution that:
- Reduces integration costs for local authorities
- Lowers the barrier to entry for new market participants
- Enables real-time data sharing
- Uses widely available IT skills and technologies

### Scope

Initial focus is on the interface between Data Publishers and Data Subscribers — including, but not limited to, the UTMC Common Database — covering the domains that are in scope:
- Traffic Signals
- Detectors
- Transport Links
- Transport Routes
- Network (links, nodes, paths, turns and zones)
- Traffic Events (accidents, incidents, roadworks and planned events)
- Strategy
- Faults (a catalogue shared by the device domains)

TOPAS 3000A covers the centre-to-centre interface only. Anything not in this list is deferred, will not be done, or is outside its scope (such as the SNMP-based roadside interface, UG405); see [*Deferred and Won't Do*](docs/01-deferred-and-wont-do.md#deferred-and-wont-do).

In its current stages the object types are those held by UTC systems. The interface itself is not limited to them: additional object types SHOULD be requested as extensions to this specification rather than defined in a parallel standard, so that publishers and subscribers of other data continue to share one interface.

---

## Specification contents

The specification is split into the documents below, in reading order. This page is the overview; the detail lives in [`docs/`](docs/).

**Framing**

| Document | Covers |
|---|---|
| [Deferred and Won't Do](docs/01-deferred-and-wont-do.md) | What is not in scope today, what will never be, and what is unaffected |
| [Roles and Architectural Qualities](docs/02-roles-and-qualities.md) | The parties in the interface and the qualities it is designed for |
| [Requirements and Acceptance Criteria](docs/03-requirements.md) | How MUST and SHOULD are used, and acceptance criteria AC1 to AC11 |

**Model**

| Document | Covers |
|---|---|
| [Data Model and Message Types](docs/04-data-model-and-messages.md) | Data categories, schema format, and the Stage 1 and Stage 2 message types |

**Protocol**

| Document | Covers |
|---|---|
| [Transport Architecture](docs/05-transport-architecture.md) | Why AMQP 1.0, serialization, the architecture and the messaging model |
| [State Synchronization](docs/06-state-synchronization.md) | Sync batches and requested sync |
| [Command Messages](docs/07-command-messages.md) | Commands, reply addressing and response streams |
| [Command Idempotency and Authenticated Identity](docs/08-command-idempotency-and-identity.md) | Duplicate commands, the authenticated principal and qualifying a broker |
| [Domain Content: Plans and Faults](docs/09-domain-content.md) | Traffic signal plan structure, fault types, severity and urgency |
| [Broker Requirements](docs/10-broker-requirements.md) | What the AMQP broker must provide |
| [Data Access and History](docs/11-data-access-and-history.md) | Data access flow, updates, historical data and time handling |
| [Delivery, Staleness and Retention](docs/12-delivery-and-retention.md) | Timeliness, subscriber error handling, retention and durability |

**Security and interface**

| Document | Covers |
|---|---|
| [Security](docs/13-security.md) | Mutual TLS, certificates and additional measures |
| [AsyncAPI Specification](docs/14-asyncapi.md) | The AsyncAPI document, message headers and channels |

**Conformance**

| Document | Covers |
|---|---|
| [TOPAS 3000A Schema Inventory](docs/15-schema-inventory.md) | The schemas, legacy objects not carried forward, implementation notes |
| [Conformance Testing](docs/16-conformance-testing.md) | Testing responsibility, certification and the conformance framework |

**Reference**

| Document | Covers |
|---|---|
| [References, Definitions and Abbreviations](docs/17-reference.md) | References, definitions and abbreviations |
