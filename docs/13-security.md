# Security

[← Delivery, Staleness and Retention](12-delivery-and-retention.md) · [Specification contents](../README.md#specification-contents) · [AsyncAPI Specification →](14-asyncapi.md)


## Mutual TLS (mTLS)

- Data Publisher provides message broker and manages Certificate Authority
- Client certificates created for Data Subscribers
- Enables secure communication over public networks without VPN
- Adheres to zero trust principles

## Transport protocol version

Connections between a Data Publisher, the Broker and a Data Subscriber MUST use TLS 1.3. A Broker MUST NOT offer, and a participant MUST NOT accept, TLS 1.2 or earlier. TLS 1.3 is the current recommended protocol (RFC 8446): it has a faster handshake, and its default cipher suites and key exchange are stronger than those it replaced. Cipher suites are limited to those TLS 1.3 defines. A deployment cannot rely on an earlier version for an older participant; such a participant has to be upgraded or placed behind a gateway that terminates TLS 1.3 itself.

## Certificate Management

| Responsibility | Party |
|----------------|-------|
| Certificate Authority management | Data Publisher |
| Client certificate creation | Data Publisher |
| Certificate validity checking | Data Subscriber |
| Renewal request before expiry | Data Subscriber |

## Additional Security Measures

**Vendor-Specific Security:**

Vendors MAY implement additional security measures beyond the requirements of this specification, provided that:

- Additional measures MUST NOT make the solution incompatible with this specification
- Additional measures MUST NOT require the other party to install additional software, hardware, or services
- Additional measures MUST NOT prevent compliant implementations from connecting

**Examples of Compatible Additional Security:**
- Enhanced certificate validation (e.g., certificate pinning)
- Additional logging and monitoring
- Rate limiting at the broker level
- IP address allowlisting (if mutually agreed between parties)
- Enhanced encryption cipher suites (within TLS 1.3 standard)

**Examples of Incompatible Additional Security:**
- ❌ VPN requirements - Would require additional software/configuration from subscriber
- ❌ Proprietary authentication mechanisms - Would prevent standard mTLS clients from connecting
- ❌ Custom encryption protocols - Would break AMQP v1.0 compatibility
- ❌ Mandatory third-party security services - Would create external dependencies

**Rationale:**

The specification mandates mTLS (AC5) to ensure secure communication without VPN requirements (AC5-2). Any additional security measures that reintroduce such requirements would violate the core design principles of:
- Low barrier to entry for new market participants
- Avoiding lock-in to specific vendors or technologies
- Using widely available IT skills and technologies

Vendors implementing additional security SHOULD document these measures clearly and ensure they remain optional or transparent to compliant implementations.

---

[← Delivery, Staleness and Retention](12-delivery-and-retention.md) · [Specification contents](../README.md#specification-contents) · [AsyncAPI Specification →](14-asyncapi.md)
