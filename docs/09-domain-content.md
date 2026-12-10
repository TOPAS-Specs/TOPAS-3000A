# Domain Content: Plans and Faults

[← Command Idempotency and Authenticated Identity](08-command-idempotency-and-identity.md) · [Specification contents](../README.md#specification-contents) · [Broker Requirements →](10-broker-requirements.md)

## Traffic Signal Plan Structure

`trafficSignalMeasurement` carries the running plan as structured rows rather than as parallel arrays. Two nested types do the work:

| Type | Meaning |
|------|---------|
| `PlanLine` | One signal plan as it is currently running: `planNumber`, optional `planStartTime` and `cycleTime`, an `offset`, and the signal-group timings that make it up. |
| `SignalGroupTimings` | One timing row inside a `PlanLine`. Each row names a signal group and gives that group's duration, so a duration is never separated from the group it belongs to. |

A **signal group** is a set of signal heads that change together — typically one approach or one movement through the junction. `primarySignalGroup` names the group the row is about and `primarySignalGroupDuration` gives its length in seconds. `alternateSignalGroup` names groups that run as an alternative to the primary one; per UTMC-TS004.0064bis:2017 there is deliberately no separate duration for the alternate, because it runs within the primary group's timing.

Row order within `planLine` is the order in which the groups run, so the sequence carries no separate index.

This replaces the UTMCv1 pattern of a single stage-sequence value alongside a separate array of stage durations, where nothing tied a duration to the stage it described. Pairing each duration with its group in one row removes that ambiguity.

**Two different "type" concepts.** Traffic signals carry two attributes that both read as a type, and they mean different things:

| Attribute | Where | What it says |
|-----------|-------|--------------|
| `trafficSignalType` | field on `trafficSignalConfiguration` | The regulatory class of the junction or crossing: `intersection`, `pegasus`, `pelican`, `puffin`, `toucan`, `tramCrossing`, `wigWag`, `other`. Enumerated by UTMC-TS004.0064bis:2017. |
| `TrafficSignalType` | the `trafficSignalType` **channel** | The control method in use — MOVA, SCOOT, fixed-time and so on. A catalogue keyed by `controlMethodId`, whose values are deployment-specific rather than fixed by this specification. |

**Type identifiers are strings.** Every `TypeId` — `typeId`, `controlMethodId`, `faultTypeId` and the rest — is a string of 1 to 64 characters, not an integer. UTMCv1 defined `TypeIdType` as `xsd:integer`, but it also defined a parallel `TypeIdEnum` as `xsd:string`, and the values deployments actually use are alphanumeric: `MOVA`, `QMISS`, `MIDAS`, fault codes such as `A1` and `F3`, and vendor identifiers. An integer key cannot carry those without a lookup table nobody shares.

The format is deliberately not constrained beyond length and the absence of leading or trailing whitespace, so that a legacy numeric key (`"1"`), a control-method name (`"MOVA"`), a fault code (`"A1"`) and an approval reference are all valid. Where a vendor or deployment defines its own types, a dot-namespaced form such as `yunex.lampFault` is RECOMMENDED so those values cannot collide with catalogue entries defined by this specification.

They are not duplicates and neither can be derived from the other: a pelican crossing may be fixed-time or MOVA-controlled.

## Fault Types

A fault's kind is a **catalogue reference**, not an enumerated value. Every fault payload carries a `faultTypeId` pointing at a `FaultTypeDefinition` entry, and the catalogue carries what the fault means. The one exception is the traffic signal fault, which may instead carry only its TS004.0064bis:2017 enumeration (below).

| Catalogue field | Purpose |
|-----------------|---------|
| `faultTypeId` | The catalogue key, referenced by fault instances |
| `description` | What the fault is |
| `code` | The identifier the fault carries in its source or vendor documentation — `A1`, `F3`, `W12`. Distinct from `faultTypeId`, since two vendors may publish the same code |
| `category` | Coarse grouping for filtering: `hardware`, `communications`, `signalTimings`, `environmental`, `other` |
| `messageTemplate` | Human-readable message with positional placeholders |
| `parameterNames` | Names for those placeholders, in order |

**Why a catalogue rather than an enumeration.** A closed enumeration can only express faults that were known when the schema was written, and only those whose meaning is fixed. Many real faults are neither. A timing fault means nothing without its values — *"minimum green not met: stage 3 ran 4s against a minimum of 7s"* — and an enumeration has nowhere to put the 3, the 4 and the 7.

The traffic signal enumeration inherited from TS004.0064bis:2017 illustrates the limit: of the 46 fault codes published for signal equipment, it classifies ten and collapses the remaining 36 — every communications fault and every signal-timing fault — into `other`. A stuck stage and a lamp failure were indistinguishable.

**Templated messages.** A fault instance supplies `parameters`, the values for its catalogue entry's placeholders, in order:

```json
{
  "trafficSignalId": "TS-014",
  "faultTypeId": "F3",
  "parameters": ["3", "4", "7"],
  "faultLastUpdateTime": "2026-08-27T09:14:22+01:00"
}
```

A subscriber holding the catalogue renders the sentence. One that does not still has the fault type and its values, which is more than an unrecognised enum member would give it.

**Adding a fault type requires no schema change.** New types — a vendor's own, or ones a future profile defines — are catalogue entries (`FaultTypeDefinition`, in the `fault_support` library schema). Deployments SHOULD namespace their own entries (`yunex.lampFault`) so they cannot collide with entries defined by this specification.

> **Open:** no channel is defined for publishing catalogue entries. `FaultTypeDefinition` exists only as a library schema that each domain's fault message refers to by `faultTypeId`, so how a subscriber obtains the entries is not yet specified. A publisher SHOULD make its catalogue available to its subscribers; the means is a candidate for a future revision.

**Traffic signals retain the DATEX II enumeration.** `trafficSignalFaultType` is still present and still carries its TS004.0064bis:2017 values. A traffic signal fault MUST carry `faultTypeId`, `trafficSignalFaultType` or both, so a fault written to the 2017 profile alone (which requires the enumeration and has no catalogue reference) is accepted. When both are present, `faultTypeId` is the authoritative classification and the enumeration is a coarse bucket for consumers written against that profile. A Data Publisher SHOULD send `faultTypeId` where it can: the enumeration files 36 of the 46 published codes under `other`. The rule is in the JSON Schema as well as the models.

## Fault Severity and Urgency

**Scope.** Only traffic signal faults carry these two gradings today (`faultSeverity` and `trafficSignalFaultUrgency`). Faults in every other domain carry an integer `severity` (higher is more severe) and no urgency; extending the gradings to them is not yet specified. The rest of this section describes the traffic signal gradings.

Traffic signal fault messages carry two independent gradings, both drawn from DATEX II. They answer different questions and SHOULD NOT be set from one another:

| Field | Question it answers |
|-------|---------------------|
| `faultSeverity` | How much is the equipment's function degraded **now**? |
| `trafficSignalFaultUrgency` | How soon must someone attend to it? |

A fault can be severe but not urgent (a signal head failed on an approach that is closed for roadworks) or urgent but not severe (a cabinet door left open — the equipment works, but it is exposed).

**Severity** — `low`, `medium`, `high`, `unknown`:

| Value | Guidance |
|-------|----------|
| `high` | The equipment is not performing its safety or control function. Signals dark or on flashing amber, a controller off-line, a detector reporting nothing on a SCOOT-critical link. |
| `medium` | The function is degraded but still delivered. One lamp of a repeated aspect out, one detector of several on an approach failed, a plan running in fallback. |
| `low` | The function is unaffected. Cabinet door ajar, a cleared fault retained for audit, a diagnostic warning. |
| `unknown` | The publisher cannot determine severity. Use this rather than guessing — a wrong `low` hides a real fault. |

**Urgency** — `extremelyUrgent`, `urgent`, `normalUrgency`, `unknown`:

| Value | Guidance |
|-------|----------|
| `extremelyUrgent` | Attend immediately; there is a live safety or serious-disruption risk. Conflicting greens detected, signals dark at a major junction, a structure or barrier fault that could injure. |
| `urgent` | Attend within the operator's same-day or next-visit target. The fault is degrading service or will escalate if left. |
| `normalUrgency` | Attend on the routine maintenance cycle. |
| `unknown` | The publisher cannot determine urgency. |

`unknown` on both fields is a deliberate divergence from the DATEX II baseline, which omits it on urgency. A publisher that genuinely cannot grade a fault MUST be able to say so; defaulting such a fault to `normalUrgency` would silently understate it.

These are the meanings a subscriber may assume. They are guidance for choosing a value, not a validation rule — no message is rejected for grading a fault differently.

---

[← Command Idempotency and Authenticated Identity](08-command-idempotency-and-identity.md) · [Specification contents](../README.md#specification-contents) · [Broker Requirements →](10-broker-requirements.md)
