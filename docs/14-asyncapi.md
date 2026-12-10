# AsyncAPI Specification

[← Security](13-security.md) · [Specification contents](../README.md#specification-contents) · [TOPAS 3000A Schema Inventory →](15-schema-inventory.md)


The interface is defined using [AsyncAPI](https://www.asyncapi.com/en) 2.6.0 specification.

**Version Selection Rationale:**

AsyncAPI 2.6.0 was selected over the newer 3.x versions for the following reasons:

- **Tooling Maturity**: AsyncAPI 2.6.0 has broader tooling support and more mature code generators
- **Stability**: Version 3.0 introduced breaking changes (decoupled channels from operations, revised parameter objects) that are still being adopted by the ecosystem
- **Industry Adoption**: Most production implementations currently use 2.x versions
- **Migration Path**: When AsyncAPI 3.x tooling matures and industry adoption increases, a migration guide will be provided

**Future Migration:**

Migration to AsyncAPI 3.x will be considered when:
- Code generation tools fully support 3.x features
- Industry tooling ecosystem has stabilized
- A clear migration path can be documented without breaking existing implementations

## The AsyncAPI document and the schemas

The AsyncAPI document is generated from the JSON Schemas, so the data model and the messaging interface cannot disagree. How it is generated is a build matter and not part of this specification. What this specification requires of the result is:

- **Channels.** One channel per schema file that is published or requested, named `{domain}.{category}` (see *Channel Naming Convention*). Data channels (definition, configuration, measurement, fault, type, history) are published by the Data Publisher. Command channels and `{domain}.sync-request`, one per data-bearing domain, are written to by a Data Subscriber (see [*State Synchronization*](06-state-synchronization.md#state-synchronization)).
- **No reply channels.** Command responses and `SyncComplete` have no channel. Each is a reply, sent to the requester's `reply-to` address; the pairing is declared on the request channel by the `x-amqp1-request-reply` extension (see *Request and reply in the AsyncAPI document*).
- **Messages.** Each channel and each reply message references its schema by `$ref` and carries the `topasEnvelope` or `topasRequestReply` trait. **There is no JSON body envelope.** The payload is the object itself, and the routing metadata a body envelope would have carried lives in AMQP application properties (see *Message Properties*), so a broker can filter without deserialising payloads.
- **Security.** The document declares X.509 mutual TLS as its security scheme, and TLS 1.3 as the only permitted protocol version (see [*Security*](13-security.md#security)).

**Message Properties:**

A TOPAS 3000A message body is the payload object alone. Routing and sync metadata are carried in AMQP application properties, so a broker can filter and route without deserialising the body. The `topasEnvelope` message trait in `asyncapi.yaml` declares them, apart from `x-originator`, which only request and reply messages carry and the `topasRequestReply` trait declares (see below):

| Property | Type | Meaning |
|----------|------|---------|
| `x-message-mode` | `sync` \| `delta` | Publication scope. `sync` is the complete current state of the objects of this type; `delta` is only what changed. The payload schema is identical for both |
| `x-content-type` | string | Payload schema reference matching the channel and version, e.g. `detector.measurement-v1.0` |
| `x-geo-tile` | string | Geographic tile code for location-based filtering. The publisher computes it from the object's location at publish time |
| `x-geo-tile-system` | `geohash` \| `s2` \| `intercor` | Encoding of `x-geo-tile`. Required if `x-geo-tile` is set. `geohash` is recommended |
| `x-sync-id` | uuid | Identifies a sync batch. Required when `x-message-mode` is `sync` |
| `x-sync-sequence` | integer ≥ 1 | 1-based position within the batch. Required when `x-message-mode` is `sync` |
| `x-sync-total` | integer ≥ 1 | Total messages in the batch. The batch is complete when sequence equals total. Required when `x-message-mode` is `sync` |
| `x-sync-request-id` | integer ≥ 0 | Echoes the `syncCorrelationId` of the `SyncRequest` that triggered the batch. Absent on a publisher-initiated republication |
| `x-originator` | string | Identity the sender asserts for itself, on request/reply messages only. Audit and tracing only, and never an authority (see [Duplicate commands](08-command-idempotency-and-identity.md)) |

`x-message-mode` and `x-content-type` MUST be present on every data message (definition, configuration, measurement, fault, type, history and the Stage 2 equivalents). When `x-message-mode` is `sync`, `x-sync-id`, `x-sync-sequence` and `x-sync-total` MUST also be present. `x-geo-tile-system` MUST be present whenever `x-geo-tile` is. Command requests, command responses, sync requests and `SyncComplete` are not data messages; they are correlated by `reply-to`, `message-id` and `correlation-id` and by their own payload identifiers, and none of the data properties is required on them.

In `asyncapi.yaml` the two kinds are two message traits. Data messages carry `topasEnvelope`, whose header schema states the rules above, including the conditional requirement for sync batches. Request and reply messages carry `topasRequestReply`, which declares only the optional `x-originator`.

**Direction.** Every channel declares both `publish` and `subscribe`, because the document describes the Broker rather than one participant, so the direction of travel cannot be read from them. Each channel therefore carries `x-sender`, naming the role that sends on it: `data-subscriber` on every command and sync-request channel, `data-publisher` on every other channel.

**Request and reply in the AsyncAPI document.** AsyncAPI 2.6 cannot express request/reply: its AMQP 1.0 binding is effectively empty and first-class request/reply arrived in 3.0. Each command and sync-request channel therefore carries an `x-amqp1-request-reply` extension (specification extensions are permitted, and generic 2.6 tooling ignores an `x-` key). It names the reply message, the `reply-to` property the requester supplies, the `to` property the response sets from it, the transport correlation (`message-id` → `correlation-id`), the application correlation property (`commandCorrelationId`, or `syncCorrelationId` for a sync), and `fanout: false`. A response *channel* would describe an address that does not exist at runtime, which provisioning tooling could reasonably act on, so none is defined. The extension maps onto `operation.reply` when the document moves to AsyncAPI 3.x.

**Channel Naming Convention:**

Channel names are `{domain}.{category}` in lower-case. `{domain}` is the domain's directory name with underscores replaced by hyphens; `{category}` is the remainder of the schema filename, likewise hyphenated and without the `-v1.0.json` suffix. A dot separates the two:

| Schema file | Channel |
|-------------|---------|
| `detector_measurement-v1.0.json` | `detector.measurement` |
| `traffic_signal_command-v1.0.json` | `traffic-signal.command` |
| `traffic_event_accident-v1.0.json` | `traffic-event.accident` |
| `network_node-v1.0.json` | `network.node` |
| `transport_link_sync_request-v1.0.json` | `transport-link.sync-request` |

The camelCase names used in the use-case tables (`detectorMeasurement`) are message names, not channel names.

**Schema Reference Method:**

All message payloads MUST reference schemas using `$ref`. The referenced file is the AsyncAPI-flavoured copy of the canonical TOPAS 3000A JSON Schema (below), generated from it, so the two cannot differ in content. Inline schema definitions MUST NOT be used.

AsyncAPI messages reference the AsyncAPI-flavoured copy of each schema, under `Schemas_asyncapi/<domain>/`:

```yaml
messages:
  DetectorMeasurement:
    name: DetectorMeasurement
    traits:
      - $ref: '#/components/messageTraits/topasEnvelope'
    payload:
      $ref: Schemas_asyncapi/detector/detector_measurement-v1.0.json
```

**Automation:**

The conversion process SHOULD be automated using tooling to:
- Ensure consistency between JSON schemas and AsyncAPI specification
- Regenerate AsyncAPI document when schemas are updated
- Validate both schemas and AsyncAPI specification in CI/CD pipeline
- Generate client/server code from AsyncAPI specification

## Channels

There are 47 channels across 7 domains. The tables below are checked against `asyncapi.yaml` by a test, so a channel added to or removed from the document without updating this section fails the build. The *Reply* column gives the schema of the reply to a request channel; replies have no channel of their own.

<!-- channels:begin -->

### Detector

| Channel | Schema | Reply | Description |
|---------|--------|-------|-------------|
| `detector.command` | `detector_command-v1.0.json` | `detector_command_response-v1.0.json` | Detector command payloads. |
| `detector.configuration` | `detector_configuration-v1.0.json` |  | Detector operational configuration. |
| `detector.definition` | `detector_definition-v1.0.json` |  | Detector equipment details. |
| `detector.fault` | `detector_fault-v1.0.json` |  | Detector fault reports. |
| `detector.history` | `detector_history-v1.0.json` |  | Detector history entries. |
| `detector.measurement` | `detector_measurement-v1.0.json` |  | Detector dynamic measurement data. |
| `detector.sync-request` | `detector_sync_request-v1.0.json` | `detector_sync_complete-v1.0.json` | Request the current state of detector objects. The Data Publisher answers to the request's reply-to address, not the domain's data channels: a sync batch (x-message-mode: sync, x-sync-id/-sequence/-total) followed by a SyncComplete. |
| `detector.type` | `detector_type-v1.0.json` |  | Detector type definitions. |

### Network

| Channel | Schema | Reply | Description |
|---------|--------|-------|-------------|
| `network.link` | `network_link-v1.0.json` |  | Road network link between two nodes. |
| `network.node` | `network_node-v1.0.json` |  | Road network node (junction or endpoint). |
| `network.path` | `network_path-v1.0.json` |  | Road network path (ordered sequence of links). |
| `network.sync-request` | `network_sync_request-v1.0.json` | `network_sync_complete-v1.0.json` | Request the current state of network topology objects. The Data Publisher answers to the request's reply-to address, not the domain's data channels: a sync batch (x-message-mode: sync, x-sync-id/-sequence/-total) followed by a SyncComplete. |
| `network.turn` | `network_turn-v1.0.json` |  | Road network turn (movement through a node between links). |
| `network.zone` | `network_zone-v1.0.json` |  | Road network zone (area grouping of links/nodes). |

### Strategy

| Channel | Schema | Reply | Description |
|---------|--------|-------|-------------|
| `strategy.command` | `strategy_command-v1.0.json` | `strategy_command_response-v1.0.json` | Strategy trigger command payloads. |
| `strategy.definition` | `strategy_definition-v1.0.json` |  | Traffic management strategy static metadata. |
| `strategy.status` | `strategy_status-v1.0.json` |  | Traffic management strategy current status. |
| `strategy.sync-request` | `strategy_sync_request-v1.0.json` | `strategy_sync_complete-v1.0.json` | Request the current state of strategy objects. The Data Publisher answers to the request's reply-to address, not the domain's data channels: a sync batch (x-message-mode: sync, x-sync-id/-sequence/-total) followed by a SyncComplete. |

### Traffic Event

| Channel | Schema | Reply | Description |
|---------|--------|-------|-------------|
| `traffic-event.accident` | `traffic_event_accident-v1.0.json` |  | Accident traffic event payload. |
| `traffic-event.event` | `traffic_event_event-v1.0.json` |  | Planned event traffic event payload. |
| `traffic-event.incident` | `traffic_event_incident-v1.0.json` |  | Incident traffic event payload. |
| `traffic-event.roadworks` | `traffic_event_roadworks-v1.0.json` |  | Roadworks traffic event payload. |
| `traffic-event.sync-request` | `traffic_event_sync_request-v1.0.json` | `traffic_event_sync_complete-v1.0.json` | Request the current state of traffic event objects. The Data Publisher answers to the request's reply-to address, not the domain's data channels: a sync batch (x-message-mode: sync, x-sync-id/-sequence/-total) followed by a SyncComplete. |

### Traffic Signal

| Channel | Schema | Reply | Description |
|---------|--------|-------|-------------|
| `traffic-signal.command` | `traffic_signal_command-v1.0.json` | `traffic_signal_command_response-v1.0.json` | Traffic signal command payloads (reused from TS004.0061:2010 Annex D). |
| `traffic-signal.configuration` | `traffic_signal_configuration-v1.0.json` |  | Traffic signal operational configuration (TS004.0064bis:2017 §3.4). |
| `traffic-signal.definition` | `traffic_signal_definition-v1.0.json` |  | Traffic signal equipment identity and location (TS004.0064bis:2017 §3.2). |
| `traffic-signal.fault` | `traffic_signal_fault-v1.0.json` |  | Traffic signal fault reports with flattened DATEX II Fault base (TS004.0064bis:2017 §3.3, F6). |
| `traffic-signal.history` | `traffic_signal_history-v1.0.json` |  | Traffic signal history entries (reused from TS004.0061:2010 Annex D). |
| `traffic-signal.measurement` | `traffic_signal_measurement-v1.0.json` |  | Traffic signal dynamic state with PlanLine/SignalGroupTimings (TS004.0064bis:2017 §3.5). |
| `traffic-signal.sync-request` | `traffic_signal_sync_request-v1.0.json` | `traffic_signal_sync_complete-v1.0.json` | Request the current state of traffic signal objects. The Data Publisher answers to the request's reply-to address, not the domain's data channels: a sync batch (x-message-mode: sync, x-sync-id/-sequence/-total) followed by a SyncComplete. |
| `traffic-signal.type` | `traffic_signal_type-v1.0.json` |  | Traffic signal type definitions (reused from TS004.0061:2010 Annex D). |

### Transport Link

| Channel | Schema | Reply | Description |
|---------|--------|-------|-------------|
| `transport-link.command` | `transport_link_command-v1.0.json` | `transport_link_command_response-v1.0.json` | Transport link command payloads. |
| `transport-link.configuration` | `transport_link_configuration-v1.0.json` |  | Transport link operational configuration (SCOOT/GPS/ANPR discriminated union). |
| `transport-link.definition` | `transport_link_definition-v1.0.json` |  | Transport link equipment details. |
| `transport-link.fault` | `transport_link_fault-v1.0.json` |  | Transport link fault reports. |
| `transport-link.history` | `transport_link_history-v1.0.json` |  | Transport link history entries. |
| `transport-link.measurement` | `transport_link_measurement-v1.0.json` |  | Transport link dynamic measurement data. |
| `transport-link.sync-request` | `transport_link_sync_request-v1.0.json` | `transport_link_sync_complete-v1.0.json` | Request the current state of transport link objects. The Data Publisher answers to the request's reply-to address, not the domain's data channels: a sync batch (x-message-mode: sync, x-sync-id/-sequence/-total) followed by a SyncComplete. |
| `transport-link.type` | `transport_link_type-v1.0.json` |  | Transport link type definitions. |

### Transport Route

| Channel | Schema | Reply | Description |
|---------|--------|-------|-------------|
| `transport-route.command` | `transport_route_command-v1.0.json` | `transport_route_command_response-v1.0.json` | Transport route command payloads. |
| `transport-route.configuration` | `transport_route_configuration-v1.0.json` |  | Transport route configuration and segment mapping. |
| `transport-route.definition` | `transport_route_definition-v1.0.json` |  | Transport route equipment details. |
| `transport-route.fault` | `transport_route_fault-v1.0.json` |  | Transport route fault reports. |
| `transport-route.history` | `transport_route_history-v1.0.json` |  | Transport route history entries. |
| `transport-route.measurement` | `transport_route_measurement-v1.0.json` |  | Transport route dynamic measurement data. |
| `transport-route.sync-request` | `transport_route_sync_request-v1.0.json` | `transport_route_sync_complete-v1.0.json` | Request the current state of transport route objects. The Data Publisher answers to the request's reply-to address, not the domain's data channels: a sync batch (x-message-mode: sync, x-sync-id/-sequence/-total) followed by a SyncComplete. |
| `transport-route.type` | `transport_route_type-v1.0.json` |  | Transport route type definitions. |


<!-- channels:end -->

## Security Scheme
- Type: X509
- Description: Mutual TLS authentication for secure transport, over TLS 1.3 only

## Specification Location
To be confirmed. The AsyncAPI document and schemas are to be hosted on GitHub (see [*Schema Format*](04-data-model-and-messages.md#schema-format) for the placeholder base URL in use meanwhile).

---

[← Security](13-security.md) · [Specification contents](../README.md#specification-contents) · [TOPAS 3000A Schema Inventory →](15-schema-inventory.md)
