# Deferred and Won't Do

[← Overview](../README.md) · [Specification contents](../README.md#specification-contents) · [Roles and Architectural Qualities →](02-roles-and-qualities.md)


Only the domains and features listed under [*Scope*](../README.md#scope) are part of this specification today. Everything else is listed here, so that nobody reads an omission as an oversight, and so that no deployment is bound to something that does not yet exist. Nothing in the first table has a channel, a published schema or a generated SDK type today, and nothing in this specification binds a deployment to it.

## Deferred

Deferred items are intended for a later phase. They are not part of the current scope, and a later phase may change them before they are adopted.

| Item | What it is | Notes |
|------|------------|-------|
| Quantised data | Quantised data as in the UTMC reference | Deferred until a stakeholder asks for it |
| Prediction data | Forecast values for the measurement domains | Deferred with quantised data |
| Cross-domain envelope and aggregation schemas | A combined envelope across all domains | Deferred until all domains are in scope |
| Arbitrary SCOOT messages | Sharing SCOOT data with external systems, for example macro modelling | Proposed; needs analysis and industry consensus |
| Bus priority outcomes | Measuring the effectiveness of bus priority | Proposed; needs analysis and industry consensus |
| Command discovery | A way for a subscriber to learn which commands a system supports | Open; see [*Command Messages*](07-command-messages.md#command-messages) |
| Fault catalogue distribution | A channel that publishes fault type catalogue entries | Open; see [*Fault Types*](09-domain-content.md#fault-types) |

## Won't Do

These are decided against, or are outside what this specification covers.

| Item | Why |
|------|-----|
| Bus monitoring outcome (extension, recall, absolute) | Marked not required during requirements gathering |
| Generic link attributes (delay, stops, degree of saturation and similar) | Marked not required during requirements gathering |
| Wire-level interoperability with UTMCv1 (CORBA) | Not intended; the only bridge is a translation gateway (see [*Relationship to UTMCv1*](../README.md#relationship-to-utmcv1)) |
| Storage of historical data by a Data Publisher | Not part of this interface; history is a Data Subscriber responsibility (see [*Historical Data Responsibility*](11-data-access-and-history.md#historical-data-responsibility)) |
| The 2010 traffic signal profile | Removed; traffic signals follow TS004.0064bis:2017 |
| Go and C++ SDKs | Go was removed; C++ has code snippets only and no SDK. SDKs are provided for Python, Java, C#, TypeScript and Rust |

## Outside Scope: Unaffected

These are not part of this specification, and are not superseded or changed by it. They are listed so that nobody reads TOPAS 3000A as replacing them.

| Item | Position |
|------|----------|
| UG405 (the SNMP-based roadside interface) | Not addressed by this specification and not superseded by it. UG405 continues unchanged. TOPAS 3000A covers the centre-to-centre interface only. |
| Other existing legacy interfaces | Not addressed by this specification and not affected by it. They continue unchanged. |

---

[← Overview](../README.md) · [Specification contents](../README.md#specification-contents) · [Roles and Architectural Qualities →](02-roles-and-qualities.md)
