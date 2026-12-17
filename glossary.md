# DAS Glossary

This glossary is an informative navigation summary of terms used in the Docs as Software (DAS) ecosystem. It neither creates independent conformance requirements nor removes or weakens existing obligations. Each entry identifies its authoritative author location; applicability, requirement strength, and conflict resolution come from those normative clauses, including the Edition 1.5 qualifications.

## Core Engineering Concepts

### SDMM (Single-Deploy Modular Engineering)
An architecture discipline that splits a codebase into modules with enforced public boundaries while shipping one deployable artifact per application, service, or library. Authoritative definitions and boundary requirements: [SPECIFICATION §§2.2, 5.2–5.3](SPECIFICATION.md).

### Docs as Software (DAS)
The methodology of treating documentation and specifications with the rigor of software code, including version control, automated checks, testing, and release gating. Authoritative document and verification requirements: [SPECIFICATION §§9–11](SPECIFICATION.md).

### Boundary (Repo vs. Runtime)
* **Repo Boundary:** A source-control boundary, including a separate repository or package with an independent release lifecycle; it does not itself imply network latency. Authority: [SPECIFICATION §§2.2, 3.1](SPECIFICATION.md).
* **Runtime Boundary:** A deployed process/service boundary that introduces distributed failure modes. Authority: [SPECIFICATION §§2.2, 3.1](SPECIFICATION.md).

### Integration Harness
The canonical environment and tests that exercise actual end-to-end flows and cross-boundary compatibility (the executable “system truth”). Authoritative scope and checks: [SPECIFICATION §3.6](SPECIFICATION.md) and [Appendix G, Chapter 2](appendices/appendix-g-ai-product-engineering-principles-addendum.md).

## Contracts & Evolution

### Contract Surface
An interface that is externally observed or persisted and read later, such as APIs, events, stored artifacts, and operationally consumed metrics. These surfaces default to Compatibility Mode. Authoritative scope and obligations: [SPECIFICATION §§2.2, 4.2](SPECIFICATION.md).

### Compatibility Mode
The evolution mode for a boundary where mixed producer/consumer versions can be observed. Additions are preferred; breaking changes require expand/dual-support/contract with an explicit compatibility window. Authoritative requirements and their individual strengths: [SPECIFICATION §§2.2, 4.2–4.2.1](SPECIFICATION.md).

### Refactor Mode
The evolution mode for a provably atomic boundary with no persisted or external observation crossing it; callers change together inside the enforced atomic boundary. Without that proof the boundary uses Compatibility Mode. Authoritative conditions: [SPECIFICATION §§2.2, 5.4](SPECIFICATION.md).

