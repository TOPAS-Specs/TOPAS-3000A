# TOPAS 3000A Schema Inventory

[← AsyncAPI Specification](14-asyncapi.md) · [Specification contents](../README.md#specification-contents) · [Conformance Testing →](16-conformance-testing.md)


This section maps the UTMCv1 objects identified during requirements gathering to their TOPAS 3000A JSON Schema files. The legacy UTMCv1 names (left column) are retained for traceability against the original requirements; the TOPAS 3000A schemas (right column) are the authoritative artefacts.

## Detector

| Legacy Object | TOPAS 3000A Schema | Primary Use Case |
|---------------|-------------------|------------------|
| Detector_Definition | `detector_definition-v1.0.json` | Asset management, location catalogue |
| Detector_Configuration | `detector_configuration-v1.0.json` | Threshold configuration |
| Flow_Dynamic, Speed_Dynamic, Occupancy_Dynamic, Queue_Dynamic, Headway_Dynamic | `detector_measurement-v1.0.json` | Strategy input, map display (5-variant discriminated union) |
| Detector_Commands | `detector_command-v1.0.json` | Reset, calibrate, set threshold |
| *(new)* | `detector_command_response-v1.0.json` | Command acknowledgement |
| Detector_Faults, Detector_FaultType | `detector_fault-v1.0.json` | Fault management |
| Detector_TypeID | `detector_type-v1.0.json` | Type catalogue |
| *(new)* | `detector_history-v1.0.json` | Audit log entries |

## Traffic Signal

| Legacy Object | TOPAS 3000A Schema | Primary Use Case |
|---------------|-------------------|------------------|
| Traffic_Signal_Definition | `traffic_signal_definition-v1.0.json` | Controller identification, location |
| Traffic_Signal_Configuration | `traffic_signal_configuration-v1.0.json` | Sub-area, supplier, controller type |
| Traffic_Signal_Dynamic | `traffic_signal_measurement-v1.0.json` | Mode, sub-mode, sub-area, plan line, signal-group timings |
| Traffic_Signal_Commands | `traffic_signal_command-v1.0.json` | Set plan, force/hold stage, synchronise clock |
| *(new)* | `traffic_signal_command_response-v1.0.json` | Command acknowledgement |
| Traffic_Signal_Faults, Traffic_Signal_FaultType | `traffic_signal_fault-v1.0.json` | Fault management |
| Traffic_Signal_TypeID | `traffic_signal_type-v1.0.json` | Type catalogue |
| Traffic_Signal_Device_History | `traffic_signal_history-v1.0.json` | Audit log entries |

## Transport Link

| Legacy Object | TOPAS 3000A Schema | Primary Use Case |
|---------------|-------------------|------------------|
| TL_Definition | `transport_link_definition-v1.0.json` | Link identification, start and end points |
| TL_SCOOT_Configuration | `transport_link_configuration-v1.0.json` | SCOOT operational parameters |
| TL_SCOOT_Dynamic, TL_ANPR_Dynamic | `transport_link_measurement-v1.0.json` | SCOOT flow/saturation, ANPR journey time (2-variant union) |
| TL_Commands | `transport_link_command-v1.0.json` | Set STOC, recalibrate, request status |
| *(new)* | `transport_link_command_response-v1.0.json` | Command acknowledgement |
| TL_Faults, TL_FaultType | `transport_link_fault-v1.0.json` | Fault management |
| TL_TypeID, LinkStatus_TypeID | `transport_link_type-v1.0.json` | Link type / link status catalogue (2-variant union) |
| *(new)* | `transport_link_history-v1.0.json` | Audit log entries |

## Shared Libraries

| Legacy Object | TOPAS 3000A Schema | Purpose |
|---------------|-------------------|---------|
| Quality, Location types | `common-v1.0.json` | Coordinates, Point, Quality, CommandResponseStatus. Command response fields are inlined into per-domain `*_command_response` schemas. |
| AcknowledgementState, FaultType, Faults | `fault_support-v1.0.json` | AcknowledgementState, FaultCategory, FaultStatus, FaultTypeDefinition |

## Summary

- **Schemas shipped**: 62 schema files across 7 domains and the shared libraries (`common`, `fault_support`, `traffic_event_common`), each emitted twice: as JSON Schema in `Schemas/` and as an AsyncAPI-flavoured copy in `Schemas_asyncapi/` (124 in all)
- **Channels**: 47 (see [*Channels*](14-asyncapi.md#channels))
- **Inventory below**: the three Stage 1 domains, mapped against their legacy objects. The Stage 2 domains are listed under [*Stage 2 Messages*](04-data-model-and-messages.md#stage-2-messages) and [*Channels*](14-asyncapi.md#channels)
- **Legacy objects mapped**: all objects identified during requirements gathering for Stage 1
- **New in TOPAS 3000A**: command responses and history entries — added to close gaps in the original UTMCv1 model

## Legacy Objects Not Carried Forward

The following UTMCv1 objects are **not** included in TOPAS 3000A. Their concerns are addressed differently:

| Legacy Object | Reason |
|---------------|--------|
| Detector_Quality, TL_Quality, Traffic_Signal_Quality | Quality is now a cross-file `$ref` field on each measurement, not a standalone object. That placement is TOPAS 3000A's own: v1 put a quality reference on definitions and none on measurements |
| TL_ANPR_Configuration | ANPR configuration is one variant of the transport link configuration union, with SCOOT and GPS |

## Implementation Notes

- All JSON Schemas are in the `Schemas/` directory, one subdirectory per domain
- Schemas use JSON Schema draft 2020-12 with cross-file `$ref` for shared types
- Vendor-specific extensions are supported via the `extensions` open-content object on every type (per AC8-1)
- **Identifiers and descriptions are bounded as in UTMCv1.** `ObjectId` and `ParticipantId` are 1 to 32 characters from `A-Z a-z 0-9 . _ : -`. This is a portable subset of v1's `xsd:NMTOKEN`: a JSON Schema pattern cannot state the full Unicode name-character set, so an identifier using a non-ASCII name character is rejected here although v1 allowed it. Short descriptions are 1 to 32 characters and long descriptions 1 to 2000, on the detector, VMS, transport link, transport route and traffic signal definitions. Neither may be the empty string.
- **Faults carry four optional UTMCv1 fields** on the detector, transport link, transport route faults: `supplierFaultNumber` (a string), `subsystemTypeId`, `equipmentFault` and `communicationsFault` (booleans). `subsystemTypeId` is also on `FaultTypeDefinition`. The fault id itself remains a required integer (UTMCv1 allowed a string and made it optional); a publisher whose fault ids are not numeric MAY carry the original in `supplierFaultNumber`.
- **Transport link flows are non-negative numbers, not integers.** `currentFlowVehicles` (SCOOT) and `reservedLaneFlowVehicles` (GPS) are finite numbers of at least zero, as UTMCv1's `VehiclesPerInterval` (`xsd:decimal`) allowed, because a smoothed or averaged flow is fractional. Counts such as `numberOfVehicles` remain integers.
- **Traffic event lane patterns are a closed list of 21 values** (`I`, `T`, the two-lane, three-lane and four-lane patterns the schema names, and `allOpen`). UTMCv1 held them as an open catalogue. The list cannot express the four-lane patterns `TTII` and `TTTI` or a road wider than four lanes, so an event on such a road has no value to publish. It does include `I`, `T`, `ITI` and `TIT`, which UTMCv1 does not list.
- **Descriptions in the schemas do not cite design decisions.** The models, schemas and SDKs carry the rule, not a decision number.

---

[← AsyncAPI Specification](14-asyncapi.md) · [Specification contents](../README.md#specification-contents) · [Conformance Testing →](16-conformance-testing.md)
