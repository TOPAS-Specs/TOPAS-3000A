# Data Model and Message Types

[← Requirements and Acceptance Criteria](03-requirements.md) · [Specification contents](../README.md#specification-contents) · [Transport Architecture →](05-transport-architecture.md)

## Data Model

### Data Categories

| Category | Schema suffix | Description | Change Frequency |
|----------|---------------|-------------|------------------|
| Definition | `_definition` | Device/system identification and location | Rarely changes |
| Configuration | `_configuration` | Operational parameters and thresholds | Changes occasionally |
| Measurement | `_measurement` | Real-time readings, state, dynamic data | Changes frequently |
| Command | `_command` | Inbound control payloads | Event-driven |
| Command Response | `_command_response` | Command acknowledgement and result | Event-driven |
| Fault | `_fault` | Fault reports and lifecycle | Event-driven |
| Type | `_type` | Type catalogue / lookup definitions | Rarely changes |
| History | `_history` | Audit / event log entries | Append-only |

### Schema Format

TOPAS 3000A JSON Schemas are defined using JSON Schema draft 2020-12 and are the source artefacts for the AsyncAPI specification.

The schemas are authored via Pydantic v2 intermediate models that emit flat, camelCase, discriminator-aware JSON Schema files. Each domain produces one schema file per data category (e.g. `detector_definition-v1.0.json`, `detector_measurement-v1.0.json`). Shared types such as `Quality`, `Point`, and `AcknowledgementState` live in cross-file-referenced library schemas (`common-v1.0.json`, `fault_support-v1.0.json`).

The UTMCv1 data model (UTMC-TS004.006) was used as a reference during authoring but the schemas are **not** a mechanical conversion of the legacy XSD files. See the `README.md` for the rationale behind this approach.

**Class diagrams.** A class diagram for every domain, and one per message category, is generated from the schemas and kept in `Diagrams/` (Mermaid and PlantUML text, and PNG). They show the object structure at class level, which the use-case tables above do not.

**Schema identity.** Each schema's `$id` is the URL of its own file, `<base>/<domain>/<file>.json`, so the relative `../<domain>/<file>.json` references between schemas resolve when the schemas are served at their `$id` as well as on disk. The schemas are to be hosted on GitHub. Until that location is known the base is the placeholder `https://schemas.example.invalid/topas3000a/v1.0` (a reserved top-level domain that never resolves), held in a single constant, `SCHEMA_ID_BASE` in `bin/emit.py`. Replacing it is one change followed by regeneration. A test loads every schema into a registry keyed by `$id` and resolves every reference, so a mismatch between `$id` and reference paths fails the build.

## Use Cases - Message Types

TOPAS 3000A is delivered in stages. Stage 1 covers the most widely deployed equipment domains; Stage 2 adds the supporting domains. The domains that are not in scope are listed under [*Deferred and Won't Do*](01-deferred-and-wont-do.md#deferred-and-wont-do); they are not part of the emitted schemas, the channel list or the SDKs.

**Reading the tables.** The columns below carry these meanings:

| Column | Meaning |
|--------|---------|
| **Timeliness** | The publisher-side target for how long a message may take to reach the Broker, measured from the moment the underlying observation or event occurred to the moment the message is accepted by the Broker. It is not a periodicity, and it excludes Broker-to-subscriber delivery time, which the publisher does not control. A value such as `<3s` therefore means "published within 3 seconds of the event", not "published every 3 seconds". |
| **Historical** | Whether subscribers commonly need to retain this message type for later analysis. Informative — retention is a subscriber responsibility (see [*Historical Data Responsibility*](11-data-access-and-history.md#historical-data-responsibility)). |
| **Criticality** | How much a subscriber's function degrades without this message type. Informative. |
| **Failure Tolerance** | How long a subscriber can reasonably continue without a fresh message before the gap should be treated as a fault. |

Timeliness is a target on the publisher, not an instruction to subscribers. Whether a subscriber must act on a message's age is the subject of [*Message Timeliness and Staleness*](12-delivery-and-retention.md#message-timeliness-and-staleness) below, which is under review.

**Names.** The *Schema* column gives each message name in camelCase (`detectorMeasurement`). On the wire the channel is the dotted kebab form of the same name, `detector.measurement`, and the full list is under [*Channels*](14-asyncapi.md#channels). Command responses (`*CommandResponse`) and `SyncComplete` are replies: each has a schema and a message but no channel of its own (see [*Command Response Routing*](07-command-messages.md#command-messages)).

### Stage 1 Messages

#### Detector

| Schema | Use Case | Timeliness | Historical | Criticality | Failure Tolerance |
|--------|----------|------------|------------|-------------|-------------------|
| `detectorDefinition` | Catalogue with locations | 10s | Yes | High | <1h |
| `detectorConfiguration` | Threshold configuration | 10s | Yes | High | <1h |
| `detectorMeasurement` | Flow, speed, occupancy, queue, headway readings | <3s | Yes | High | <30m |
| `detectorCommand` | Reset, calibrate, set threshold | <5s | No | High | <5s |
| `detectorCommandResponse` | Command acknowledgement | <5s | No | High | <5s |
| `detectorFault` | Fault management | <3s | No | High | <1h |
| `detectorType` | Type catalogue lookup | <3s | No | High | <1h |
| `detectorHistory` | Audit log entries | <3s | Yes | High | <1h |

#### Traffic Signal

| Schema | Use Case | Timeliness | Historical | Criticality | Failure Tolerance |
|--------|----------|------------|------------|-------------|-------------------|
| `trafficSignalDefinition` | Controller identification and location | <5s | Yes | High | <1d |
| `trafficSignalConfiguration` | Sub-area, supplier, controller type | <3s | Yes | High | N/A |
| `trafficSignalMeasurement` | Mode, sub-mode, sub-area, plan line and signal-group timings | <3s | Yes | High | <1m |
| `trafficSignalCommand` | Set plan, force/hold stage, synchronise clock | <1s | No | High | <1m |
| `trafficSignalCommandResponse` | Command acknowledgement | <1s | No | High | <1m |
| `trafficSignalFault` | Fault information | <3s | No | High | <15m |
| `trafficSignalType` | Type catalogue lookup | <3s | No | High | <1d |
| `trafficSignalHistory` | Audit log entries | <3s | Yes | High | <1d |

#### Transport Link

| Schema | Use Case | Timeliness | Historical | Criticality | Failure Tolerance |
|--------|----------|------------|------------|-------------|-------------------|
| `transportLinkDefinition` | Link identification, start and end points | <5s | Yes | High | <1d |
| `transportLinkConfiguration` | SCOOT operational parameters | <3s | Yes | High | N/A |
| `transportLinkMeasurement` | SCOOT dynamic, ANPR journey time | <5s | Yes | High | <30m |
| `transportLinkCommand` | Set STOC, recalibrate, request status | <5s | No | High | <5s |
| `transportLinkCommandResponse` | Command acknowledgement | <5s | No | High | <5s |
| `transportLinkFault` | Fault information | <3s | No | High | <15m |
| `transportLinkType` | Link type / link status catalogue | <3s | No | High | <1d |
| `transportLinkHistory` | Audit log entries | <3s | Yes | High | <1d |

#### Shared Libraries

| Schema | Purpose |
|--------|---------|
| `common` | Coordinates, Point, Quality, CommandResponseStatus. Note: command response fields (status, responseTime, code, message) are inlined into each per-domain `*_command_response` schema rather than shared as a composite type. |
| `fault_support` | AcknowledgementState, FaultCategory, FaultStatus, FaultTypeDefinition. A library schema only: no channel is defined for it (see [*Fault Types*](09-domain-content.md#fault-types)). |

### Stage 2 Messages

Stage 2 adds the remaining device types and the supporting domains. Each follows the same per-category pattern as Stage 1; the messages a domain actually carries are listed under [*Channels*](14-asyncapi.md#channels), since not every domain has every category (a network object has no command, a strategy has a status).

| Domain | Notes |
|--------|-------|
| Network | Network topology: links, nodes, paths, turns and zones. No commands or faults |
| Strategy | Strategy definition, status and enable/disable trigger |
| Traffic Events | Accidents, incidents, roadworks and planned events |
| Transport Route | Route definition, configuration and measurement |

---

[← Requirements and Acceptance Criteria](03-requirements.md) · [Specification contents](../README.md#specification-contents) · [Transport Architecture →](05-transport-architecture.md)