### Tolerant Reader
A consumer strategy that accepts unknown non-critical fields only on contractually open responses, events, or extensible outputs while still validating known fields. Declared closed objects reject unknown fields; commands, authorization, policy, deployment controls, and safety-relevant report envelopes default to closed, with extensions restricted to explicit namespaces and critical semantics requiring negotiation or rejection. Authoritative layered policy: [Edition 1.5 S06](modules/edition-1.5.md#s06), qualifying [SPECIFICATION §4.2.1](SPECIFICATION.md); historical contracts retain their declared semantics.

### Contract Hub
The canonical repository or module for shared schemas, semantics, identifiers, fixtures, and executable checks. Its exclusion of business logic and runtime orchestration remains a MUST NOT in [SPECIFICATION §3.4, Repo: contracts](SPECIFICATION.md); the required hub contents are in [§3.5](SPECIFICATION.md).

## AI & Execution Artifacts

### RunManifest
A persisted execution artifact explaining why a result was produced through input/configuration references, software pins, determinism, and budget records. Referenced content and exact-byte identity remain immutable under the applicable artifact contract. Authoritative fields and binding rules: [SPECIFICATION §§4.4.4, 7.6](SPECIFICATION.md) and [Edition 1.5 S08](modules/edition-1.5.md#s08).

### JobEnvelope
The backend orchestration envelope that records job lifecycle, attempts, and their PipelineResults. Cancellation requested, actual execution stop, and external business outcome are separate facts. Authority: [SPECIFICATION §4.4.6](SPECIFICATION.md), [Appendix G B8.1](appendices/appendix-g-ai-product-engineering-principles-addendum.md), and [Edition 1.5 S10](modules/edition-1.5.md#s10).

### PipelineResult
The standardized algorithm output envelope; lossless wrapping into JobEnvelope remains mandatory. Authoritative envelope and mapping requirements: [SPECIFICATION §§4.4.5–4.4.6, 7.6](SPECIFICATION.md).

### DatasetManifest
An immutable, versioned record that pins evaluation inputs and records provenance, licensing, and the immutable content reference. Authoritative fields and publication immutability: [SPECIFICATION §4.4.7](SPECIFICATION.md) and [Appendix G D1/D4](appendices/appendix-g-ai-product-engineering-principles-addendum.md).

### ConfigId
An immutable identifier for an exact configuration snapshot used for reproducibility and rollback. Authoritative identifier, immutability, and versioning requirements: [SPECIFICATION §§4.3, 4.4.4](SPECIFICATION.md) and [Appendix G §0.3/P6](appendices/appendix-g-ai-product-engineering-principles-addendum.md).

### SideEffectsMode
An execution-mode constraint, not an independent grant of authority. The adapter checks and orchestration propagation remain mandatory under [SPECIFICATION §7.4](SPECIFICATION.md); current resource authorization is governed by [Edition 1.5 S10](modules/edition-1.5.md#s10).
* `dryRun`: No external writes/mutations; adapters use read-only access or fakes/cassettes (§7.4).
* `sandbox`: Writes are restricted to the authorized sandbox namespaces/resources (§7.4; S10).
* `live`: Production writes are permitted only with the applicable current authorization; the flag alone grants none (§7.4; S10).

### Determinism Tier
A declaration of pipeline reproducibility. Authoritative tier definitions, declaration/recording duties, and Tier 0/1 replay obligations: [SPECIFICATION §7.3](SPECIFICATION.md).
* **Tier 0:** Replayable only via recorded cassettes (non-deterministic external dependencies).
* **Tier 1:** Stable given pinned dependencies/inputs.
* **Tier 2:** Bitwise deterministic (identical outputs).

## Operational Terms

### Hard Budget
A resource limit that blocks new business work under an exhausted budget and triggers bounded stopping. Execution stop and external business outcome are distinct; already-issued effects with unknown outcomes retain their original identity, reservations, and consumption, and are reconciled only with authorized bounded resources. Budget exhaustion alone does not establish a terminal business outcome. Authority: [Appendix G B8.1/B10/P12](appendices/appendix-g-ai-product-engineering-principles-addendum.md) and [Edition 1.5 S10](modules/edition-1.5.md#s10)/[S13](modules/edition-1.5.md#s13).

### Soft Budget
A documented threshold that may allow work to continue while recording stable diagnostics/metrics for cost governance. Authoritative classification, recording, and exception conditions: [Appendix G §0.3/B10/P12](appendices/appendix-g-ai-product-engineering-principles-addendum.md).

### Canonical Validation
The backend/System of Record is the authority for canonical state validation and transitions; UI and algorithm components may perform preliminary validation. Authoritative boundary and transaction requirements: [Appendix G B3/B4](appendices/appendix-g-ai-product-engineering-principles-addendum.md).

### Golden Fixture
A known-good payload used to exercise a contract, representing what producers emit and consumers decode. Authoritative fixture and consumer-check obligations: [SPECIFICATION §3.5](SPECIFICATION.md) and [Appendix G I6](appendices/appendix-g-ai-product-engineering-principles-addendum.md).

## Roles

### Decision Owner
The single accountable party for contract semantics and their approved changes. Authoritative definition and approval requirements: [Appendix G §0.3](appendices/appendix-g-ai-product-engineering-principles-addendum.md) and [SPECIFICATION §9.8](SPECIFICATION.md).