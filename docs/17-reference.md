# References, Definitions and Abbreviations

[← Conformance Testing](16-conformance-testing.md) · [Specification contents](../README.md#specification-contents)

## References

| No. | Reference | Title | Version |
|-----|-----------|-------|---------|
| 1 | UTMC-TS004.006 | UTMC Objects Registry | UTMC-TS004.006:2010 |
| 2 | UTMC-TS004.0061 | UTMC Objects Registry Annex D.1: UML Data Model | UTMC-TS004.0061:2010 |
| 3 | BCP 14 | Keywords used in RFC documents | RFC2119, RFC8174 |
| 4 | [RFC 2119](https://www.rfc-editor.org/info/rfc2119) | Key words for use in RFCs to Indicate Requirement Levels | March 1997 |
| 5 | [RFC 8174](https://www.rfc-editor.org/info/rfc8174) | Ambiguity of Uppercase vs Lowercase in RFC 2119 Key Words | May 2017 |
| 6 | [RFC 8446](https://www.rfc-editor.org/info/rfc8446) | TLS Protocol Version 1.3 | August 2018 |
| 7 | [AsyncAPI](https://www.asyncapi.com/en) | AsyncAPI Specification | 2.6.0 |

**Note:** RFC 5785 (Well-Known URIs), DCAT, RDF/TTL, OAuth 2.0, and Data.gov.uk references were removed as they are not used in this specification.

## Definitions

| Term | Definition |
|------|------------|
| Metadata | Data providing information about other data (content type, purpose, time validity, access conditions, creation means) |
| Data Publisher | Any system publishing TOPAS 3000A conformant data. See **Roles**. |
| Broker | The AMQP 1.0 message broker distributing messages between Data Publishers and Data Subscribers. See **Roles**. |
| Data Subscriber | Any system consuming TOPAS 3000A data. See **Roles**. |
| Publisher operator | The person or team operating a Data Publisher |
| Subscriber operator | The person or team operating a Data Subscriber |
| UTMC Common Database | The specific product of that name. One kind of Data Subscriber, not the role in general. |
| UTMC | The family of UK open specifications for urban traffic management and control, and the functional concept behind them. Not the organisation. |
| UTMC group | The organisation that maintains the UTMC specifications. |
| UTMCv1 | The CORBA-based centre-to-centre interface and object model of the UTMC family. TOPAS 3000A is its successor. |
| UG405 | The SNMP-based roadside interface. Outside the scope of TOPAS 3000A, and not superseded by it. |
| Centre-to-centre | The interface between applications, services and the Common Database. This is the scope of TOPAS 3000A. |
| Data Catalogue | Structured collection of metadata enabling discovery of available data |
| URI | String identifying a resource or service on the Internet |
| Traffic Management Data | Information related to road traffic flow control through infrastructure monitoring and decision-support systems |

## Abbreviations

| Abbreviation | Explanation |
|--------------|-------------|
| AMQP | Advanced Message Queuing Protocol |
| API | Application Programming Interface |
| CORBA | Common Object Request Broker Architecture |
| HTTP | Hypertext Transfer Protocol |
| mTLS | Mutual Transport Layer Security |
| REST | Representational State Transfer |
| SCOOT | Split Cycle Offset Optimisation Technique (SCOOT® is a registered trademark of TRL Limited) |
| TLS | Transport Layer Security |
| TMS | Traffic Management System |
| TOPAS | Traffic Open Products and Specifications |
| UTC | Urban Traffic Control |
| UTMC | Urban Traffic Management and Control |
| VPN | Virtual Private Network |

---

[← Conformance Testing](16-conformance-testing.md) · [Specification contents](../README.md#specification-contents)
