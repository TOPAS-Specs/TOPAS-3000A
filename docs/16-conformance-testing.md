# Conformance Testing

[← TOPAS 3000A Schema Inventory](15-schema-inventory.md) · [Specification contents](../README.md#specification-contents) · [References, Definitions and Abbreviations →](17-reference.md)


## Testing Responsibility

Conformance testing is the responsibility of the system implementer:
- **Data Publisher implementers** MUST test their implementation against the specification
- **Data Subscriber implementers** MUST test their implementation against the specification
- Both parties SHOULD perform interoperability testing before production deployment

## Certification

Certification of conformance to this specification is performed by TOPAS. A certificate states that a system conforms to a stated version of the specification, for stated domains and roles (Data Publisher, Data Subscriber).

- Certification does not replace the implementer's own testing above. It does not remove the implementer's responsibility for the conformance of their system.
- Certification does not replace the acceptance testing a purchaser performs on their own installation.
- The certification process, including what is tested, how a certificate is issued and how one lapses or is withdrawn, is defined by TOPAS and is not part of this specification. A purchaser or supplier who needs those details SHOULD obtain them from TOPAS.

## Conformance Testing Framework

A basic conformance testing framework is provided in this repository to assist with implementation validation.

**Framework Capabilities:**

The conformance testing framework provides:

- **Data Publisher Simulator**: Simulates a basic Data Publisher for testing Data Subscriber implementations
  - Publishes test messages to AMQP broker
  - Generates messages conforming to JSON schemas
  - Simulates various message types (definition, dynamic, fault, command)
  - Tests message timing and sequencing

- **Data Subscriber Simulator**: Simulates a basic Data Subscriber for testing Data Publisher implementations
  - Subscribes to AMQP broker topics
  - Validates received messages against JSON schemas
  - Tests message acknowledgment and error handling
  - Verifies message timeliness and staleness detection

**Test Coverage:**

The framework tests the following aspects:

| Test Area | Description |
|-----------|-------------|
| Message Serialization | Validates JSON message structure against schemas |
| Message Publishing | Tests AMQP message publishing to broker |
| Message Subscription | Tests AMQP message subscription from broker |
| Message Deserialization | Validates received JSON can be parsed correctly |
| Schema Validation | Ensures messages conform to JSON schemas |
| mTLS Authentication | Tests certificate-based authentication |
| TLS Version | Tests that a connection offering only TLS 1.2 or earlier is refused, and that TLS 1.3 is negotiated |
| Message Acknowledgment | Verifies AMQP acknowledgment mechanism |
| Error Handling | Tests handling of malformed messages |
| Connection Resilience | Tests reconnection after failures |
| Message Timeliness | Validates timestamp handling and staleness detection |

**Framework Structure:**

```
TOPAS_3000_DRAFT/
├── topas_3000_model/          # Pydantic v2 source models (source of truth): one directory per domain, plus common/ and fault_support/
├── Schemas/                   # JSON Schemas emitted from topas_3000_model, one subdirectory per domain
├── Schemas_asyncapi/          # AsyncAPI-flavoured copies of the schemas
├── asyncapi.yaml              # AsyncAPI 2.6 document (generated)
├── asyncapi_template.yaml     # Hand-authored parts of the document
├── asyncapi_clients/
│   ├── generator/             # SDK and snippet generator
│   ├── output/                # Generated SDKs (Python, Java, C#, TypeScript, Rust) and snippets
│   └── smoketest/             # Broker smoke tests and the reply-addressing conformance suites
├── bin/                       # emit.py, emit_asyncapi.py, validate.py, check_drift.py, generate_diagrams.py
├── tests/                     # pytest suite: models, schemas, pipeline and specification
├── Diagrams/                  # Generated Mermaid, UML, and PNG diagrams
├── UTMCv1_xml/                # Legacy UTMC v1 XSDs, kept as provenance (not a generation input)
├── README.md                  # Specification overview and contents
├── docs/                      # The specification, one file per topic (17 files)
├── PROCUREMENT-BUYERS-GUIDE.md # Guide for local authorities specifying and buying TOPAS 3000A solutions
└── HOW-TO-GIVE-FEEDBACK.md    # How to comment on any file in this repository
```

**What is evidenced today.** The executable conformance tests are the suites under `asyncapi_clients/smoketest/`, which run against a live broker in CI. A Data Publisher simulator, a Data Subscriber simulator and a standalone conformance fixture set are still planned. Each suite also runs against deliberately defective counterparts and fails if any defect goes unreported. The table says, for each requirement above, whether anything demonstrates it:

| Requirement | Evidence | Suite |
|-------------|----------|-------|
| Command request/reply: addressing, correlation, isolation | Evidenced, five languages | `reply_isolation.py`, `reply_matrix.py` |
| Idempotent command processing | Evidenced, Python responder | `command_idempotency.py` |
| Identity propagation and its limits | Evidenced against a broker with security enabled | `authenticated_identity.py` |
| Requested sync: reply-node addressing, batch headers, `SyncComplete`, filters, declined, isolation | **Evidenced, Python publisher** | `requested_sync.py` |
| Data envelope: `x-message-mode`, `x-content-type`, the sync triple, `x-originator` absent | **Evidenced**, every smoke publisher | `envelope_conformance.py` |
| `requestStatus`: acknowledged on the reply node, then answered by a `delta` update (no `x-sync-*` headers), `notSupported` when declined | **Evidenced, Python publisher, traffic signal** | `request_status.py` |
| TLS 1.3 only (AC5-4): TLS 1.2 refused, 1.3 negotiated | **Evidenced** against a broker built to it | `tls_conformance.py` |
| Mutual TLS: no certificate refused, untrusted certificate refused | **Evidenced** | `tls_conformance.py` |
| Reply-to authorisation: a responder refuses a reply node the requester may not receive from | Specified, **not evidenced** | needs a broker with security and per-user nodes |
| Staleness checking, reconnection with backoff, error handling | Specified, **not evidenced** | needs the Data Subscriber simulator |
| `x-geo-tile` and `x-geo-tile-system` | Specified, **not evidenced**: nothing computes or emits them | none |
| Idempotency retention and durability across a restart | Specified, **not evidenced** | none |

**Usage:**

Detailed usage instructions, test scenarios, and configuration options will be documented in the repository as the framework evolves.

**Test Levels:**

1. **Conformance**: Tests that an implementation meets the specification requirements
   - Can serialize and deserialize messages correctly
   - Can publish (Data Publisher) or subscribe (Data Subscriber) via AMQP — tested independently per role
   - Messages conform to JSON schemas
   - mTLS authentication works
   - Handles all required message types for the declared role
   - Implements error handling correctly
   - Respects timeliness requirements and implements staleness detection

2. **Interoperability Testing** (recommended): Tests real-world scenarios between implementations
   - Data Publishers and Data Subscribers exchange messages successfully
   - Handles connection failures gracefully
   - Supports multiple subscribers
   - Performs state synchronization correctly

**Test Profiles:**

Conformance testing is separated by role. Vendors declare conformance for the role(s) they implement:

| Profile | Role | Tests |
|---------|------|-------|
| Publisher Conformance | Data Publisher | Message serialization, AMQP publishing, schema compliance, mTLS, timeliness |
| Subscriber Conformance | Data Subscriber | Message deserialization, AMQP subscription, schema validation, mTLS, staleness detection, error handling |

**Example Use Case (Traffic Signal Measurement):**

A simple conformance test scenario:
1. Data Publisher publishes a `trafficSignalMeasurement` message to the broker
2. Message payload conforms to `traffic_signal_measurement-v1.0.json` schema
3. Data Subscriber subscribes and receives the message
4. Data Subscriber validates the payload against the schema
5. Data Subscriber checks the timestamp and applies staleness rules

**Conformance Statement:**

Vendors MAY provide a conformance statement documenting:
- Which role(s) are supported (publisher, subscriber, or both)
- Which message types are supported
- Test results from conformance framework
- Any vendor-specific extensions implemented
- Known limitations or deviations from specification

**Future Development:**

The conformance testing framework will be enhanced over time to include:
- Automated test execution and reporting
- Performance and load testing capabilities
- Additional test scenarios based on real-world usage
- Integration with CI/CD pipelines
- Certification process for compliant implementations

**Note:** The conformance testing framework provides basic validation only. Comprehensive testing including functional, performance, and security testing remains the responsibility of the system implementer.

---

[← TOPAS 3000A Schema Inventory](15-schema-inventory.md) · [Specification contents](../README.md#specification-contents) · [References, Definitions and Abbreviations →](17-reference.md)
