# The Docs as Software (DAS) Standard
> **The Unified Engineering Methodology for AI-Enabled Products**

[![License: CC BY 4.0](https://img.shields.io/badge/License-CC_BY_4.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)
[![Version: v1.5.0-beta.2](https://img.shields.io/badge/Version-v1.5.0-beta.2-blue.svg)](CHANGELOG.md)

**Name:** Docs as Software (DAS) Standard · [Chinese edition](SPECIFICATION.zh-CN.md)
**Maintained by:** AzzCraft Inc.
**Copyright:** © 2026 AzzCraft Inc.
**Last updated:** 2026-12-11

---

## Introduction

This document defines the **engineering methodology** used to build AI-enabled products safely and efficiently. It serves as a **canonical reference** for:

* **System topology:** Explicit rules for monorepo vs. multi-repo splitting to avoid runtime complexity.
* **Contract governance:** Strict schemas, semantics, and fixtures for all cross-boundary artifacts.
* **SDMM (Single-Deploy Modular Engineering):** Patterns for keeping AI changes bounded and reviewable.
* **Canonical contracts:** Standardized envelope shapes to prevent "adapter-by-accident" drift.
* **Verification:** One-command `verify` gates and AI-friendly task decomposition.
* **DDD/BDD alignment:** Integration of Bounded Contexts (DDD) and Executable Scenarios (BDD) into the engineering lifecycle.

This standard is designed to be forked and adopted by organizations seeking rigorous AI engineering practices.


## Normative language

This standard uses **BCP 14** requirement keywords (RFC 2119 + RFC 8174).

- The primary normative keywords used in this document are: **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, **MAY**.
- If synonymous terms appear (e.g., **REQUIRED**, **SHALL**, **SHALL NOT**, **RECOMMENDED**, **OPTIONAL**), they MUST be interpreted as the corresponding BCP 14 keyword; authors SHOULD prefer the primary keywords above for clarity.
- Lowercase forms (“must”, “should”, etc.) are non-normative unless explicitly marked.

Interpretation guidance:

- **MUST / MUST NOT**: required for correctness, safe evolution, security, or drift prevention.
- **SHOULD / SHOULD NOT**: strongly recommended; deviation requires explicit justification and compensating controls.
- **MAY**: optional.

## 1. What this standard optimizes for

AI-assisted development changes the dominant failure modes. This methodology optimizes for:

1. **AI-safe change scoping**
Modular boundaries that allow an AI agent (or a human) to modify one unit without implicit coupling across the system.

1. **Contract-driven integration**
Anything that crosses a repo boundary, service boundary, or persists beyond a deploy is treated as a contract surface: schema + semantics + fixtures + executable checks.

1. **Replayability and debuggability**
If a run produces an output, there is a bounded, reviewable artifact (RunManifest + PipelineResult + JobEnvelope) that explains why.

1. **Budgeted computation**
Algorithm/model workloads enforce budgets in-loop. Budget exhaustion is explicit and machine-readable.

1. **Compatibility-aware evolution**
Mixed-version reality is assumed (rolling deploys, caches, queues, dashboards). Expand/dual-support/contract is the default for externally observed or persisted surfaces.

1. **One-command verification**
A single `verify` entrypoint exists per repo, and a system-level `verify` exists in the integration harness.

1. **Ubiquitous language & bounded contexts (DDD)**
Domain terms, ownership boundaries, and invariants are explicit and traceable to contracts and code.

1. **Executable behavior specifications (BDD)**
Critical workflows are specified as Given/When/Then scenarios and enforced via automated checks so documentation stays “alive”.

## 2. Scope, precedence, and core definitions

### 2.1 Precedence and conflict resolution

1. **Security / compliance policy** takes precedence over all engineering methodology.
1. This unified standard is the governing rule set across repos.
1. Appendices are included for completeness and deep-dive reference. If any appendix conflicts with the Main Body, the Main Body takes precedence. **Examples are non-normative**; when in doubt, implement the definitions in §4 and treat inconsistent examples as bugs to be fixed.
1. **Linked addenda and template files** referenced by this standard (even if stored as separate `.md` files) are considered **normative appendices** unless explicitly labeled as *informative*. If any linked addendum conflicts with the Main Body, the Main Body takes precedence.
1. Repo-local docs MAY add stricter rules, but MUST NOT relax any **MUST/MUST NOT** requirements in this standard.


### 2.2 Core definitions

- **Repo boundary**: a source-control boundary (separate repo or package with an independent release lifecycle).
- **Runtime boundary**: a deployed process/service boundary (introduces network hops and distributed failure modes).
- **Contract surface**: any interface that is externally observed and/or persisted and read later. Contract surfaces are **Compatibility Mode by default**.
- **Compatibility Mode**: producer and consumer do **not** ship atomically; mixed versions are observable. Requires explicit compatibility windows and expand/contract evolution.
- **Refactor Mode**: a boundary behaves “atomically” from the perspective of the environment observing it (either within a single deployable artifact, or via a strictly enforced atomic cutover where no requests observe mixed versions). No persisted/external observation crosses the boundary.
  - **Clarification:** If you cannot *prove and enforce* “no mixed versions,” treat the boundary as **Compatibility Mode**.

- **Contract hub**: the canonical home for cross-boundary contracts shared across repos: schemas, **semantics** (invariants/defaults/redaction), fixtures, stable identifiers, and executable checks. For HTTP surfaces, this includes (or references) a machine-readable endpoint inventory (e.g., `contracts/api/`).
- **SDMM / Single-Deploy Modular Engineering**: build-time modularization inside a repo while shipping as one deployable artifact per app/service/library.
- **Doc set (Master Doc set)**: a versioned set of documents that collectively satisfy the Master Doc requirements (§9.1), consisting of a single **canonical index entrypoint** (the Master Doc) plus zero or more linked sub-docs.
- **Context Pack**: a token-budgeted, read-optimized slice of the doc set intended for fast onboarding and AI/human execution (typically includes scope, invariants, contract inventory, `verify` commands, and current tasks).
- **Doc drift**: any inconsistency between documentation (Master Doc / UI Spec / addenda) and the actual behavior, contracts, fixtures, or verification gates of the codebase.

### 2.3 Conformance profiles and cost controls (scalable adoption)

This standard is intended to work for both small, fast-moving teams and large, multi-team organizations. To avoid accidental over-engineering (or accidental under-governance), every project MUST declare a **conformance profile** in the canonical Master Doc header (Document Control):

- **L0 - Prototype**: exploration or pre-product; prioritize speed while still protecting users and data.
- **L1 - Product**: a shipped product with regular iteration; balance speed with reliability.
- **L2 - Platform/Enterprise**: multi-team, high-trust, or regulated; maximize stability, compatibility, and auditability.

Rules:

- **MUST:** Declare exactly one profile (`L0|L1|L2`) in the canonical Master Doc.
- **MUST:** Documents newly created or adopted under v1.4.0 MUST state the declaration explicitly in merged documentation.
- **SHOULD:** Legacy documents that conformed to v1.3.x SHOULD materialize an explicit profile before adopting v2.0.0. During the v1 compatibility period, tooling MAY report a missing legacy declaration as a migration warning and use the historical `L1` value; v2.0.0 MAY make omission a verify failure.
- **MUST:** Regardless of profile, externally observed or persisted surfaces (public APIs, stored artifacts, identifiers) MUST use **Compatibility Mode** and MUST be fixture-backed.
- **SHOULD:** Teams SHOULD evolve profiles over time (typical path: `L0 → L1 → L2`).
- **SHOULD:** Tooling SHOULD source the allowed enum from `standard_manifest.json` rather than hard-coding local copies.

Terminology note: this document uses **P0/P1/P2** in checklists to mean priority/severity; conformance profiles are **L0/L1/L2**.

Practical profile guidance (non-exhaustive):

| Area | L0 - Prototype | L1 - Product | L2 - Platform/Enterprise |
| --- | --- | --- | --- |
| Docs as Software (DAS) | Master Doc required but MAY be short; keep traceability limited to critical flows. | Master Doc required; traceability for critical flows is expected. | Master Doc required; traceability SHOULD be automated and comprehensive for all critical surfaces. |
| Compatibility discipline | Compatibility for persisted/external only; internal boundaries MAY use Refactor Mode if you can deploy atomically. | Compatibility default for cross-boundary; Refactor Mode allowed for truly internal, atomically deployed surfaces. | Compatibility is the default; refactor-mode exceptions are rare and must be documented. |
| Design tokens | Tokens REQUIRED only for shared UI kit; prototypes MAY use “magic values” in bounded areas. | Tokens REQUIRED for shared surfaces; use token incubation for rapid iteration. | Strict token enforcement across the codebase (no “magic values” outside token sources). |
| Verify gates | PR gates MUST be fast; heavy E2E/visual gates MAY run nightly or pre-release. | Balanced PR gates + nightly full gates. | Comprehensive gates; visual + E2E are expected as merge gates for critical repos. |
| Determinism / replay | Replay harness and fixtures MUST exist for Tier 0/1 pipelines and be part of the applicable CI gates (§7.3, §12.4); keep the selected set small and prefer invariant-based assertions. | Run replay in CI for all Tier 0 and Tier 1 pipelines (§7.3). Projects choose how often replay blocks merges. Keep fixtures small and maintainable. | Replay and evaluation gating are strict and audited. |

Profiles are cost controls, not loopholes.

- **MUST (when selecting `L0`):** If the project selects conformance profile `L0`, it MUST document what is intentionally deferred, who owns that debt, and when/why it will be revisited (date or explicit trigger).

### 2.4 Interaction profiles (HFVI extension)

Conformance profiles (L0/L1/L2) control engineering cost and gate strictness. Some products also have materially different interaction risk: classic workflow UIs, **headless** services/workers, and high-fidelity visual interaction surfaces (canvas/WebGL/game-like UI). To keep these products implementable and testable, each project MUST additionally declare an interaction profile in its canonical Master Doc.

Interaction profiles:

- `standard_ui`: form/workflow-centric UI where Appendix D is typically sufficient.
- `headless`: no primary end-user screen inventory; the governed interaction surfaces are operator commands, APIs, jobs, packets, runtime surfaces, or machine-to-machine integrations.
- `hfvi_canvas_webgl_game`: high-fidelity visual interaction (canvas/WebGL/game-like interaction surfaces).

Rules:

- **MUST:** Declare exactly one interaction profile (`standard_ui|headless|hfvi_canvas_webgl_game`) in the canonical Master Doc.
- **MUST:** Documents newly created or adopted under v1.4.0 MUST state the declaration explicitly in merged documentation.
- **SHOULD:** Legacy documents that conformed to v1.3.x SHOULD materialize an explicit interaction profile before adopting v2.0.0. During the v1 compatibility period, tooling MAY report a missing legacy declaration as a migration warning and use the historical `standard_ui` value; v2.0.0 MAY make omission a verify failure.
- **MUST:** If `headless` is declared, the project MUST provide a **Headless Surface Note** (see Appendix M) or a local-extension-declared equivalent that maps back to core doc type `headless_surface_note` for machine checks.
- **MAY:** A repo MAY keep a thin `UI_SPEC = N/A` pointer doc for navigation or legacy compatibility, but that pointer doc MUST link to the governing Headless Surface Note (or extension-mapped equivalent) and is **not sufficient by itself**.
- **MUST:** The governing screenless-surface doc MUST identify the operator surface, CLI/API surfaces, job/runtime surfaces, packet/export surfaces, and why no screen inventory exists. For mixed projects (§13.2), document the headless surfaces actually provided in the existing specifications. Projects with screens need not explain their absence.
- **MUST:** If `standard_ui` or `hfvi_canvas_webgl_game` is declared, the project MUST maintain a UI Spec Appendix or a local-extension-declared equivalent that maps back to core doc type `ui_spec` for machine checks.
- **MUST:** If `hfvi_canvas_webgl_game` is declared, the project MUST adopt the HFVI requirements in §6.8 and Appendix K.
- **SHOULD:** Tooling SHOULD source the allowed enum from `standard_manifest.json` rather than hard-coding local copies.
- **SHOULD:** HFVI projects SHOULD treat interaction surfaces as contract surfaces for the purposes of fixtures, replayability, and verification gates.

### 2.5 Machine-readable standard manifest, repo-canonical release artifacts, and extension mechanism

Human-readable prose is not enough for suites, factories, verify runtimes, or released standard bundles. Each governed release of this standard MUST ship machine-readable artifacts that tools can consume without scraping Markdown, and the **standard repo/bundle itself** MUST be self-describing enough to be locked, mirrored, and verified.

Required artifacts for a governed **repo-canonical release** of the standard:

- `VERSION`
- `CHANGELOG.md`
- `SPECIFICATION.md`
- `scripts/verify`
- `.github/workflows/verify.yml`
- `standard_manifest.json`
- `standard_manifest.schema.json`
- `suite_version_closure.schema.json`
- `suite_lock.schema.json`
- `tooling_lock.schema.json`
- `local_extension_manifest.schema.json`
- `verify_registry.schema.json`
- `verify_report.schema.json`
- `release_snapshot_manifest.schema.json`
- `template_catalog.json`
- `template_catalog.schema.json`
- `verify_registry.json`
- `release_snapshot_manifest.json`

Release-package completeness rules:

- **MUST:** Every path listed in `requiredArtifacts` for a governed release MUST physically exist in the published release bundle at the declared relative path.
- **MUST:** Repo-canonical release bundles MUST ship an actual `release_snapshot_manifest.json` and an actual `verify_registry.json` for the standard repo/bundle itself.
- **MUST:** Internal links from `SPECIFICATION.md` to externalized appendices, companion addenda, examples, and machine-readable artifacts MUST resolve inside the release bundle; broken release-bundle links are a release failure.
- **SHOULD:** Release CI SHOULD run a package-completeness self-check that validates `requiredArtifacts`, `normativeArtifactRefs`, and `supportingArtifactRefs` against the actual bundle contents before publication.

`standard_manifest.json` MUST include, at minimum:

- `standardVersion`
- normative enums for:
  - conformance profiles,
  - interaction profiles,
  - document status values,
  - gate cadences,
  - gate enforcement classes,
  - doc-family roles used by the templates,
  - module kinds used by module docs,
  - addendum kinds used by governed release companions,
  - determinism values used by module docs,
  - repo roles,
  - tool classes,
  - tool placement targets,
  - verify gate kinds,
  - suite module states,
  - release snapshot kinds,
  - and verify-report outcomes,
- machine-readable **metadata-field -> enum bindings** for canonical governed metadata fields (for example `Status -> docStatuses`, `Interaction profile -> interactionProfiles`, `Addendum kind -> addendumKinds`) so verify runtimes do not need repo-local hard-coded mappings,
- machine-readable **section-value -> enum bindings** where a governed section uses normative enum values (for example `module_doc -> Determinism -> determinismValues`),
- required metadata fields by doc type,
- required sections and, where applicable, required **subsections** by doc type/profile,
- machine-readable **conditional requirements** when a rule depends on profile, interaction profile, or module kind (for example `L2` requiring a Context Pack, or `headless` requiring a Headless Surface Note),
- machine-readable cadence / enforcement definitions sufficient for suites, factories, and dashboards to display gate meaning without scraping prose,
- machine-readable definitions for repo roles, tool classes, tool placement targets, verify gate kinds, suite module states, and release snapshot kinds,
- references to appendix files and other normative machine-readable artifacts,
- tooling expectations required by Appendix L,
- any shipped **normative addenda** that are part of the governed release package,
- the machine-readable **template catalog** mapping core doc types to official shipped templates,
- and schema refs for `suite_lock`, `verify_registry`, `verify_report`, and `release_snapshot_manifest` when those mechanisms are part of the governed release.

Release manifests MAY additionally expose **supporting example artifact refs** separately from normative artifact refs so tools can discover shipped examples without misclassifying them as normative inputs.

Status metadata rules:

- **MUST:** The document status enum is normative: `draft | active | frozen | deprecated`.
- **MUST:** Docs that declare a status MUST use only the normative enum values from `standard_manifest.json`.
- **SHOULD:** Verify tooling SHOULD fail on unknown status values rather than silently normalizing them.

Machine-readable conditional rules MAY require not only the presence of metadata fields, but also specific **metadata values** when a doc type has a fixed semantic role (for example `Doc family role = canonical_entrypoint`, or `Interaction profile = headless` for a Headless Surface Note).

- **MUST:** If the release package uses governed companion docs of type `normative_addendum`, the machine-readable manifest/schema pair MUST require those entries explicitly rather than leaving them optional in schema validation.
- **MUST:** `Addendum kind` MUST be governed by a normative enum in the machine-readable manifest/schema pair rather than existing only as free-text template metadata.
- **MUST:** Repo-canonical standard bundles MUST declare a `VERSION` file, a self-verify command, and CI metadata in `requiredArtifacts`; a bundle that lacks those repo-canonical artifacts MUST NOT be presented as the canonical governed release.
- **SHOULD:** Suites and verify runtimes SHOULD consume metadata-field enum bindings from `standard_manifest.json` instead of inferring them from prose or hard-coded field-name heuristics.

Standard-release companion docs such as deployment/governance companions SHOULD be represented as governed doc type `normative_addendum` in the release manifest rather than sitting outside the machine-readable doc-family model.

Extension mechanism:

- **MAY:** Repos MAY define local extensions to profiles, doc families, gate packs, repo roles, tool classes, tool placement targets, verify gate kinds, release snapshot kinds, metadata fields, or other governed registries, but only through an explicit **local extension manifest** referenced from the project Master Doc.
- **MUST:** Extension identifiers MUST be namespaced (for example `x-...` or `org.example....`) so they cannot be mistaken for core DAS enums.
- **MUST:** Each extension MUST declare: `name`, `namespace`, `kind`, `extensionPoint`, `owner`, `scope`, and `compatibilityNote`.
- **MUST:** Each extension MUST also declare at least one review/normalization trigger: `upstreamingTrigger` **or** `reviewDate`.
- **MUST:** If an extension defines a repo-local **doc type** intended to satisfy a core DAS doc-type requirement, it MUST declare `mapsToCoreDocType` so tooling can treat the alias as satisfying the core requirement.
- **SHOULD:** Local extension manifests SHOULD validate against `local_extension_manifest.schema.json` shipped with this release of the standard.
- **MUST NOT:** Repos MUST NOT silently widen normative DAS enums in code or docs without declaring the extension in machine-readable form.


## 3. System topology and repo boundaries (monorepo vs multi-repo)

### 3.1 Critical distinction: repo boundaries vs runtime boundaries

A common failure mode is equating “more repos” with “more services.”

- **Repo split** is a development organization decision: it reduces change scope, clarifies ownership, and improves AI edit safety.
- **Service split** is a runtime architecture decision: it introduces network hops, operational complexity, and distributed failure modes.

**MUST:** Do not introduce a new runtime service solely to make code “smaller” or “AI-sized.” **SHOULD:** Prefer SDMM-style modularization inside a single runtime until operational requirements justify service splits.

### 3.2 Topology choices (choose the smallest topology that works)

#### Topology A - Monorepo with strict internal packages (SDMM)

Use when:

- one team owns most of the surface area,
- atomic refactors are practical,
- you want simplest integration and fastest iteration.

Risks:

- ownership and release coupling,
- insufficient discipline can devolve into “monolith with folders.”

#### Topology B - Multi-repo with a contract hub

Use when:

- teams have independent release cadences,
- different languages/toolchains dominate,
- platform/security boundaries require repo separation.

Non-negotiable requirement:

- a single authoritative **contract hub** as defined in §3.5, with changes governed by §3.3.

#### Topology C - Hybrid (common and recommended)

Typical for AI products:

- a dedicated contract hub,
- separate `algo` and `backend`,
- optional separate `frontend`,
- an `integration` repo for system-level verification.

### 3.3 Recommended multi-repo baseline (Topology B / Hybrid)

A typical system is organized as:

1. `contracts` - canonical contract hub (schemas, fixtures, identifiers, API registry, codegen config)
1. `backend` - system-of-record + orchestrator (preferred owner for long-running jobs)
1. `algo` - model/compute service or algorithm library
1. `frontend` - UI client (if applicable)
1. `integration` - docker-compose/dev env + end-to-end smoke tests + compatibility runners (high leverage)
1. `data-evals` - offline datasets and benchmark reports (no secrets / no raw PII; optionally a separate artifact store)

**MUST:** Treat all cross-repo boundaries as **Compatibility Mode** unless you can prove and enforce atomic cutover for an internal, non-persisted interface (§5.4). Cached records and queued messages still require compatibility across deployments (§4.2).

### 3.4 What each repo owns (normative)

#### Repo: `contracts` (Contract Hub)

Owns:

- canonical schemas (JSON Schema / Protobuf; OpenAPI fragments only when OpenAPI-first or stored as generated snapshots),
- contract semantics notes (field meaning, invariants, defaults, error mapping, redaction rules), preferably stored under `contracts/semantics/` (or embedded in schema descriptions with stable refs),
- a machine-readable endpoint inventory for HTTP surfaces, held or referenced by the hub (§2.2). The recommended location is `contracts/api/`. An inventory is also recommended for RPC surfaces,
- fixtures (known-good and known-bad),
- stable identifier sets (route IDs, job types, stage IDs, error codes, permission codes, feature flags),
- codegen configuration and generated clients (when applicable),
- executable checks (schema validation, contract tests, drift detection).

**MUST NOT:** contain business logic or runtime orchestration.

#### Repo: `frontend`

Owns:

- UI/UX and view state,
- client-side validation and user-visible mapping from error codes → UI states,
- generated API clients or thin wrappers.

**SHOULD:** Internally modularize using SDMM Frontend Track (§6).

#### Repo: `backend` (system-of-record + orchestrator)

Owns:

- stable public APIs for clients and integrations,
- canonical validation and canonical error mapping,
- long-running job orchestration for AI workloads,
- idempotency, retries, and cancellation policy.

**SHOULD:** Remain a modular monolith unless runtime splits are operationally justified.

#### Repo: `algo` (model/compute service)

Owns:

- core algorithm/pipeline execution,
- model inference, prompt pipelines, retrieval/tool calling (if applicable),
- strict validation/normalization of model outputs against schemas,
- run manifests and replay tooling (in collaboration with `integration`).

**SHOULD:** Internally modularize using SDMM Algorithm Track (§7).

#### Repo: `integration`

Owns:

- system-level `verify` (smoke tests, compatibility runners, replay runners),
- local dev environment composition,
- release-sequencing tests (old/new contract decode fixtures across repos).

#### Repo: `data-evals` (optional but high leverage)

Owns:

- evaluation datasets, rubrics, and benchmark harnesses,
- versioned dataset manifests,
- evaluation reports used for gating releases.

**MUST:** contain scrubbed/synthetic data only unless explicitly approved by compliance.

### 3.5 Contract hub requirements (non-negotiable for multi-repo)

If your system is multi-repo (Topology B/C) or hybrid, a canonical **contract hub** is not optional.

The contract hub MAY be implemented as:

- a dedicated `contracts` repo (common), or
- a versioned `contracts/` package published from a monorepo, or
- another versioned package boundary, as long as it is the **single source of truth** for cross-boundary schemas/IDs/fixtures.

Cost-control rules:

- **MUST:** In CI and production builds, consumers MUST depend on a **pinned** contract version (not `latest`).
- **SHOULD:** For local development, teams SHOULD support a **local override** (workspace/path dependency, git submodule, etc.) so contract changes can be developed without breaking developer flow.

**MUST:** The contract hub MUST treat contracts as **complete artifacts**, not “just schemas”. A contract is only complete when it has:

1. **Schema**: machine-validated structure (JSON Schema / Protobuf; OpenAPI components only when OpenAPI-first).
1. **Semantics**: field meaning, invariants, defaults, error conditions, redaction rules.
1. **Fixtures**: known-good and known-bad examples, including edge cases.
1. **Executable checks**: CI that validates schemas and fixtures, plus compatibility runners for versioned surfaces.

**SHOULD:** Contracts that are used across languages SHOULD have:

- generated types/clients (or at least strongly-typed adapters),
- a single canonical identifier set (error codes, stage IDs, job types).

#### Minimal contract hub layout (recommended)

> **SSOT note:** If multiple representations exist (e.g., OpenAPI + separate payload schemas), you MUST designate exactly one as the **authoring SSOT** and treat the others as generated artifacts with drift checks.

```
contracts/
  api/                    # recommended location for the required HTTP inventory (method/path/auth/status codes)
  schemas/                # payload structures (JSON Schema / Protobuf / etc.)
    run_manifest.schema.json
    pipeline_result.schema.json
    job_envelope.schema.json
  semantics/              # non-schema semantics (invariants/defaults/error mapping/redaction); stable refs
    run_manifest.md
    pipeline_result.md
    job_envelope.md
  fixtures/               # golden samples (valid/invalid; optionally compat)
    run_manifest/
      valid/
      invalid/
    pipeline_result/
      valid/
      invalid/
  identifiers/            # (aka ids/) stable value domains (error codes, permission codes, job types, route IDs)
    error_codes.(json|ts)
    stage_ids.(json|ts)
    job_types.(json|ts)
  openapi/                # (optional) generated snapshots for publishing/SDKs (DO NOT EDIT by hand)
    public-api.yaml
  codegen/
    generators/
  scripts/
    verify
    compatibility_runner
  CHANGELOG.md
  README.md
```

**Semantics location rule:** Every cross-boundary schema or API surface MUST have a stable Semantics reference. Semantics MAY be encoded directly in schema constraints/`description` fields, but SHOULD also be linkable as a dedicated doc (e.g., `contracts/semantics/<contract_id>.md`) so Master Docs and tooling can reference it consistently.



### 3.6 Integration harness requirements (system truth source)

Multi-repo without an integration harness degenerates into “it compiles in my repo” drift.

**MUST:** Provide an `integration` repo (or an equivalent location) that can:

- stand up the minimal system locally (compose/k8s/devcontainer),
- run an end-to-end smoke flow across the actual components of the applicable workflow (for example Frontend → Backend → Algorithm when all three exist),
- run **compatibility-mode decoding tests** using fixtures from the contract hub,
- run replay tests for algorithm runs when external dependencies exist.

**SHOULD:** Treat the integration harness as the canonical place for:

- cross-repo release sequencing tests,
- “old consumer reads new producer” and “new consumer reads old producer” checks.

## 4. Canonical contracts and naming (cross-boundary + persisted)

### 4.1 Casing policy

#### C1 - DAS-owned fields in serialized contracts

**MUST:** DAS-owned canonical fields in persisted contracts or contracts exchanged across repositories or services MUST use `camelCase`. Preserve native field names where an external, legacy or regulatory format specifies them. Document the lossless mapping under §13.7. Leave user content, dynamic data keys and HTTP header names unchanged.

Examples: `runId`, `jobId`, `stageId`, `sideEffectsMode`, `inputHash`, `manifestHash`.

#### C2 - Internal code conventions are separate

Internal implementation MAY use language idioms (e.g., `snake_case` in Python). At serialization boundaries, DAS-owned fields MUST follow C1.

#### C3 - Protobuf / gRPC note (allowed)

- `.proto` field names SHOULD follow Protobuf style (`snake_case`).
- If a Protobuf surface is exposed via **JSON** (REST gateway, fixtures, logs, debug exports), DAS-owned canonical field names **MUST** use `camelCase`. Preserve external field names and dynamic keys as specified in C1.
  - Use the default Protobuf JSON mapping (which emits lowerCamelCase) or explicit options/mappings.
- This casing rule applies to **serialized payloads**, not to in-memory property names.

### 4.2 Contract surfaces and evolution modes

**MUST:** Treat the following as **Compatibility Mode** surfaces even inside a “single deploy” repo:

- API responses and error envelopes
- events/messages/stream frames
- persisted artifacts (files, cached results, queue payloads, run manifests)
- dashboards/metrics schemas relied upon operationally
- long-lived sessions (SSE/WS) spanning deploy boundaries

**MUST:** Any breaking change to a Compatibility Mode surface MUST use expand/dual-support/contract with an explicit compatibility window.

#### 4.2.1 Compatibility rules (tolerant readers, explicit defaults)

For Compatibility Mode surfaces:

- **MUST:** Readers MUST be tolerant of unknown fields on legacy surfaces with that contract. For current objects apply §13.6 to extensions and §13.7 to native formats. Closed objects reject unknown fields.
- **MUST:** Writers MUST NOT remove or repurpose existing fields without a dual-support window.
- **MUST:** Defaults MUST be explicit and documented (do not rely on “missing means false” without stating it).
- **SHOULD:** Prefer additive fields over changing meaning of existing fields.
- **SHOULD:** When deprecating, add an explicit `deprecatedFields` note in schema docs and a removal date.

#### 4.2.2 Versioning guidance

- **SHOULD:** Include `schemaVersion` on persisted artifacts (RunManifest, PipelineResult, JobEnvelope, DatasetManifest, EvalReport).
- **MUST:** A breaking schema change MUST increment major version (SemVer) and MUST be guarded by compatibility runners.
- **MUST:** A compatibility window MUST be defined when producers and consumers do not ship atomically.

### 4.3 Canonical identifiers (stability requirements)

These identifiers MUST be treated as contract surfaces (do not rename without Compatibility Mode handling):

- `jobType`, `jobId`
- `runId`
- `profileId`
- `configId` / `configHash`
- `stageId`
- error `code` values
- diagnostic `codes[]`
- dataset IDs / metric IDs / score IDs used for gating
- prompt IDs / tool allowlist IDs (when applicable)

### 4.4 Canonical envelope shapes (normative)

This section defines the canonical JSON shapes used across repos. If you already have an equivalent envelope, you MUST provide a documented mapping and keep it lossless.

#### 4.4.1 ErrorEnvelope (cross-boundary, bounded)

```
{
  "code": "validation.failed",
  "kind": "invalidArgument|unauthorized|forbidden|notFound|conflict|rateLimited|timeout|unavailable|internal",
  "message": "Short, user-safe summary (no PII).",
  "retryable": false,
  "details": {},
  "correlation": { "requestId": "req_…", "traceId": "trace_…" }
}
```

Rules:

- **MUST:** `code` is stable and machine-readable.
- **MUST:** `message` is bounded and redaction-safe by default.
- **SHOULD:** `details` is shallow and bounded; avoid embedding large payloads.

#### 4.4.2 Diagnostics (bounded, structured, safe to log)

```
{
  "codes": ["ok"],
  "kv": { "modelId": "gpt-4.1", "profileId": "prod@4" },
  "counters": { "tokens": 812, "dbQueries": 3 },
  "notes": ["optional bounded strings"]
}
```

Rules:

- **MUST:** `codes` is an array (multiple reasons are common).
- **SHOULD:** `kv` values are scalars/short strings.
- **MUST:** diagnostics are redaction-safe by default.

#### 4.4.3 Budget (ledger-friendly; allocated/consumed/remaining)

Budgets MUST be explicit for algorithm execution and SHOULD be recorded in both manifests and job envelopes.

```
{
  "scope": "pipeline|stage:llm|tool:webSearch",
  "allocated": { "timeMs": 1500, "tokens": 2000, "externalCalls": 50 },
  "consumed": { "timeMs": 108, "tokens": 812, "externalCalls": 3 },
  "remaining": { "timeMs": 1392, "tokens": 1188, "externalCalls": 47 },
  "termination": { "code": "ok|tokens_exhausted|time_exhausted|external_calls_exhausted|cancelled" },
  "children": []
}
```

Rules:

- **MUST:** resource names are stable (`timeMs`, `tokens`, `externalCalls`, etc.).
- **MUST:** if budget exhaustion occurs, `termination.code` MUST be set to a stable value.
- **SHOULD:** hierarchical `children` budgets exist for non-trivial pipelines (pipeline → stage → tool/model).

#### 4.4.4 RunManifest (required for production algorithm outputs)

A RunManifest answers: **“Why did we produce this output?”** It is a persisted artifact and therefore **Compatibility Mode** by default.

Minimum required fields (normative):

- `schemaVersion` (SemVer recommended)
- `runId`
- `createdAt`
- `correlation.requestId` and/or `correlation.traceId` (when applicable)
- `pipeline.id`
- `algorithm.version` (git SHA/build version/container digest)
- `contracts` (contract pins: IDs → versions/hashes)
- `config.profileId` + (`config.configId` OR `config.configHash`) (or equivalent; MUST be immutable)
- `inputRef.rawInputId` AND at least one of: `inputRef.inputHash` or `inputRef.snapshotId`
- `sideEffectsMode` (**required**): `dryRun|sandbox|live`
- `budget` (at least pipeline-level allocated/consumed/remaining)
- `determinism.tier` (tier0|tier1|tier2) and any required determinism parameters (seed, concurrency, model pins)

Illustrative shape:

```
{
  "schemaVersion": "1.0.0",
  "runId": "2026-01-10T18:00:01Z/9b1d…",
  "createdAt": "2026-01-10T18:00:01Z",

  "correlation": { "requestId": "req_abc", "traceId": "trace_xyz" },

  "pipeline": { "id": "summarize.v2" },
  "algorithm": { "version": "git:abc123" },

  "contracts": {
    "run.manifest.v1": "1.0.0",
    "pipeline.result.v1": "1.0.0",
    "job.envelope.v1": "1.0.0"
  },

  "config": { "profileId": "prod@4", "configId": "cfg_01HZ…", "configHash": "sha256:…" },

  "inputRef": {
    "rawInputId": "s3://bucket/raw/01HZ…",
    "inputHash": "sha256:…",
    "snapshotId": "snap_01HZ…"
  },

  "sideEffectsMode": "dryRun",

  "determinism": {
    "tier": "tier1",
    "seed": 123456,
    "concurrency": { "workers": 4 }
  },

  "budget": {
    "scope": "pipeline",
    "allocated": { "timeMs": 1500, "tokens": 2000, "externalCalls": 50 },
    "consumed": { "timeMs": 108, "tokens": 812, "externalCalls": 3 },
    "remaining": { "timeMs": 1392, "tokens": 1188, "externalCalls": 47 },
    "termination": { "code": "ok" },
    "children": []
  },

  "stageSummaries": [
    { "stageId": "retrieve", "status": "ok", "timeMs": 31, "codes": ["ok"] },
    { "stageId": "llm", "status": "degraded", "timeMs": 77, "codes": ["tokens_exhausted"] }
  ],

  "diagnostics": { "codes": ["run.succeeded"] }
}
```

Notes (normative):

- **MUST NOT:** embed `manifestHash` inside the RunManifest payload. `manifestHash` is the content hash of the **persisted RunManifest artifact** and MUST live in referencing objects (e.g., `PipelineResult.manifestRef`, `JobEnvelope.runs[].manifestRef`) or in storage metadata.
- **SHOULD:** compute `manifestHash` over a canonical serialization of the stored RunManifest (stable key ordering + no insignificant whitespace) so independent services can verify integrity.

#### 4.4.5 PipelineResult (algorithm output envelope)

A PipelineResult is the canonical “algorithm response” object. It MUST be losslessly wrappable into a JobEnvelope.

```
{
  "schemaVersion": "1.0.0",
  "runId": "2026-01-10T18:00:01Z/9b1d…",
  "pipeline": { "id": "summarize.v2" },
  "status": "ok|degraded|error|cancelled",

  "output": {},
  "warnings": [],

  "stageSummaries": [
    { "stageId": "retrieve", "status": "ok", "timeMs": 31 },
    { "stageId": "llm", "status": "ok", "timeMs": 77 }
  ],

  "budget": { "scope": "pipeline", "allocated": {}, "consumed": {}, "remaining": {}, "termination": { "code": "ok" }, "children": [] },
  "diagnostics": { "codes": ["pipeline.succeeded"] },

  "manifestRef": { "runId": "2026-01-10T18:00:01Z/9b1d…", "manifestHash": "sha256:…" },

  "error": null
}
```

Rules:

- **MUST:** `runId` links to a RunManifest.
- **MUST:** `status` and `error` are consistent (error present when status is error/cancelled).
- **SHOULD:** `stageSummaries` are present for non-trivial pipelines.

#### 4.4.6 JobEnvelope (orchestrator-level; long-running jobs)

A JobEnvelope is the canonical state/reporting object for long-running AI jobs orchestrated by the Backend. It is the **system-of-record** for job lifecycle and the integration object where Backend and Algorithm artifacts meet.

##### Job vs Run mapping (normative)

- A **Job** is the orchestrator record (`jobId`, queueing, retries, cancellation, SLA).
- A **Run** is a single execution attempt of the algorithm pipeline (`runId`, RunManifest, PipelineResult).
- **MUST:** A JobEnvelope MUST represent **multiple runs** when retries/fallbacks occur (`runs[]`), even if the common case is 1:1.
- **SHOULD:** A JobEnvelope SHOULD expose overall `startedAt`/`finishedAt` as job-level timestamps (first attempt start; final attempt finish).

This example uses abbreviated values. In [Cadence protocol v1](https://github.com/AzzCraft/cadence-oss/blob/main/cadence-protocol/examples/job_envelope.example.json), `runs[].attempt` is the attempt number. Record retry limits and backoff in the configuration identified by `profileId` and `configId` or `configHash`.

```
{
  "schemaVersion": "1.0.0",
  "jobId": "job_123",
  "jobType": "document.summarize",
  "status": "succeeded",
  "createdAt": "2026-01-10T18:00:00Z",
  "updatedAt": "2026-01-10T18:00:02Z",
  "startedAt": "2026-01-10T18:00:01Z",
  "finishedAt": "2026-01-10T18:00:02Z",

  "profileId": "prod@4",
  "configId": "cfg_01HZ…",
  "configHash": "sha256:…",

  "correlation": {
    "requestId": "req_abc", "traceId": "trace_xyz" },

  "sideEffectsMode": "dryRun",

  "inputRef": {
    "rawInputId": "raw_01HZ…",
    "inputHash": "sha256:…",
    "snapshotId": "snap_01HZ…"
  },

  "runs": [
    {
      "attempt": 1,
      "startedAt": "2026-01-10T18:00:01Z",
      "finishedAt": "2026-01-10T18:00:02Z",
      "manifestRef": { "runId": "2026-01-10T18:00:01Z/9b1d…", "manifestHash": "sha256:…" },
      "result": {
        "schemaVersion": "1.0.0",
        "runId": "2026-01-10T18:00:01Z/9b1d…",
        "pipeline": { "id": "summarize.v2" },
        "status": "ok",
        "output": {},
        "warnings": [],
        "stageSummaries": [
          { "stageId": "retrieve", "status": "ok", "timeMs": 31, "codes": [] },
          { "stageId": "llm", "status": "ok", "timeMs": 842, "codes": [] }
        ],
        "budget": {
          "scope": "pipeline",
          "allocated": { "timeMs": 1500, "tokens": 2000, "externalCalls": 50 },
          "consumed": { "timeMs": 873, "tokens": 812, "externalCalls": 3 },
          "remaining": { "timeMs": 627, "tokens": 1188, "externalCalls": 47 },
          "termination": { "code": "ok" },
          "children": []
        },
        "diagnostics": { "codes": ["pipeline.succeeded"] },
        "manifestRef": { "runId": "2026-01-10T18:00:01Z/9b1d…", "manifestHash": "sha256:…" },
        "error": null
      }
    }
  ],

  "diagnostics": { "codes": ["job.succeeded"] },
  "error": null
}
```

Rules:

- **MUST:** include `sideEffectsMode` so the orchestrator can request replay-safe runs.
- **MUST:** include `profileId` AND (`configId` OR `configHash`) so the execution configuration is reproducible.
- **MUST:** include `runs[].manifestRef` so results are explainable and auditable.
- **MUST:** if both `runs[].manifestRef` and `runs[].result.manifestRef` are present, they MUST be identical. Treat `runs[].manifestRef` as the canonical pointer; `runs[].result.manifestRef` exists because PipelineResult is portable outside the JobEnvelope.
- **MUST:** ignore unknown fields (“tolerant reader”) to enable additive evolution of this legacy envelope. New protected envelopes follow §13.6.

#### 4.4.7 DatasetManifest (evaluation inputs; pinned datasets)

Dataset manifests are immutable, versioned records used to pin evaluation inputs and enable reproducible scoring. They also capture the governance metadata needed to safely share and reuse datasets (provenance, license, and intended use).

```
{
  "schemaVersion": "1.0.0",
  "datasetId": "ds_summarization_core",
  "datasetVersion": "2026-01-10",
  "owner": "ml-platform",
  "pointOfContact": "slack:#ml-quality",

  "intendedUse": {
    "purpose": "CI gating for summarization",
    "restrictions": ["no-external-distribution"]
  },
  "provenance": {
    "source": "internal-labeling",
    "collectionMethod": "curated sample",
    "generatedAt": "2026-01-10",
    "generatedBy": "pipeline:dataset_build@9b1d4c7"
  },
  "license": {
    "terms": "internal",
    "restrictions": ["no-external-distribution"]
  },
  "sensitivity": {
    "pii": "none",
    "accessLevel": "restricted"
  },

  "schemaRef": "schemas/ds_summarization_core.schema.json",

  "splits": {
    "ci": { "count": 200 },
    "offline": { "count": 5000 }
  },

  "snapshotId": "registry://datasets/ds_summarization_core@2026-01-10",
  "contentHash": "sha256:…",
  "contentHashMethod": "sha256",

  "artifactRefs": {
    "raw": { "uri": "s3://datasets/ds_summarization_core/2026-01-10/raw.jsonl" },
    "normalized": { "uri": "s3://datasets/ds_summarization_core/2026-01-10/normalized.jsonl" }
  },

  "retention": { "windowDays": 90, "deletionOwner": "ml-platform" }
}
```

Rules:

- **MUST:** `intendedUse`, `provenance`, and `license` MUST be present.
- **MUST:** at least one of `snapshotId` or `contentHash` MUST be present.
- **MUST:** if `contentHash` is present, `contentHashMethod` MUST be present.
- **MUST:** once published, `datasetId + datasetVersion` is immutable.
- **MUST:** at least one entry in `artifactRefs` MUST be present.
- **SHOULD:** prefer content-addressing (`contentHash`) when feasible.
- **SHOULD:** `schemaRef` SHOULD point to a machine-checkable record schema (JSON Schema, Protobuf descriptor, etc.).
- **MAY:** include additional fields such as `storageUri` (convenience pointer) or `notes`; consumers MUST ignore unknown fields in this legacy manifest. New profiles follow §13.6.

#### 4.4.8 EvalReport (bounded summary + pointers)

```
{
  "schemaVersion": "1.0.0",
  "evalId": "summarize.v2.ci",
  "runAt": "2026-01-10T18:05:00Z",
  "dataset": { "datasetId": "ds_summarization_core", "datasetVersion": "2026-01-10" },
  "thresholds": { "rougeL": 0.25 },
  "metrics": { "rougeL": 0.28, "p95LatencyMs": 900 },
  "status": "pass|fail",
  "artifacts": {
    "fullReportRef": "s3://…/evalReports/…",
    "samplesRef": "s3://…/evalSamples/…"
  },
  "diagnostics": { "codes": ["eval.passed"] }
}
```

#### 4.4.9 AnnotatedContent and CitationSet (AI answers with references)

Many AI-enabled products rely on retrieval (RAG) and must render **citations** in a way that is consistent across backend/algo/frontend. This section defines a **pragmatic** contract that is robust to:

- model variability (hallucinated or missing citation markers),
- partial/streaming outputs,
- and privacy constraints (snippets may contain sensitive text).

At a minimum, producers MUST provide a machine-checkable mapping from **rendered content** to **reference records**. The contract MAY be embedded inside `PipelineResult.output` or referenced by URL; the shape below is **conceptual**.

Recommended representation (marker-based; avoids offset bugs):

```
{
  "schemaVersion": "1.0.0",
  "format": "markdown|plaintext",
  "text": "…answer text… [[ref:R1]] …more… [[ref:R2]]",
  "markers": { "syntax": "[[ref:{refId}]]" },
  "references": [
    {
      "refId": "R1",
      "label": "[1]",
      "sourceUri": "s3://…|https://…|doc://…",
      "title": "…",
      "snippet": "…",
      "metadata": { "chunkId": "…", "publishedAt": "2026-01-10" }
    }
  ],
  "integrity": {
    "status": "ok|partial|invalid",
    "issues": ["missing_ref:R2", "untrusted_marker:[doc_3]"]
  }
}
```

Optional representation (offset-based; only when you truly need positional spans):

```
{
  "format": "plaintext",
  "text": "…answer text…",
  "offsetUnit": "utf16CodeUnit", "integrity": { "status": "ok", "issues": [] },
  "inlineRefs": [
    { "refId": "R1", "start": 1, "end": 7, "label": "[1]" }
  ],
  "references": [ { "refId": "R1", "label": "[1]", "sourceUri": "…", "title": "…", "snippet": "…" } ]
}
```

Rules:

- **MUST:** `references[].refId` values are unique within the payload.
- **MUST:** Every rendered reference marker (or `inlineRefs[].refId`) MUST exist in `references[]`.
- **MUST:** Producers MUST apply a **sanitization layer** before emitting citations to the UI. Raw LLM output can contain bogus markers; the system MUST either:
  - convert them into a valid `AnnotatedContent` payload (setting `integrity.status` accordingly), or
  - drop/strip citations and return `integrity.status = invalid` with user-safe messaging.
- **MUST:** Producers MUST NOT include sensitive content in `snippet` by default; apply redaction/sanitization.
- **MUST (when `start/end` is used):** `offsetUnit` MUST be explicitly set and treated as part of the contract. For web UIs, `utf16CodeUnit` is RECOMMENDED to match JavaScript string indexing; prefer marker-based rendering to avoid cross-language offset bugs.
- **MUST:** Consumers MUST degrade gracefully if refs are missing/malformed (render text; do not crash the UI).

If the UI supports reference interactions (hover preview, side panel, click-through), that behavior MUST be specified in the UI Spec Appendix (Appendix D) for any screen that renders citations.

#### 4.4.10 StreamFrame (SSE/WS incremental updates)

If an operation streams progress or partial outputs to the UI, the stream MUST be defined as a canonical contract (schema + semantics + fixtures + checks). The goal is to allow independent iteration across repos without breaking streaming UX.

Canonical frame shape (conceptual):

```
{
  "schemaVersion": "1.0.0",
  "streamId": "stream_01HZ…",
  "laneId": "main",
  "seq": 12,
  "eventId": "evt_01HZ…",
  "kind": "delta|progress|lane_start|lane_end|final|error",
  "timestamp": "2026-01-15T12:34:56Z",

  "delta": {
    "mode": "append|replace",
    "path": "output.answer.text",
    "text": "…partial text…"
  },

  "progress": {
    "phase": "retrieval|tool|generation|postprocess",
    "percent": 0.4,
    "message": "Retrieving 3 documents…"
  },

  "final": { "pipelineResultRef": "s3://…/pipelineResult.json" },

  "error": { "code": "…", "message": "…", "details": {}, "retryable": false }
}
```

Notes:

- `laneId` enables **parallel agent/tool activity** (multiple lanes per `streamId`). If a system is strictly linear, use `laneId = "main"` only.
- `path` uses a JSON-pointer-like convention into the final materialized payload (e.g., `PipelineResult.output.*`).

Rules:

- **MUST:** `seq` is monotonically increasing per (`streamId`, `laneId`). Clients use it for ordering and de-duplication.
- **MUST:** Streams MUST end in `final` or `error` (no silent hangs). Consumers MUST time out and surface recovery actions.
- **MUST:** Producers MUST set `kind` and MUST only include the matching payload field for `delta`, `progress`, `final` or `error`. The control frames `lane_start` and `lane_end` carry only common fields.
- **MUST:** Clients MUST support `delta.mode = append` for streaming text surfaces.
- **SHOULD:** `delta.mode = replace` SHOULD be used sparingly (e.g., patching a single bounded field). If used, producers SHOULD ensure the UI can apply it without jitter (avoid frequent rewrites of large buffers).
- **SHOULD:** For compute-bound AI tasks, producers SHOULD emit `progress` frames when feasible. This is not required for correctness: UIs MUST still render a generic “Thinking/Working” state if progress is unavailable.

### 4.5 Design system contracts (tokens + components)

Design systems are cross-team, cross-repo integration surfaces. In AI-enabled products, **UI trust** is a primary quality attribute; accidental token drift or component regressions frequently cause user-facing inconsistency and undermine trust.

#### 4.5.1 Design tokens as contracts (required when using a shared design system)

- **MUST:** Design tokens (colors, spacing, typography, radii, shadows, motion) MUST be defined in a canonical, versioned contract surface:
  - either in the `contracts/` hub (recommended), or
  - in a dedicated `design-system` package that is consumed as a pinned dependency.
- **MUST:** Tokens MUST have a machine-readable schema (e.g., `tokens.schema.json`) and an explicit owner.
- **MUST:** Token changes MUST follow Compatibility Mode semantics:
  - **Breaking:** renaming/removing a token (consumers cannot read).
  - **Behavioral:** changing a token value in a way that materially changes appearance (requires explicit review and visual regression checks).
  - **Safe expand:** adding new tokens (non-breaking).
- **MUST:** Token names MUST be semantic and stable. Avoid “temp” tokens (e.g., `color-temp-1`). If temporary experimentation is needed, it MUST be done via a documented **incubator namespace** (e.g., `incubator.*`) with an owner and an expiry date.
- **MUST:** Frontend CI MUST forbid “magic” raw values where tokens exist (e.g., raw hex colors) **except** in the token source itself.
- **MAY (L0 prototypes):** “Magic values” MAY be used in clearly bounded prototype-only areas (e.g., `proto/` or feature-flagged experiments), but MUST NOT leak into shared UI kit components or shared surfaces consumed by multiple teams.

#### 4.5.2 Shared component contracts (recommended)

- **SHOULD:** Shared UI components SHOULD have stable identifiers (e.g., `COMP-###`) and documented props/events contracts (Storybook/docs).
- **MUST (when UI kit exists):** Every UI kit component state that is referenced by the UI Spec Appendix MUST:
  - exist as a Storybook story (or equivalent),
  - and be protected by visual regression snapshots in the frontend `verify` gate.
- **SHOULD:** Component contract changes should be treated like API changes: expand/contract, deprecations, and compatibility windows for major consumers.

## 5. SDMM core principles (Single-Deploy Modular Engineering)

SDMM (“Single-Deploy Modular Engineering”) is an architecture discipline for **one deployable** that is still split into **many independently understandable modules**. Legacy note: some earlier documents expanded SDMM as “Single-Deploy Modular Monorepo”; this unified standard uses “Engineering” to avoid implying a repo topology. It is the default pattern for:

- Frontend applications (one web app deploy, many feature modules).
- Backend services (one service deploy, many domain modules).
- Algorithm libraries/services (one pipeline deploy, many algorithm modules).

SDMM is not the only topology in this standard; see §3 for **multi-repo** systems. SDMM principles still apply *within* a repo even when the overall system is multi-repo.

### 5.1 SDMM goals

SDMM is designed to optimize for:

- **Local reasoning:** a developer can change one module without understanding the entire system.
- **Mechanical enforcement:** boundary rules are enforced by tools (linters), not memory.
- **Safe evolution:** clear rules for refactors vs compatibility changes.
- **Replaceability:** modules can be replaced or re-implemented behind stable public APIs.

### 5.2 Terms (normative)

- **Module:** a directory/package that owns a cohesive responsibility and has a **public entrypoint**.
- **Public API:** the only import surface other modules may use (e.g., `module/__init__.py`, `module/index.ts`).
- **Deep import:** importing anything inside another module that is *not* part of its public API (e.g., `module/internal/foo`).
- **Composition root:** the single place where concrete implementations are wired together (DI, factories, pipeline assembly). Modules MUST NOT self-assemble across boundaries.

### 5.3 Boundary rules (non-negotiable)

These rules apply to *all* SDMM tracks.

1. **Public API only**
- **MUST:** All cross-module imports go through the module’s public entrypoint.
- **MUST NOT:** Import from another module’s internal paths (“deep imports”).

1. **Explicit dependency graph**
- **MUST:** Define an explicit allowed dependency graph (layers or DAG).
- **MUST:** Enforce the graph mechanically (see Appendix A tooling).

1. **Acyclic dependencies**
- **MUST:** The module dependency graph is acyclic.

1. **No import-time side effects**
- **MUST:** Importing a module MUST be safe and fast.
- **MUST NOT:** Perform I/O, network calls, global mutations, or expensive initialization at import time.
- **SHOULD:** Put initialization behind functions, factories, or composition roots.

1. **Stable seams**
- **MUST:** Every module defines:
  - its public API surface,
  - the contracts it consumes and produces,
  - and the tests that validate those contracts.

### 5.4 Evolution modes (core concept)

This standard uses two evolution modes. They determine whether changes MUST preserve backward compatibility.

- **Compatibility Mode**: required when the artifact or interface is **externally observed or persisted** (APIs, events, DB rows, on-disk manifests, job envelopes, evaluation datasets, logs consumed by other systems).
  - **MUST:** Use additive changes and tolerant readers within the declared policy (§13.6, §13.7).
  - **MUST:** Provide migration windows for breaking changes (expand/contract).

- **Refactor Mode**: allowed only for an **internal, non-persisted** interface when the project can prove and enforce a cutover that prevents observable mixed versions (§2.2).
  - **MAY:** Make breaking changes if all callers are updated in the same deploy.
  - **MUST:** Still respect SDMM boundaries and dependency graph rules.

**Important:** Most SDMM code changes are in refactor mode; most **contracts** (§4) are in compatibility mode.

### 5.5 SDMM structure patterns (recommended)

These are recommended patterns that reduce coupling:

- **Thin module boundaries:** expose small, stable interfaces; hide internals.
- **Dependency inversion:** depend on interfaces/contracts, not concrete implementations.
- **Ports & adapters:** isolate I/O behind adapter modules; keep core deterministic.
- **Single composition root:** assemble pipelines/apps in one top-level module.

### 5.6 Anti-patterns (high-impact)

Avoid these; they reliably destroy SDMM over time:

- **Cross-module “helpers”** that become universal dependencies.
- **Feature modules importing each other’s internals** (hidden coupling).
- **“God modules”** that own too many responsibilities.
- **Implicit runtime wiring** (modules discovering each other at import time).

### 5.7 Enforcement (minimum)

- **MUST:** boundary enforcement tooling in CI (Appendix A).
- **MUST:** one canonical repo verify command (see §10.1).
- **SHOULD:** a “module map” doc (or generated graph) in the repo root.

## 6. SDMM Frontend Track (UI applications)

This track applies to web/mobile applications where the primary output is UI and user workflows.

### 6.1 Frontend module taxonomy (recommended)

A practical SDMM taxonomy for UI apps:

- `app/` (or `apps/web/`): the **app shell** (routing, providers, composition root).
- `features/`: user-facing feature modules (workflow-oriented).
- `ui/`: reusable UI components (design-system level).
- `core/`: cross-cutting utilities and domain-agnostic services (logging, auth client, telemetry).
- `contracts/` (or `contract_types/`): generated/imported contract types + stable identifiers (NOT the SSOT Contract Hub; see §3.4).


**Note:** In multi-repo topologies where the canonical Contract Hub is a repo/folder named `contracts/`, avoid naming an internal package `contracts/` if it causes confusion. Prefer `contract_types/`, `boundary_contracts/`, or similar for repo-local generated types and adapters.

### 6.2 Recommended dependency graph

A common graph that scales:

```
app (shell)
  -> features
      -> ui
      -> core
      -> contracts
ui
  -> contracts
core
  -> contracts
contracts
  -> (imports nothing)
```

Rules:

- **MUST:** `features/*` MUST NOT deep-import from other `features/*`.
- **MUST:** `ui/*` MUST NOT import from `features/*` (UI kit stays generic).
- **SHOULD:** Prefer “feature API” exports (e.g., `features/orders/public.ts`) rather than shared internal imports.

### 6.3 App shell rules (composition root)

The app shell owns:

- dependency injection / provider wiring,
- routing and navigation,
- feature registration,
- environment/config loading.

Modules MUST NOT:

- read environment/config at import time,
- register routes implicitly,
- instantiate global singletons outside the app shell.

### 6.4 Feature module rules

Each feature module MUST provide:

- a stable feature-level public API (routes, entry components, feature services),
- explicit states (loading/empty/ready/error/permission; plus AI-native states when applicable; see §6.7),
- tests for at least one critical happy path and one failure path.

Each feature module SHOULD:

- include a feature “contract map” that lists backend routes/job types it depends on,
- list the stable test selectors required for critical UI interactions (§9.3).

### 6.5 UI kit rules

The UI kit is **not** a dumping ground. It is a shared **contract surface**.

- **MUST:** UI kit components are generic and do not encode product workflows.
- **MUST:** UI kit MUST NOT call backend APIs directly (no network I/O). It MAY expose primitives, hooks, and adapters that the app shell wires to real services.
- **MUST:** UI kit MUST consume design tokens from the canonical token contract (see §4.5.1). Raw “magic” values are forbidden outside token sources.
- **MUST (when a UI kit exists):** UI kit MUST publish Storybook (or equivalent) and treat its stories as the canonical visual contract for atomic components.
- **SHOULD:** Shared components SHOULD have stable identifiers (e.g., `COMP-###`) and documented props/events; changes SHOULD follow expand/contract + deprecation windows.

### 6.6 Frontend testing gates (minimum)

Every frontend repo MUST provide a single `verify` entrypoint that runs locally and in CI.

Cost-control principle (aligned with §10):

- **MUST:** `verify` MUST be “review-loop fast” and deterministic.
- **SHOULD:** If end-to-end or visual suites are slow, repos SHOULD schedule them in the required **full mode** (§10.1) for nightly or pre-release checks. This scheduling advice leaves the fast and full entrypoints and required PR checks unchanged.

Minimum required gates (run in the default `verify` unless explicitly documented otherwise):

- **Boundary lint:** no deep imports; dependency graph enforced (Appendix A).
- **Unit tests:** key utilities + reducers/state machines.
- **Type/lint:** language-appropriate type checking and linting.
- **E2E smoke tests:** a **minimal** set of top workflows, traceable to the UI Spec Appendix (Appendix D). These tests MUST use stable selectors and SHOULD run against deterministic/stubbed dependencies whenever feasible.

Additional gates for AI-enabled UI (profile-aware):

- **MUST (L1/L2; for shared UI kit in all profiles):** **Token enforcement** - forbid raw “magic” styling values (hex colors, spacing, typography) where design tokens exist (see §4.5.1).
- **MUST (when a UI kit exists):** **Atomic component visual contract** - UI kit component states referenced by the UI Spec Appendix MUST be snapshotted (Storybook/Playwright/Percy/etc.). Running these snapshots in PR gates is RECOMMENDED when UI kit code changes; otherwise they MAY run in `--full` or nightly gates.
- **SHOULD (L1/L2):** **Accessibility gate** (axe-core or equivalent) on critical flows (keyboard, labels, focus, contrast).
- **SHOULD:** **Contract rendering tests** for AI-specific contracts consumed by the UI (citations, streaming frames, error code mapping).
- **SHOULD:** **Screen-level visual regression** for critical “trust” surfaces (approvals, billing, admin, safety settings).

Optional advanced automation:

- **SHOULD (advanced):** **Design-to-code traceability check** (e.g., `UI-###` ↔ named Figma frames via Figma API). This detects “orphaned specs” and “rotating links”.

### 6.7 AI-Native UX patterns (streaming, thinking, repair, citations)

AI-enabled UIs have failure modes that classic CRUD UIs often do not: probabilistic latency, streaming partials, tool-call fan-out, citation integrity drift, and “repair” loops. Standardizing these patterns improves user trust and reduces cross-team integration churn.

#### 6.7.1 Distinguish “Loading” from “Thinking”

- **Loading** (network latency): the UI is waiting for I/O (request in flight, polling, cache miss).
- **Thinking** (AI processing): the backend is executing a compute-bound step (retrieval, ranking, reasoning, composition) and may have meaningful progress to report.

Rules:

- **MUST:** For AI flows, the UI MUST render a distinct “Thinking/Working” state when the system is compute-bound (not only a generic network spinner).
- **SHOULD:** If AI compute time exceeds ~2 seconds, producers SHOULD emit structured progress frames (StreamFrame `kind=progress`) so the UI can show credible progress (e.g., “Retrieving 3 documents…”). If progress is unavailable, the UI MUST still show a generic Thinking state after an appropriate threshold.

#### 6.7.2 Streaming output

When a screen renders streamed content (chat, generation, long-form output):

- **MUST:** Streaming payloads MUST use the `StreamFrame` contract (§4.4.10) and be fixture-backed.
- **MUST:** The UI MUST preserve usability during streaming (scroll anchoring, selection stability, and the ability to cancel/stop generation).
- **MUST:** The UI MUST handle partial vs final states explicitly (e.g., render a “draft/streaming” indicator until `final`).
- **SHOULD:** Prefer `delta.mode = append` for text streaming. Use `replace` sparingly and only when the UI Spec explicitly calls it out (to avoid jitter and complex diff logic).

#### 6.7.3 Repair / recovery loops

For AI actions with meaningful failure recovery (rate limits, tool failures, invalid inputs, safety blocks):

- **MUST:** Map backend error codes to user-facing recovery actions (retry, edit inputs, switch mode, contact support) using stable error identifiers (see §4.4.1/§4.4.2).
- **SHOULD:** Provide a “repair” UX when the system can suggest a minimal fix (e.g., missing permission, malformed document) rather than forcing users to start over.

#### 6.7.4 Optimistic updates

For low-risk, easily reversible actions (rename a chat, add a tag, reorder a list):

- **SHOULD:** The UI SHOULD apply the change optimistically and roll back on error.
- **MUST (if optimistic UI is used):** The UI MUST implement rollback correctly and surface user-safe error messaging.
- **MUST:** The backend MUST support idempotency (and stable error codes) so retries do not create duplicates.

#### 6.7.5 Citations and references (high-trust RAG UI)

If the product renders citations/references:

- **MUST:** The system MUST use the structured citation contract (AnnotatedContent/CitationSet, §4.4.9), including an explicit integrity signal (`integrity.status`).
- **MUST:** If the UI offers citation interactions, those interactions MUST be specified (e.g., hover preview, side panel or new tab) and MUST be accessible (keyboard + screen readers). Static footnotes require no interaction design.
- **SHOULD:** When citations are missing or invalid, the UI SHOULD indicate unavailable sources. §4.4.9 requires consumers to keep the text readable and the UI usable.

### 6.8 High-fidelity visual interaction (HFVI) extension (canvas/WebGL/game surfaces)

This section is normative when the Master Doc declares `interactionProfile = hfvi_canvas_webgl_game`.

HFVI systems (games, drawing tools, Konva/Pixi/WebGL canvases) have a dominant failure mode: the most important requirements are spatial and temporal (geometry, hit areas, motion curves, z-order, camera transforms). Pure prose is often ambiguous; without explicit technical anchors and fixtures, AI-generated UI code frequently drifts.

HFVI requirements extend (not replace) Appendix D (UI Spec Appendix). Projects MUST continue to maintain Appendix D for screen/workflow traceability. HFVI adds an additional, contract-like appendix for interaction surfaces and entities.

#### 6.8.1 Interaction profile declaration

- MUST: Declare `interactionProfile = hfvi_canvas_webgl_game` in the Master Doc when the product contains high-fidelity canvas/WebGL interaction surfaces.
- SHOULD: Identify the concrete rendering engine(s) and libraries used per surface (e.g., Konva.js, PixiJS, Three.js, Unity WebGL).

#### 6.8.2 Visual Interaction Spec Appendix (VIS)

- MUST: Additionally maintain Appendix K (VIS - Visual Interaction Spec Appendix) for each HFVI surface.
- MUST: Appendix D MUST reference the relevant VIS Scene IDs for any screen that includes an HFVI surface.

Minimum VIS coverage (per Appendix K):

- coordinate system and transforms (DPR, scaling, camera)
- layer/z-order rules
- input model (mouse/touch/keyboard/gamepad mapping)
- visual aggregates and invariants
- visual component spec table with technical props/config anchors
- motion tokens referenced (no magic motion)
- debug overlay contract
- verification mapping to replay cassettes and visual baselines

#### 6.8.3 Technical anchors and ubiquitous language

- MUST: HFVI specs MUST include library-level technical anchors (e.g., Konva `Stage/Layer/Group`, `hitStrokeWidth`, `dragBoundFunc`, CSS `cubic-bezier`, etc.) instead of relying on aesthetic prose.
- SHOULD: Add HFVI terms to the project glossary so prompts, specs, and code share the same ubiquitous language.

#### 6.8.4 Motion tokens (no magic motion)

- MUST: HFVI interactions MUST NOT hardcode motion parameters (durations, easings, spring constants) outside token sources.
- MUST: HFVI motion MUST be expressed via motion tokens (see §4.5.1) and referenced by stable IDs (e.g., `MOT-SNAP`, `MOT-REJECT`).
- MAY (L0 only, bounded): Prototypes MAY use magic motion values only inside an explicitly bounded prototype namespace with owner + expiry.

#### 6.8.5 Debug overlay and invariants

- MUST: HFVI components MUST implement a debug overlay mode (Appendix K) that can render hit areas, bounding boxes, anchor points, and key vectors.
- SHOULD: HFVI visual aggregates SHOULD define explicit invariants (spatial relationships); composite HFVI entities as defined in Appendix K.4 MUST define them. Aggregates SHOULD validate them in debug mode (fail fast with actionable errors); the runtime-check recommendation is distinct from the composite entity's required specification.

#### 6.8.6 Verification gates: replay + visual regression

HFVI correctness is often best verified via a combination of input replay and visual baseline comparison.

- MUST: Frontend repos that ship HFVI surfaces MUST provide a visual verification gate (e.g., `verify --visual`).
- MUST: The visual gate MUST run deterministic input replay (cassette-based) for critical interactions and capture screenshot baselines for key frames.
- SHOULD: Prefer invariant assertions (Appendix K invariants + debug checks) in addition to screenshot diffs to reduce brittleness.
- SHOULD: Keep PR gates review-loop fast: run a minimal cassette set in `verify` and run broader visual suites in `verify --full` (or nightly) per §10.3.

#### 6.8.7 AI task decomposition for HFVI

In addition to the standard AI task template (§11.1), HFVI tasks MUST:

- reference the relevant Appendix K entries (Scene/VC IDs),
- specify the technical anchors to be used (props/config),
- specify the replay cassette(s) to update or add,
- specify the visual baseline update policy.

Recommended sequence (schema/props first):

- MUST: Require "schema/props first" generation: the agent produces the HFVI component props/anchors as types or JSON config (from Appendix K) before generating implementation code.
- SHOULD: Implement rendering as pure constructors first; bind interactions/events second; add replay fixtures third.

## 7. SDMM Algorithm Track (pipelines, libraries, services)

This track applies to algorithm/pipeline code (LLM pipelines, ranking, extraction, evaluation harnesses). The dominant risks here are: **non-determinism**, **hidden side effects**, and **contract drift**.

### 7.1 Recommended module layout

A scalable algorithm SDMM layout:

- `algo/contracts/` - contract bindings and schema adapters (imports nothing)
- `algo/core/` - deterministic business logic and pure transforms
- `algo/prompts/` - prompt templates and prompt policies (no I/O)
- `algo/tools/` - tool interfaces and tool policies (no I/O)
- `algo/adapters/` - I/O implementations (LLM clients, DB clients, HTTP, files)
- `algo/pipelines/` - pipeline assembly and orchestration (composition root per pipeline)
- `algo/evals/` - evaluation runners and scoring
- `algo/integration/` - system wiring, CLI entrypoints, server endpoints

### 7.2 Dependency graph (normative)

Algorithm projects are best represented as a **DAG**, not a strict stack. The minimum constraints:

- `contracts` and `core` are **base layers**.
- `pipelines` and `integration` are **top layers**.
- `prompts` and `tools` are **parallel siblings** that pipelines can consume.

Practical rule set:

```
integration -> evals -> pipelines
pipelines -> adapters
pipelines -> prompts
pipelines -> tools
adapters -> core
prompts -> core
tools -> core
core -> contracts
contracts -> (imports nothing)

Forbidden:
adapters -> prompts
adapters -> tools
core -> adapters|pipelines|integration|evals
prompts -> adapters|pipelines|integration|evals
tools -> adapters|pipelines|integration|evals
```

Enforce with tooling (Appendix A). Do not rely on reviewer memory.

### 7.3 Determinism & replay tiers (required)

Each pipeline MUST declare a determinism tier in its Master Doc and record it in the RunManifest (`determinism.tier`, §4.4.4).

These tiers are intentionally simple and map to serialized values `tier0`, `tier1`, `tier2`:

- **Tier 0 (replay via cassettes):** non-deterministic or externalized behavior (live LLMs, live tools, live networks). CI reproducibility is achieved by recording inputs/outputs (“cassettes”, tool transcripts, snapshot IDs) so verification can run offline.
- **Tier 1 (stable given pinned dependencies):** repeatable given pinned model/tool versions and pinned datasets; outputs are stable enough for gating but not necessarily bitwise identical.
- **Tier 2 (bitwise / fully deterministic):** identical outputs across runs; prohibits uncontrolled randomness, concurrency races, and hardware-sensitive operations (rare in LLM-heavy pipelines).

Rules:

- **MUST:** For Tier 0/Tier 1 pipelines, the RunManifest MUST record the configuration and relevant dependency pins (see §4.4.4).
- **MUST:** Tier 0/Tier 1 pipelines MUST have a replay harness and golden fixtures that run in CI (see Appendix F.6). How often they block merges is a cost decision governed by the project profile (§2.3) and the CI tiering policy (§10.3).
- **SHOULD:** Prefer invariant-based assertions over brittle full-string equality (e.g., schema validity, citation integrity status, presence of required fields, bounded score thresholds).
- **SHOULD:** Keep cassettes small and stable by recording **tool outputs / retrieved documents / structured intermediate states**, not raw LLM token streams, unless tokens are the product output.
- **SHOULD:** Prefer moving pipelines upward (Tier 0 → Tier 1 → Tier 2) over time as the product stabilizes.

### 7.4 Side effects and `sideEffectsMode` (required)

All algorithm execution MUST accept `sideEffectsMode` (see §4.4.4 and §4.4.6):

- `dryRun`: no external writes; safe for validation and replay.
- `sandbox`: writes allowed only to sandbox namespaces/resources.
- `live`: production writes allowed.

Rules:

- **MUST:** Any adapter that can write externally MUST check `sideEffectsMode` before writing.
- **MUST:** In `dryRun`, adapters MUST be read-only or use fakes/cassettes.
- **MUST:** The orchestrator MUST pass `sideEffectsMode` through (JobEnvelope → pipeline execution).

### 7.5 Budgets (required)

Budgets prevent runaway cost and make failures explainable. Budgets are recorded in:

- RunManifest (`budget.allocated`, `budget.consumed`, `budget.remaining`)
- PipelineResult (`budget`)
- JobEnvelope (`runs[].result.budget`)

Rules:

- **MUST:** Each pipeline defines a budget policy (tokens, timeMs, externalCalls, bytes, etc.).
- **MUST:** Budgets are enforced at runtime, not just measured.
- **MUST:** If a budget limit affects execution, the result MUST include (a) a stable `budget.termination.code` when the run terminates due to a hard budget (e.g., `tokens_exhausted`, `time_exhausted`, `external_calls_exhausted`, `cancelled`) and (b) diagnostics codes (e.g., `budget.exhausted`, `budget.exceeded`).

Use the canonical Budget shape in §4.4.3. Do not invent alternative budget schemas in module docs.

### 7.6 Run manifests, pipeline results, and explainability (required)

- **MUST:** Every run produces a RunManifest (see §4.4.4) and a PipelineResult (see §4.4.5).
- **MUST:** The PipelineResult MUST carry a `manifestRef` pointer to the exact RunManifest used.
- **MUST:** The orchestrator MUST wrap the PipelineResult without lossy translation (JobEnvelope, §4.4.6).
- **SHOULD:** Stage summaries are included for multi-stage pipelines.

### 7.7 Evaluations and gating (required for material changes)

- **MUST:** Material algorithm changes are gated by evaluations.
- **MUST:** Datasets are pinned via DatasetManifest (§4.4.7).
- **MUST:** Evaluation outputs are summarized via EvalReport (§4.4.8) and stored as artifacts.

Recommended practice:

- A small **CI eval split** for fast gates (minutes).
- A larger offline eval split for releases (hours), run on schedule or prior to deployment.

### 7.8 Algorithm testing gates (minimum)

Each algorithm repo MUST provide:

- Boundary checks (graph enforcement).
- Unit tests for core deterministic transforms.
- Deterministic CI eval suite (pinned dataset split).
- Replay verification for Tier 0/Tier 1 pipelines (cassette replays for Tier 0; pinned snapshot/fixture replays for Tier 1).

Cost-control note:

- **SHOULD:** If replay suites are slow, run them in a `verify --full` tier (nightly/pre-release) while keeping at least a minimal offline replay smoke in the default `verify` for critical paths.

### 7.9 Refactoring & migration patterns

Large algorithm refactors MUST use safe migration patterns:

- branch-by-abstraction,
- parallel run/shadow mode,
- expand/contract contracts,
- golden fixtures and replay harnesses.

See Appendix F for the detailed playbook.

## 8. Backend / Orchestrator Engineering (AI Product Engineering Principles)

Key requirements (summary):

- Backend owns **job orchestration** for long-running AI work (queueing, retries, cancellation, idempotency).
- Backend owns **canonical validation** and **canonical error mapping** at the system boundary.
- Algorithm services MUST return **PipelineResult** and a pointer to **RunManifest**.
- Orchestrator wraps results into **JobEnvelope** without lossy translation.

For full detail, see **Appendix G (AI Product Engineering Principles Addendum)**.

## 9. Project documentation requirements (Master Doc + doc families + UI Spec)

### 9.1 Project Master Doc (required)

Every project MUST maintain a canonical Master Doc that is versioned with code and reviewed like code (Docs as Software). The Master Doc MUST:

- include an explicit **Doc readiness gate** in its `Document Control` section (or an extension-mapped equivalent subsection) so tooling and reviewers know what blocks the doc from becoming canonical,
- declare the project’s **conformance profile** (`L0|L1|L2`, §2.3) explicitly,
- declare the project’s **interaction profile** (`standard_ui|headless|hfvi_canvas_webgl_game`, §2.4) explicitly,
- declare `Doc family role = canonical_entrypoint` explicitly,
- declare document status using the normative enum from `standard_manifest.json`,
- declare the governing standard reference used by the project,
- define product scope and constraints,
- define system topology (monorepo vs multi-repo) and the contract hub location,
- enumerate contract surfaces and owners (APIs, events, persisted artifacts),
- include a **Contract Inventory Index** (schema IDs + owners + compatibility windows),
- include a **Traceability Index** that maps:
  - requirements → contracts → tests/gates,
  - UI workflows → routes/jobs → run/pipeline artifacts,
- define verification gates and exact `verify` commands (per repo and system-level),
- include an execution plan (tasks with acceptance criteria and test evidence).

For machine-readable checks, the Master Doc required-section model SHOULD explicitly cover at least `Document Control`, `Contracts`, `Contract Inventory Index`, `Traceability Index`, and `AI Execution Plan`, and the required-subsection model SHOULD explicitly cover `Document Control -> Doc readiness gate`, so tools do not mistake a broad top-level `Contracts` heading for full doc completeness.

Doc update policy (to control cost and avoid “checkbox docs”):

- **MUST:** If a change modifies requirements, workflows, contract surfaces, budgets, determinism tiering, security posture, or verification gates, the same PR MUST update the Master Doc (or include a documented waiver with owner + expiry).
- **MAY:** Pure refactors that do not change behavior/contracts/workflows MAY omit Master Doc edits.
- **SHOULD:** For L0 projects, the Master Doc SHOULD remain short and focus on critical flows and risks; expand as the product stabilizes.

### 9.2 Doc-family governance and subordinate docs (required)

Real repos rarely stop at a single Master Doc. Typical doc families include PRDs, UI specs, package/module docs, runbooks, deployment docs, context packs, and support notes. These subordinate docs MUST be governed consistently enough that tooling and reviewers can trust them.

The same metadata discipline also applies to **release-companion docs bundled with the standard itself**; those are classified in the release manifest as `normative_addendum` rather than being treated as out-of-band Markdown.

For the Master Doc set, see §4.1 of the governance addendum (`DAS_GOVERNANCE_COLLABORATION.md`) for the additional `Doc Title` rule. The minimum rules below apply to all governed subordinate documents.

- **MUST:** Every subordinate doc that is part of the governed doc set MUST have a small **Document Control** header including, at minimum:
  - `Doc ID`,
  - `Owner`,
  - `Status`,
  - `Governing standard`,
  - `Last updated`,
  - `Scope` (what the doc covers / does not cover).
- **MUST:** `Owner` is the canonical minimum metadata key for machine checks. Repos MAY supplement this required field with `Owners` or RACI details.
- **MUST:** Subordinate docs that define executable or reviewable behavior (PRD, UI Spec, module MASTER_DOC, Headless Surface Note, deployment/runbook docs used for release decisions) MUST point back to the canonical Master Doc.
- **MUST:** Subordinate docs MUST use the normative status enum from `standard_manifest.json`.
- **MUST:** If a subordinate doc is intentionally `N/A`, it MUST say **why** it is not applicable and where the governing truth lives instead.
- **SHOULD:** Subordinate docs SHOULD be structurally minimal when possible; small docs with valid metadata are better than large docs that rot.
- **SHOULD:** Teams SHOULD use Appendix M for doc-family matrices and minimal subordinate-doc templates instead of inventing repo-local conventions from scratch.
- **MUST:** Official templates shipped with this standard MUST themselves satisfy the metadata and section rules of the doc types they are meant to instantiate; otherwise the standard would emit non-compliant scaffolds.

Recommended minimum by doc type:

| Doc type | Must declare status | Must declare governing standard | Must link to Master Doc | Special rule |
| --- | --- | --- | --- | --- |
| Master Doc | Yes | Yes | N/A | Canonical entrypoint |
| PRD | Yes | Yes | Yes | Requirements-only docs still need scope + owner |
| UI Spec | Yes | Yes | Yes | Use Appendix D unless `headless` |
| Headless Surface Note | Yes | Yes | Yes | Required for `interactionProfile = headless`. See §9.3 for accepted equivalents. |
| Package / module MASTER_DOC | Yes | Yes | Yes | Required whenever a condition in §9.4 applies |
| Runbook | Yes | Yes | Yes | Must declare operational owner |
| Deployment doc used for release | Yes | Yes | Yes | Must declare rollout / rollback ownership and environment scope |
| Context Pack | Yes | Yes | Yes | May be short, but must stay current |
| Support note / incident-support doc | Yes | Yes | Yes | Must declare audience, evidence scope, and redaction/export behavior |
| Normative addendum / release companion doc | Yes | Yes | Links to parent standard | Use governed metadata even when shipped with the standard release itself |

### 9.3 UI Spec Appendix (required for UI products, explicitly handled for headless)

If the project has a user-facing UI (web/mobile/admin), it MUST maintain a UI Spec Appendix (Appendix D) that defines:

- stable Screen IDs and Route IDs where routing exists (every screen needs a Screen ID),
- explicit `Loading/Empty/Ready/Error/Permission` states, plus AI-specific `Thinking/Streaming/Repair` states when applicable (see §6.7),
- workflow-to-screen-to-contract traceability,
- stable test selectors for critical interactions,
- AI interaction mode per screen (`static`, `streaming` or `async_job`) and the referenced contracts when applicable (citations §4.4.9, streaming §4.4.10). For a synchronous AI response returned in one piece, use `static`, identify the AI action in Notes and specify the applicable AI states (§6.7).
- design system contract references (tokens/components) for shared UI surfaces (see §4.5).

Headless exception:

- **MUST:** If the project declares `interactionProfile = headless`, it MAY omit a screen-based UI Spec, but it MUST provide a Headless Surface Note (Appendix M) or an extension-declared equivalent that maps back to core doc type `headless_surface_note` for machine checks.
- **MAY:** A thin `UI_SPEC = N/A` pointer doc MAY exist for navigation or legacy compatibility, but it MUST point to the governing Headless Surface Note (or extension-mapped equivalent) and MUST NOT be treated as the substantive headless interaction spec.
- **MUST NOT:** Headless projects MUST NOT silently skip UI-spec governance; they still need an explicit doc-family member covering operator and machine-facing interaction surfaces.

Design review (recommended):

- Use **Appendix H - UI Design Review Checklist** as the cross-functional UI review checklist (Design + PM + Eng).
- Items marked **automatable** SHOULD be enforced in the frontend `verify` gate; other items must be reviewed by a human (LLM assistance is optional, not authoritative).

### 9.4 Package / library / worker / infra module docs model

Monorepos and hybrid repos often contain more than deployable apps: packages, SDKs, workers, shared generators, policy packs, and infra modules. The standard MUST say when these modules need docs and when they need determinism metadata.

Rules:

- **MUST:** A package/library/module MUST have its own module-level MASTER_DOC (or an equivalent doc-family member) if it is:
  - published outside its local module boundary,
  - shared across repos or teams,
  - consumed by code generation or verify gates,
  - responsible for persisted artifacts, contracts, policy packs, or runtime-critical behavior.
- **MUST:** Module docs MUST declare a `Module kind` using the normative machine-readable enum (`package|library|worker|service|infra_module|tooling_module|generator|policy_pack|other`).
- **MUST:** Module docs MUST declare `Doc family role = module_doc` explicitly.
- **MUST:** A worker or service module doc MUST declare an explicit `Interaction profile`.
- **MUST:** For a worker or service without its own primary end-user UI, the module doc MUST use `headless` unless the module participates in a product UI and adopts that product’s applicable profile. In either case the doc MUST describe its operator/API/job/runtime surfaces.
- **MAY:** A worker or service that participates in a product UI MAY use the corresponding `standard_ui` or `hfvi_canvas_webgl_game` profile.
- **MUST NOT:** Pure package/library/tooling modules MUST NOT be forced to invent a fake interaction profile; if interaction profile is not applicable, the doc MUST say so explicitly outside the project-level interaction-profile enum.
- **MUST:** Module docs MUST declare whether determinism is applicable.
- **MUST:** A `Determinism` section is required when the module contains:
  - algorithmic logic,
  - generators,
  - validators,
  - scoring/eval logic,
  - replay or fixture-based checks,
  - or any logic whose outputs are used as release/verify evidence.
- **MAY:** Pure static asset packages, style/token packages, or trivial type-only packages MAY declare `Determinism: not_applicable`, but they MUST provide a one-line reason.
- **MUST NOT:** Repos MUST NOT place packages into a “half-governed” state where package docs are metadata-checked but structurally exempt from the rules they are expected to satisfy.
- **SHOULD:** Appendix M SHOULD be used for the minimal package/library/worker template and the determinism applicability table.

### 9.5 Traceability automation (strongly recommended)

Manual traceability tables rot quickly unless the maintenance cost is near-zero. Projects SHOULD automate where feasible:

- Generate Traceability Index tables from code metadata (e.g., test names containing `FR-###`, Storybook stories containing `UI-###`, contract schemas containing `SCHEMA-###`).
- Provide a `scripts/traceability` (or equivalent) that fails CI when referenced IDs are missing or orphaned.

If a project does not automate traceability:

- **MUST:** Keep the Traceability Index minimal and focused on critical workflows and externally observed/persisted surfaces.
- **MUST:** Assign an owner for the Traceability Index and review it at least once per release milestone.

### 9.6 Master Doc modularization and Context Packs (token-cost control)

Long, monolithic documents are expensive for both humans and LLMs. This standard explicitly supports **doc sets** (§2.2) so teams can keep a small canonical index while moving detail into scoped sub-docs.

Rules:

- **MUST:** Each project MUST have exactly **one canonical Master Doc entrypoint** (an index document).
- **MAY:** The Master Doc entrypoint MAY delegate detail to linked sub-docs (architecture, API registry, deployment, UI spec, etc.).
- **MUST:** Delegation MUST NOT create a “link farm.” The Master Doc entrypoint MUST still contain, at minimum:
  - conformance profile + interaction profile declarations,
  - a topology summary and contract hub location,
  - the Contract Inventory Index (or a single authoritative link to it),
  - the Traceability Index (or a single authoritative link to it),
  - canonical `verify` commands (per repo + system),
  - an execution plan (task list + acceptance criteria).
- **SHOULD:** The **Document Control** header SHOULD be concise. Governed sub-documents require all fields listed in §9.2, even when versioned with the repository.
- **SHOULD:** Teams SHOULD keep any single doc under a practical model context budget. As a rule of thumb, **SHOULD** keep per-doc size under ~10–20k tokens; if it grows beyond that, split by **stable boundaries** (repo/module, workflow, or contract surface).

**Context Pack pattern (recommended; high leverage):**

- **SHOULD:** Provide a `docs/context-pack.md` (or `AI_README.md`) kept intentionally small (often 2–6k tokens) containing:
  - glossary + key invariants,
  - system diagram + critical workflows,
  - contract inventory summary (IDs + links),
  - exact `verify` commands,
  - current task board / next actions,
  - “how to run locally” in one screen.
- **MUST (L2):** The Context Pack MUST be kept current (updated in the same PR when changing workflows/contracts/gates), because it becomes a control surface for multi-team execution.

Automation (strongly recommended):

- **SHOULD:** `verify` SHOULD include a docs check that fails on:
  - broken relative links,
  - missing required Document Control fields,
  - duplicate IDs (Route IDs, Screen IDs, Contract IDs) referenced from docs.

### 9.7 Doc drift and inconsistency handling (code ↔ Master Doc)

Even with Docs-as-Software discipline, teams will sometimes discover mismatches between **current code behavior** and the **Master Doc** (or other docs). This is “doc drift” (§2.2).

Rules:

- **MUST:** When drift is discovered, the discoverer MUST record it immediately as one of:
  - a PR note (if discovered during implementation), or
  - a tracked issue labeled `doc-drift` (if discovered outside an active PR).
- **MUST:** The team MUST resolve drift by choosing **exactly one** of the following outcomes and documenting the decision (ADR or a short “Drift Decision Record” section in the PR):
  1. **Doc is wrong / outdated** → update the docs (Master Doc / UI Spec / addenda) to match intended and shipped behavior.
  2. **Code is wrong** → change code (or revert) to match the documented intent.
  3. **Intent changed** → write an ADR, then update both docs and code to the new intent with an explicit compatibility/migration plan if any contract surfaces are impacted.
- **MUST:** If drift impacts an **externally observed or persisted surface** (APIs, events, stored artifacts, identifiers), the fix MUST include:
  - an explicit compatibility plan (expand/dual-support/contract),
  - updated fixtures for both old and new shapes during the window,
  - updated verification gates that reproduce the drift class.
- **MUST:** If drift is not fixed in the same PR, a waiver MAY be used, but it MUST include an owner, scope, and an expiry (date or release milestone).

Drift-prevention controls (recommended):

- **SHOULD:** Mechanically generate or validate API inventories (router → registry) to avoid “docs say X, code does Y.”
- **SHOULD:** Treat contract fixtures + contract tests as the primary executable source of truth for cross-boundary behavior.
- **MUST (L2):** L2 projects MUST have at least one automated drift check (API registry diff, schema/fixture validation, or traceability script) that runs in CI.

### 9.8 Multi-party / multi-company documentation governance (humans + tools)

Large programs often require multiple teams or companies to co-author the Master Doc set. The goal is to keep a single canonical intent while allowing parallel work.

Minimum governance rules:

- **MUST:** Every doc in the Master Doc set MUST have an explicit **Owner** (individual or team) and a review rule (e.g., `CODEOWNERS`) that can enforce approvals.
- **MUST:** Cross-boundary sections (contracts, identifiers, deploy rules, security posture) MUST have a single **decision owner** accountable for final arbitration.
- **MUST:** Changes MUST flow through version control via PRs. “Out-of-band” edits (shared docs not tied to code) MUST be reconciled back into the repo promptly or treated as non-canonical.
- **SHOULD:** For multi-company programs, teams SHOULD adopt a lightweight RFC process for contentious or high-impact changes (topology, contract evolution rules, security posture, environment strategy).
- **MUST:** Disputes MUST be resolved by an explicit decision record (ADR/RFC outcome) so future contributors don’t re-litigate history.

For a concrete playbook (roles, approval matrix, RFC templates, and dispute resolution), see **DAS Governance & Collaboration Addendum**: `DAS_GOVERNANCE_COLLABORATION.md`.

## 10. Verification and CI gates (minimum)

### 10.1 One canonical `verify` per repo

Each repo MUST provide a single canonical entrypoint:

- `./scripts/verify` (or equivalent) is the canonical local and CI gate.
- It MUST be deterministic, and MUST fail fast on boundary / contract violations before running expensive suites.

To control cost while keeping discipline, `verify` MUST support **two standard modes**:

1. **Fast mode (review-loop gate)**  
   The default `./scripts/verify` behavior MUST correspond to “fast mode”.
   - It SHOULD complete in **< 5 minutes** on a standard developer machine for typical PRs.
   - It MUST include: formatting/lint/type checks, boundary checks, contract validation (changed surfaces), document metadata gates, and a minimal smoke test set.
   - It MUST NOT require external, non-hermetic dependencies unless explicitly documented and stubbed.

2. **Full mode (coverage gate)**  
   Repos MUST provide a full gate that can be scheduled nightly and/or pre-release; a small repo MAY use the same implementation and selected checks for both modes:
   - Canonical invocation: `./scripts/verify --full` (or `./scripts/verify-full`).
   - It MAY include slow suites (full E2E, visual regression, long evals), and it MAY take hours.

Interface rules:

- `./scripts/verify` MAY accept flags (e.g., `--full`, `--ci`), but the default behavior MUST be well-defined and documented in the Master Doc.
- Repos SHOULD provide convenience wrappers `./scripts/verify-fast` and `./scripts/verify-full` (or make targets) to reduce ambiguity, while keeping `./scripts/verify` as the canonical entrypoint.
- `verify` output MUST print: mode, git SHA/build ID, pinned tool versions, and the `standardManifestVersion` used by the repo.

### 10.2 Minimum per-repo gates

- `contracts`: schema validation + fixture validation + compatibility checks for changed contracts.
- `algo`: boundary checks + unit tests + deterministic CI eval suite + replay (offline) where applicable.
- `backend`: unit + integration + contract tests + idempotency/retry tests for job flows.
- `frontend`: boundary checks + unit + minimal E2E smoke for critical flows.
- `integration`: end-to-end smoke + compatibility runner (old/new fixtures) + system verify.
- `docs/meta` (whenever a repo carries a governed doc set): status enum validation, governing-standard presence/correctness, required-section checks for canonical docs, and placeholder-residue checks.

### 10.3 Gate cadence taxonomy (required)

Each governed gate SHOULD declare exactly one **gate cadence** from the machine-readable standard manifest. Each gate entry records its own cadence (§10.3.1). A report may combine entries with different cadences.

- `pr_blocking`
- `merge_to_main`
- `nightly`
- `pre_release`
- `adoption_migration`

Cadence semantics:

1. **PR blocking**
   - **MUST:** Catch explicit correctness failures that should never merge.
   - Typical examples: placeholder residue, invalid status enum, missing governing standard, contract validation for changed surfaces, fail-open workflow lint, tooling-lock validation.

2. **Merge to main / post-merge**
   - **SHOULD:** Run aggregate audits that may be too wide for every PR but still need continuous enforcement.
   - Typical examples: inventory sync reports, package-doc completeness audits, route/build/release drift summaries.

3. **Nightly**
   - **SHOULD:** Run slow, deep, or trend-oriented checks.
   - Typical examples: full trace graph builds, deep contract completeness audits, full AI eval suites, broken-link scans, regression dashboards.

4. **Pre-release**
   - **MUST:** Validate release-surface parity and closure before promotion.
   - Typical examples: Docker/build-context parity, release-lane status checks, full contract mirror sync, suite-level version closure, release pack verification.

5. **Adoption / migration**
   - **MAY:** Run only when onboarding legacy repos, upgrading the standard, slicing contracts, or migrating policy packs.
   - Typical examples: `adopt-existing-repo`, `repo-normalize`, `upgrade-standard`, `contract-slice`.

Rules:

- **MUST:** Repos MUST document which cadences they implement in the Master Doc, a repo-local verify registry, or an equivalent governed artifact.
- **MUST NOT:** Report-only or migration-only tools MUST NOT be presented as equivalent to PR-blocking conformance gates.
- **SHOULD:** Suites SHOULD aggregate cadence metadata from multiple repos rather than inferring it from CI job names.
- **SHOULD:** Machine-readable manifests SHOULD publish cadence and enforcement definitions, not only enum names, so dashboards and upgrade tools can explain gate intent without scraping Markdown.

### 10.3.1 Verify registry (required when a repo has multiple governed gates)

A repo with more than one governed gate, or with gates that differ by cadence, enforcement class, or artifact expectations, MUST publish a machine-readable **verify registry** validated against `verify_registry.schema.json`.

Each governed gate entry MUST declare, at minimum:

- `gateId`
- `kind`
- `cadence`
- `enforcementClass`
- `command`
- owner/maintainer information
- scope and, where applicable, expectations for touched surfaces
- whether `failureOnNoResults` is true
- and the expected artifact classes or refs when the gate is meant to produce governed output. `expectedArtifactCount` is a forecast. It does not identify which artifacts are mandatory for an action. Use the approved plan (§13.12) for that decision.

Rules:

- **SHOULD:** Suites and dashboards SHOULD read verify-registry metadata rather than inferring gate semantics from CI job names.
- **MUST:** A repo MUST NOT claim that a gate is governed if it is omitted from the verify registry while other governed gates are registry-backed.
- **SHOULD:** Repos SHOULD keep a committed `verify_registry.json` (or schema-equivalent serialization) alongside `scripts/verify` so review and automation consume the same truth.

### 10.3.2 Verify report (governed output)

Governed verify runs SHOULD emit a machine-readable **verify report** validated against `verify_report.schema.json`.

Rules:

- **MUST:** A governed verify report MUST record: mode, both the build reference (`buildRef`) and the repository commit (`repoSha`), `standardManifestVersion`, toolchain pins, start/end time, and per-gate outcomes.
- **MUST:** Expected-but-not-executed gates MUST be represented explicitly as `not_run` or `error`; they MUST NOT disappear from the report.
- **MUST:** When `failureOnNoResults = true` for a blocking or `source_of_truth` gate, “no result artifacts found” MUST produce an explicit failing outcome rather than a synthetic PASS summary.
- **MUST NOT:** A verify report MUST NOT summarize overall PASS when every expected gate is skipped / not-run, when an executed `blocking` gate returns `fail` or `error` (even if `expected=false`), or when required source-of-truth artifacts are missing. Check required artifacts by identity. An optional log cannot substitute for a required report.
- **SHOULD:** Verify reports SHOULD link to artifact refs (logs, packets, replay reports, screenshots, traces) rather than embedding large blobs inline.

### 10.4 Flakiness policy

- **MUST:** Tests that gate merges MUST be stable. Flaky tests MUST be quarantined with an owner and a plan (do not “retry forever”).
- **SHOULD:** Prefer deterministic substitutes (record/replay, contract fixtures, stubs) over live external dependencies in CI.
- **MUST:** Record an expected check that did not run as `not_run` or `error`. If a `blocking` or `source_of_truth` check ran with `failureOnNoResults=true` but produced no results, record `fail` or `error` (§10.3.2). Apply the approved plan (§13.12) to decide whether the action may proceed. Preserve the original outcome of independent observations.

### 10.5 Tooling reproducibility, enforcement classes, and source-of-truth rules

`verify` only provides durable guarantees if the toolchain is reproducible, the output semantics are explicit, and local mirrors of canonical artifacts remain traceable back to a released snapshot.

Rules:

- **MUST:** `verify` MUST be runnable in a hermetic environment (container or equivalent) that pins tool versions.
- **MUST:** The repo MUST define a **tooling lock** mechanism (e.g., `tooling.lock`, `tool-versions`, or an image digest) that can be used to reproduce the exact toolchain used by CI.
- **SHOULD:** When a repo uses a standalone `tooling.lock` manifest, that manifest SHOULD validate against `tooling_lock.schema.json` shipped with this release of the standard.
- **MUST NOT:** CI pipelines MUST NOT depend on floating tool tags (e.g., `latest`) for the `verify` environment.
- **MUST:** Each governed gate/check MUST declare an **enforcement class**:
  - `report_only`
  - `blocking`
  - `source_of_truth`
- **MUST:** Repos and suites MUST distinguish “metadata collection” from “enforcement”. A check that only reports state MUST NOT be counted as a passing enforcement gate unless it is explicitly classified as `blocking` or `source_of_truth`.
- **MUST:** If a repo keeps a local copy/mirror of the canonical standard, policy pack, or another governed artifact, that mirror MUST be declared as a **mirror** in tooling lock / release snapshot metadata, with a source-of-truth ref, mirror purpose, and `localModificationsAllowed=false` unless the divergence is governed as an explicit extension.
- **SHOULD:** `verify` SHOULD emit a machine-readable summary (`verify_report.json`) including: mode, toolchain pins, gate results, gate cadence, enforcement class, and links to key artifacts (logs, manifests, snapshots).
- **SHOULD (regulated / high-stakes):** verification tooling itself SHOULD have self-tests (pass-case + fail-case) to avoid “who validates the validator?” failures.

### 10.6 Suite lock (required when standard, factory, and verify runtime are split)

When the standard, suite orchestration, repo factory, verify runtime, policy packs, or control-plane-adjacent tooling live in separate repos/modules, a suite-level **lock artifact** is required in addition to repo-local tooling locks.

Rules:

- **MUST:** A suite that governs multiple separately versioned modules MUST maintain a machine-readable **suite lock** (`suite.lock` or equivalent) validated against `suite_lock.schema.json`.
- **MUST:** The suite lock MUST pin, at minimum:
  - the governed modules,
  - each module’s primary repo role,
  - locked refs,
  - override policy,
  - and the allowed local state model (`missing`, `present_locked_match`, `present_locked_mismatch`, `present_local_override`, `dirty`).
- **MUST:** Locked sync MUST be the default for release-critical/adoption-critical flows; suites MUST NOT use clone-tip / floating HEAD as their effective source of truth.
- **SHOULD:** Suites SHOULD publish a module-state report derived from the suite lock rather than inferring state ad hoc from git output.

### 10.7 Suite-level version closure (required when standard, factory, and verify runtime are split)

When the standard, repo factory, verify runtime, policy packs, and multi-repo orchestration live in separate repos/modules, local tooling locks are not enough. The system also needs a **suite-level version closure**.

Rules:

- **MUST:** If a governed workflow depends on separately versioned components such as:
  - the DAS standard,
  - a repo factory / scaffold layer,
  - a verify runtime,
  - policy packs,
  - or multi-repo orchestration tooling,
  then the suite MUST maintain a machine-readable **version closure manifest** validated against `suite_version_closure.schema.json`.
- **MUST:** The version closure manifest MUST pin, at minimum:
  - `standardVersion`,
  - `standardManifestVersion`,
  - `suiteVersion`,
  - `factoryVersion`,
  - `verifyRuntimeVersion`,
  - `policyPackVersion` (if applicable),
  - `generatorTemplateVersion` (if applicable),
  - `suiteLockRef`,
  - and the exact refs/digests used by CI/release-critical flows.
- **MUST NOT:** Release-critical tooling flows MUST NOT clone “latest tip” / unpinned HEAD as their effective source of truth.
- **MUST:** Closure manifests for governed release/adoption flows MUST use **structured pinned refs** (`kind`, `uri`, `pinType`, `pinValue`, and `floating=false`) so “no clone-tip / no floating tags” can be machine-checked. Governed schemas MUST NOT accept legacy bare string refs in place of structured refs.
- **MUST:** Machine-readable ref schemas MUST reject nonsensical `kind × pinType` pairs (for example `container_image + path`, `git + digest`) in governed closure/lock artifacts.
- **SHOULD:** Pre-release gates SHOULD validate suite lock + suite version closure before promotion.
- **SHOULD:** Adoption/migration tools SHOULD update the closure manifest as part of the same change rather than leaving it to a later manual step.

### 10.8 Standard release snapshots and local mirror provenance

Canonical standard releases MUST be consumable as immutable snapshots, not only as ad-hoc document drops.

Rules:

- **MUST:** A governed standard release bundle MUST ship a machine-readable `release_snapshot_manifest.json` validated against `release_snapshot_manifest.schema.json`.
- **MUST:** The release snapshot manifest MUST record: `standardVersion`, `standardManifestVersion`, snapshot kind, build ref, source repo ref, bundle digest, and per-artifact digests (or an equivalent immutable artifact inventory).
- **MUST:** Repo-local mirrors/copies of the standard, policy packs, or other governed release artifacts MUST reference the originating release snapshot via tooling-lock or equivalent pinned metadata.
- **MUST NOT:** Factories or product repos MUST NOT treat mutable, template-seeded local copies of the standard as canonical unless they are explicitly governed mirrors with snapshot provenance.
- **SHOULD:** Adoption and `standard-diff` tools SHOULD compare repo-local mirrors against the release snapshot manifest before mutation or upgrade.
- **SHOULD:** Appendix N and Appendix L be used together: Appendix N for placement/ownership, Appendix L for lock/report/snapshot mechanics.

See Appendix L plus the machine-readable schemas shipped with this version of the standard.

## 11. AI-assisted development workflow (minimum)


### 11.1 AI task template (MUST)

Each AI task or PR MUST state:

- **Scope**: which repo(s), which module(s), which contract surfaces.
- **Contract impact**: none/additive/behavioral/breaking. Include a compatibility plan if breaking. For behavioral changes, document and test the new behavior even when the schema is unchanged. Follow B.2 for Compatibility Mode.
- **Determinism & replay**: declared tier; whether replay is expected.
- **Budgets**: what budgets are enforced/changed.
- **Verification**: exact `verify` commands and expected outcomes.

### 11.2 Cross-repo sequencing

When contract changes are needed:

1. Draft the expanded contract and compatibility fixtures in the contract hub.
1. Verify that every affected reader accepts the new form. Deploy reader updates as needed. The server reads requests and the client reads responses.
1. Enable writers to send the new form only after readers are ready.
1. If both forms must coexist (§4.2.2, §5.4), support them throughout the agreed compatibility window.
1. If a legacy form exists, retire it only after its readers and writers have migrated.

This sequencing MUST be documented in the Master Doc and enforced via the integration harness.

## 12. DDD + BDD integration (domain + behavior as first-class artifacts)

This unified standard is **compatible with** and **strengthened by**:

- **DDD (Domain-Driven Design)**: clarifies domain ownership, boundaries, and invariants so modularity has *semantic* integrity (not just folder boundaries).
- **BDD (Behavior-Driven Development / Specification by Example)**: turns requirements and workflows into executable scenarios so verification is aligned to product intent.

The goal is not to “rename” this standard into DDD/BDD, but to make DDD/BDD **cheaper to practice** and **harder to drift** by connecting them to: contracts, fixtures, `verify` gates, and traceability.

### 12.1 Mapping: this standard ↔ DDD ↔ BDD

**Repo / SDMM module boundaries ↔ business and technical responsibilities (DDD)**

- A repo boundary or SDMM module boundary SHOULD have an explicit responsibility: a business module relates to its **bounded context**, owner, system of record and public contracts; a technical module states its technical purpose, public interfaces and dependencies without inventing business semantics.
- If a boundary exists *without* a business or technical rationale, it SHOULD be reconsidered and either:
  - merged into an appropriate existing boundary, or
  - justified by its actual responsibility and interfaces. One bounded context MAY span several modules; one repo MAY contain multiple contexts with the existing SDMM isolation, public-entry and data-ownership requirements intact.

**Canonical contracts ↔ ubiquitous language (DDD)**

- Contract identifiers, field names, and enums are part of the **ubiquitous language**.
- Once released, contract terminology MUST NOT “silently rename” concepts (renames are breaking semantics even if schema-compatible). Use explicit deprecations and compatibility windows.

**Master Doc acceptance criteria ↔ scenarios (BDD)**

- The Master Doc’s “Given/When/Then” acceptance criteria are the minimum BDD layer.
- For critical workflows, teams SHOULD promote acceptance criteria into **executable scenarios** that run in `verify` and in the integration harness.

### 12.2 DDD requirements (minimum practical bar)

Projects SHOULD apply DDD proportionally (DDD is not an excuse for ceremony). The minimum bar for non-trivial domains is:

1. **Ubiquitous language glossary**
  - The Master Doc SHOULD contain a glossary (or link to one) for domain terms that appear in:
    - UI labels and screen names,
    - API routes and schema fields,
    - job types and state machines,
    - analytics/telemetry events.
  - Terms that drive product meaning (e.g., status enums, reason codes, permission names) MUST be treated as **contracts**.

1. **Bounded context ownership**
  - Each bounded context MUST have an explicit owner (team/person) and an explicit **system of record**.
  - Data ownership MUST be enforced:
    - No “backdoor” writes to another context’s tables/collections.
    - Cross-context reads/writes MUST go through the owning context’s public API/event contracts.

1. **Explicit invariants and aggregate boundaries**
  - For each core entity, invariants MUST be stated (and tested) where the system of record enforces them.
  - Aggregate boundaries SHOULD be chosen to keep invariants enforceable without cross-context transactions.

1. **Context mapping for integrations**
  - For external/legacy systems, teams SHOULD use an **anti-corruption layer** (ACL) that translates into the ubiquitous language and shields the domain model from foreign semantics.
  - ACL translations MUST be deterministic and covered by fixtures.

### 12.3 DDD → contracts: commands, events, and state machines

Where the system uses commands/events (HTTP, queues, pub/sub, streams):

- Each **command** or **domain event** that crosses a boundary MUST be represented as a first-class contract surface:
  - schema,
  - semantics/invariants,
  - fixtures,
  - executable checks (schema validation + compat + contract tests).
- Domain events SHOULD be named in the ubiquitous language and MUST avoid leaking internal implementation details (e.g., database field names).
- State machines defined in the Master Doc (jobs/workflows) SHOULD align with:
  - contract envelopes (JobEnvelope/PipelineResult),
  - stable diagnostic codes,
  - and idempotency/cancellation rules in the backend orchestrator.

### 12.4 BDD requirements (minimum practical bar)

BDD is most valuable when it becomes **living documentation** backed by automation.

1. **Scenario naming and traceability**
  - Critical behaviors SHOULD be written as scenarios using `Given/When/Then`.
  - Scenarios MUST be traceable to:
    - workflows (`W#`) and functional requirements (`FR-###`),
    - the contract surfaces they exercise (schema IDs / route IDs / job types),
    - and the verification gate that runs them (`verify`, `smoke`, `compat`, `replay`, `eval`).

1. **Where scenarios live**
  - Repo-local scenarios SHOULD live near the boundary they test:
    - backend: API/job orchestration scenarios,
    - algo: pipeline scenarios (replay/eval),
    - frontend: workflow/UI scenarios (E2E smoke).
  - Cross-repo end-to-end scenarios MUST live in the **integration harness** so they can pin versions and run compat checks.

1. **Deterministic BDD for AI systems**
  - Tier 0/Tier 1 pipelines MUST have deterministic verification paths (replay harness + golden fixtures). BDD scenarios that cover these paths MUST run offline-by-default.
  - If a scenario depends on nondeterministic external services, it MUST be tagged and isolated from the default `verify` path, with an explicit, documented runner.

### 12.5 AI-assisted development: making DDD/BDD cheaper (but still correct)

AI assistance is helpful for producing drafts (glossaries, scenarios, fixtures, boilerplate tests), but it is not authoritative.

- Teams MAY use AI to draft:
  - glossary terms and entity/invariant tables,
  - scenario outlines and edge cases,
  - contract fixtures and negative cases,
  - step definitions and test scaffolding.
- However, the **owner** of the bounded context MUST review and accept:
  - semantic definitions,
  - invariants,
  - and any scenario that becomes a release gate.

### 12.6 Classes, inheritance, and “domain objects” (implementation guidance)

This standard is language-agnostic and does not mandate OOP. However, when modeling domains with classes:

- **Prefer composition over inheritance** for most production code. Deep inheritance trees amplify drift and make AI-assisted change riskier.
- If you use inheritance, it MUST represent a stable “is-a” relationship in the ubiquitous language (not a code reuse trick).
- Avoid shared base classes **across bounded contexts**. Sharing should happen via contracts and adapters, not via coupled class hierarchies.
- Domain model classes SHOULD be:
  - small and explicit,
  - invariant-bearing (validate on construction or on state transition),
  - and testable without infrastructure (no DB/network in constructors).
- Favor explicit “type” / “kind” enums over implicit behavior in subclasses when the behavior is primarily branching logic and when compatibility must be maintained.

# Appendices

Appendices include templates, enforcement tooling, checklists, and selected deep-dive references. The main body remains the authoritative standard; if an appendix conflicts with the main body, the main body wins.

## Appendix A - Boundary enforcement tooling (examples)

These examples are illustrative. Use equivalents appropriate for your language/toolchain. The objective is the same everywhere: **enforce the dependency graph mechanically** so architecture does not rely on memory or code review alone.

### A.1 Python: `import-linter` configuration (layers + forbidden edges)

Key semantic: a `layers` contract is interpreted **highest → lowest**. Higher layers MAY import lower layers; lower layers MUST NOT import higher layers.

Important nuance: real architectures often have **siblings** (e.g., `prompts/` and `tools/`) that should not depend on each other. A single linear `layers` list forces you to pick an ordering between siblings (which implies an allowed dependency). Prefer multiple `layers` contracts plus explicit `forbidden` edges to model a DAG without inventing fake hierarchy.

Example (`.importlinter`):

```
[importlinter]
root_package = algo

# Import Linter 2.5.2: unique INI section names and explicit contract types.
# Spine: integration depends on evals depends on pipelines depends on core/contracts.
[importlinter:contract:spine]
type = layers
name = spine layering
layers =
    algo.integration
    algo.evals
    algo.pipelines
    algo.core
    algo.contracts
# Pipelines may depend on adapters/prompts/tools (all are “siblings” beneath pipelines).
[importlinter:contract:pipelines-adapters]
type = layers
name = pipelines may depend on adapters
layers =
    algo.pipelines
    algo.adapters
    algo.core
    algo.contracts
[importlinter:contract:pipelines-prompts]
type = layers
name = pipelines may depend on prompts
layers =
    algo.pipelines
    algo.prompts
    algo.core
    algo.contracts
[importlinter:contract:pipelines-tools]
type = layers
name = pipelines may depend on tools
layers =
    algo.pipelines
    algo.tools
    algo.core
    algo.contracts
# Sibling isolation: siblings must not import each other.
[importlinter:contract:adapters-isolation]
type = forbidden
name = adapters must not import prompts or tools
source_modules =
    algo.adapters
forbidden_modules =
    algo.prompts
    algo.tools
[importlinter:contract:prompts-isolation]
type = forbidden
name = prompts must not import adapters or tools
source_modules =
    algo.prompts
forbidden_modules =
    algo.adapters
    algo.tools
[importlinter:contract:tools-isolation]
type = forbidden
name = tools must not import adapters or prompts
source_modules =
    algo.tools
forbidden_modules =
    algo.adapters
    algo.prompts
```

Operational notes:

- If `evals` legitimately needs adapters (online eval), model that explicitly (e.g., a separate `eval_online` package) rather than weakening core rules.
- If your graph cannot be expressed cleanly with one contract, add multiple contracts instead of relaxing the rules globally.

### A.2 TypeScript/JavaScript: package boundary linting

Recommended options:

- ESLint boundary plugins (workspace-aware), configured to forbid cross-scope deep imports.
- `dependency-cruiser` rules to enforce allowed import paths and prevent cycles.
- Monorepo tooling (e.g., Nx) module-boundary rules if applicable.

Minimum requirements:

- **No deep imports** across package boundaries.
- **Acyclic dependency graph** at the package level.
- Enforced “public entrypoint only” imports.

### A.3 “No deep imports” guard (minimal, language-agnostic)

Even without a sophisticated tool, you can catch most deep-import violations:

- Maintain an allowlist of package public entrypoints.
- Fail CI if any import path crosses a boundary without using the public entrypoint.

### A.4 Contract validation in CI

At minimum, the `contracts` repo SHOULD provide:

- schema validation (`jsonschema`, `openapi`, or equivalent),
- fixture validation (known-good and known-bad),
- compatibility checks (during the compatibility window, new readers MUST decode valid legacy fixtures. Check that negative fixtures fail as expected),
- versioning rules (no silent breaking changes to persisted artifacts).

## Appendix B - Checklists (copy/paste)

### B.1 “Split into a new repo?” checklist

Before creating a new repo boundary:

- [ ] Does this split reduce change scope and improve ownership, without forcing a new runtime service?
- [ ] Can you maintain a **contract hub** with schemas + fixtures + executable checks?
- [ ] Do you have an `integration` harness to run system-level `verify`?
- [ ] Is there a clear Compatibility Mode evolution plan for all surfaces that will cross the new boundary?
- [ ] Is there an explicit owner for the new repo and for each contract surface?

### B.2 Contract change checklist

For any change to a **Compatibility Mode** contract surface (cross-repo, runtime boundary, or persisted artifact):

- [ ] Decision owner approved; the contract surface is explicitly named and owned.
- [ ] Change classified: **additive**, **behavioral**, or **breaking**.
- [ ] For behavioral or breaking changes, define the compatibility window, applicable versioning rules, support for both forms during the window, rollout and cutover criteria.
- [ ] Fixtures updated (happy-path + representative failures).
- [ ] Producer enforcement tests updated (schema validation + encode/constraint checks).
- [ ] Consumer decode/compat tests updated (old fixtures still decodable during the window).
- [ ] Integration harness checks updated and passing (when downstream integrations exist).
- [ ] Versioning / stability tier / contract registry updated (if your standards use tiers).

### B.3 AI PR checklist

- [ ] Scope is small and stated (files/modules/repos).
- [ ] Boundary rules respected (no deep imports, no new cycles).
- [ ] Contract impact classified (none/additive/behavioral/breaking). Document and test behavioral changes. Include a plan for breaking changes and apply B.2 in Compatibility Mode.
- [ ] Determinism tier declared and tested.
- [ ] Enforce budgets and record them in each applicable artifact (RunManifest and PipelineResult).
- [ ] `verify` commands provided and executed.

### B.4 Release sequencing checklist (cross-repo)

- [ ] Prepare the contract draft and compatibility fixtures.
- [ ] Verify server readiness for new requests and client readiness for new responses (§11.2).
- [ ] Enable new writes only after the affected readers are ready.
- [ ] If both forms must coexist, support both throughout the compatibility window.
- [ ] If a legacy form exists, retire it after migration. Finalize the documentation.

---

## Appendix C–N (Externalized)

> The following appendices are intentionally **externalized into separate files** to keep `SPECIFICATION.md` shorter (LLM context window/token efficiency) and to reduce Markdown rendering drift in long documents.
> This section preserves the original appendix headings/anchors for backward compatibility.

Index:
- **Appendix C - Project Master Doc Template** → [`appendices/appendix-c-project-master-doc-template.md`](appendices/appendix-c-project-master-doc-template.md)
- **Appendix D - UI Spec Appendix Template** → [`appendices/appendix-d-ui-spec-appendix-template.md`](appendices/appendix-d-ui-spec-appendix-template.md)
- **Appendix E - Multi-Repo Contract-Driven Standard** → [`appendices/appendix-e-multi-repo-contract-driven-standard.md`](appendices/appendix-e-multi-repo-contract-driven-standard.md)
- **Appendix F - SDMM refactoring & migration playbook (safe change patterns)** → [`appendices/appendix-f-sdmm-refactoring-migration-playbook.md`](appendices/appendix-f-sdmm-refactoring-migration-playbook.md)
- **Appendix G - AI Product Engineering Principles Addendum** → [`appendices/appendix-g-ai-product-engineering-principles-addendum.md`](appendices/appendix-g-ai-product-engineering-principles-addendum.md)
- **Appendix H - UI Design Review Checklist** → [`appendices/appendix-h-ui-design-review-checklist.md`](appendices/appendix-h-ui-design-review-checklist.md)
- **Appendix I - DDD playbook for SDMM + contract-driven systems** → [`appendices/appendix-i-ddd-playbook.md`](appendices/appendix-i-ddd-playbook.md)
- **Appendix J - BDD scenarios + verification playbook** → [`appendices/appendix-j-bdd-scenarios-verification-playbook.md`](appendices/appendix-j-bdd-scenarios-verification-playbook.md)
- **Appendix K - High-Fidelity Visual Interaction (HFVI) Extension: Visual Interaction Spec Appendix (VIS) Template** → [`appendices/appendix-k-hfvi-vis-template.md`](appendices/appendix-k-hfvi-vis-template.md)
- **Appendix L - DAS Tooling Standard (Reproducible Verify + Version Closure)** → [`appendices/appendix-l-tooling-standard.md`](appendices/appendix-l-tooling-standard.md)
- **Appendix M - Doc-family governance and subordinate-doc templates** → [`appendices/appendix-m-doc-family-governance-and-module-doc-templates.md`](appendices/appendix-m-doc-family-governance-and-module-doc-templates.md)
- **Appendix N - Repo-role taxonomy, tool placement, and execution matrix** → [`appendices/appendix-n-repo-roles-tooling-placement-and-execution-matrix.md`](appendices/appendix-n-repo-roles-tooling-placement-and-execution-matrix.md)

## Appendix C - Project Master Doc Template

> **Moved out of the main spec.** See [`appendices/appendix-c-project-master-doc-template.md`](appendices/appendix-c-project-master-doc-template.md).
> 
> Rationale: keep the main standard within a smaller context window for LLMs, reduce token cost, and avoid long-document rendering/layout drift.

<a id="appendix-d-ui-spec-appendix-template-v1"></a>

## Appendix D - UI Spec Appendix Template

> **Moved out of the main spec.** See [`appendices/appendix-d-ui-spec-appendix-template.md`](appendices/appendix-d-ui-spec-appendix-template.md).
> 
> Rationale: keep the main standard within a smaller context window for LLMs, reduce token cost, and avoid long-document rendering/layout drift.

## Appendix E - Multi-Repo Contract-Driven Standard

> **Moved out of the main spec.** See [`appendices/appendix-e-multi-repo-contract-driven-standard.md`](appendices/appendix-e-multi-repo-contract-driven-standard.md).
> 
> Rationale: keep the main standard within a smaller context window for LLMs, reduce token cost, and avoid long-document rendering/layout drift.

## Appendix F - SDMM refactoring & migration playbook (safe change patterns)

> **Moved out of the main spec.** See [`appendices/appendix-f-sdmm-refactoring-migration-playbook.md`](appendices/appendix-f-sdmm-refactoring-migration-playbook.md).
> 
> Rationale: keep the main standard within a smaller context window for LLMs, reduce token cost, and avoid long-document rendering/layout drift.

## Appendix G - AI Product Engineering Principles Addendum

> **Moved out of the main spec.** See [`appendices/appendix-g-ai-product-engineering-principles-addendum.md`](appendices/appendix-g-ai-product-engineering-principles-addendum.md).
> 
> Rationale: keep the main standard within a smaller context window for LLMs, reduce token cost, and avoid long-document rendering/layout drift.

## Appendix H - UI Design Review Checklist

> **Moved out of the main spec.** See [`appendices/appendix-h-ui-design-review-checklist.md`](appendices/appendix-h-ui-design-review-checklist.md).
> 
> Rationale: keep the main standard within a smaller context window for LLMs, reduce token cost, and avoid long-document rendering/layout drift.

## Appendix I - DDD playbook for SDMM + contract-driven systems

> **Moved out of the main spec.** See [`appendices/appendix-i-ddd-playbook.md`](appendices/appendix-i-ddd-playbook.md).
> 
> Rationale: keep the main standard within a smaller context window for LLMs, reduce token cost, and avoid long-document rendering/layout drift.

## Appendix J - BDD scenarios + verification playbook

> **Moved out of the main spec.** See [`appendices/appendix-j-bdd-scenarios-verification-playbook.md`](appendices/appendix-j-bdd-scenarios-verification-playbook.md).
> 
> Rationale: keep the main standard within a smaller context window for LLMs, reduce token cost, and avoid long-document rendering/layout drift.

## Appendix K - High-Fidelity Visual Interaction (HFVI) Extension: Visual Interaction Spec Appendix (VIS) Template

> **Moved out of the main spec.** See [`appendices/appendix-k-hfvi-vis-template.md`](appendices/appendix-k-hfvi-vis-template.md).
> 
> Rationale: keep the main standard within a smaller context window for LLMs, reduce token cost, and avoid long-document rendering/layout drift.

## Appendix L - DAS Tooling Standard (Reproducible Verify + Version Closure)

> **Moved out of the main spec.** See [`appendices/appendix-l-tooling-standard.md`](appendices/appendix-l-tooling-standard.md).
> 
> Rationale: keep the main standard within a smaller context window for LLMs, reduce token cost, and make tooling-lock / version-closure guidance consumable by both humans and automation.

## Appendix M - Doc-family governance and subordinate-doc templates

> **Moved out of the main spec.** See [`appendices/appendix-m-doc-family-governance-and-module-doc-templates.md`](appendices/appendix-m-doc-family-governance-and-module-doc-templates.md).
> 
> Rationale: keep the main standard within a smaller context window for LLMs, reduce token cost, and make subordinate-doc / headless / package governance reusable across repos. The machine-readable template catalog in `template_catalog.json` maps core doc types to their shipped templates.

## Appendix N - Repo-role taxonomy, tool placement, and execution matrix

> **Moved out of the main spec.** See [`appendices/appendix-n-repo-roles-tooling-placement-and-execution-matrix.md`](appendices/appendix-n-repo-roles-tooling-placement-and-execution-matrix.md).
> 
> Rationale: keep the main standard within a smaller context window for LLMs, reduce token cost, and make repo-role / tool-placement / execution-lane rules reusable without hard-coding monorepo-specific tooling assumptions into every section of the core spec.

<!-- DAS-GENERATED-EDITION-1.5: tools/validate_modules.py -->

<a id="edition-1-5"></a>
## 13. Edition 1.5 normative additions

Generated from [Chapter 13](modules/edition-1.5.en.md) and [acceptance](modules/acceptance-1.5.en.md). Edit the corresponding modules together.

Effect: **normative**. Edition: `1.5.0-beta.2`. Lifecycle: **draft / unpublished content candidate**.

The [source module](modules/edition-1.5.md) is the sole authority for the requirements added in this edition. Chapter 13 of
[SPECIFICATION.md](SPECIFICATION.md#edition-1-5) presents this English text.
The pre-1.5 body and existing addenda remain normative. Old IDs and conditions
retain their meanings. The module catalog records assignments and dependencies.
The text defines the requirements. All requirements still apply to a draft.

This text is normative. MUST and MUST NOT express requirements and prohibitions. SHOULD expresses a recommendation.
MAY grants permission subject to the stated conditions. Mandatory results in normative tables also have MUST strength.
S01–S19 are stable navigation labels for the changes in this edition. Their count does not represent the number of leaf requirements.

Assess the readability of older formats, the obligations that follow from adopting this edition and current authority for protected actions separately. The content candidate MAY be read and
verified in isolation. Its VERSION, catalog, signatures or self-check results cannot enable tool capabilities that have yet to pass admission.
The final compatibility decision MUST address changes to public interfaces and to MUST requirements before release. Whether 1.5 qualifies as a compatible minor release remains open.

The following table defines the deliverables for this edition. S identifies normative sections of this file. O/C identify implementation responsibilities and impose no dependency on a particular product.
Other implementations MAY provide the same semantics and equivalent evidence. Adopters MUST NOT evade applicable requirements by omitting a named product.

| ID | Subject | Outcome the implementation MUST achieve | Implementation references |
|---|---|---|---|
| F01 | Standard Modules and applicability | Define the responsibilities of Core, Standard Modules, domain modules, guides and templates. Compute the Bundle from approved facts. Never automatically treat an unknown fact as evidence of inapplicability. | S01–S03, O01–O02, C01–C02 |
| F02 | Levels of specification and machine contracts | Classify existing canonical shapes. Preserve their effective semantics and the lossless mappings already permitted. Provide schemas, semantics, positive examples and counterexamples for exact interchange contracts. | S04, C03 |
| F03 | Contract gaps | Formally define the new streaming path contract. Handle unknown fields according to the trust boundary. Specify the scope and migration path for naming and digest rules. | S05–S08, C03 |
| F04 | Minimum zero-trust controls for Agents | Provide enforceable gates and rejection tests for all controls Z01–Z12 in this file. No Agent can reach a path that bypasses the gate. | S09–S13, O04–O10, C04–C09 |
| F05 | Change and completion governance | Distinguish task intent, revisions, attempts, completion cycles, candidates, verification and integration into the target. Keep append-only history. Ordinary operations cannot reopen a terminal state. | S14, O06–O08, C07 |
| F06 | HTTP contract governance | Identify the authority for each fact, coverage and identity for the governed HTTP surfaces that actually exist. Make the direction of generation reproducible. The same fact MUST NOT be written independently in two places. | S15, O11, C10 |
| F07 | UI delivery governance | For existing workflows affected by the change, verify outcomes, recovery behavior, design coverage and applicable accessibility requirements. | S16, O11, C11 |
| F08 | Evaluation and eligibility to make claims | Record data use separately from exposure. For sealed evaluation, freeze the candidate, isolate scoring, persist budgets, restrict feedback and append disposition records. | S17, O11, C12 |
| F09 | Metadata and index completeness | Avoid drift in status or version. Keep legacy clause IDs stable. Trace appendices, templates, schemas, fixtures and the complete reading view back to their sources. | S03, S18, O12, C01, C14 |
| F10 | Compatible reads and downgrade prevention | Retain the legacy read and write interfaces declared as supported. Verify v1.5 eligibility independently. Older tools, reports or policies cannot bypass controls on a governed target. | S18, O12, C13 |
| F11 | Release and adoption acceptance | Provide separate evidence for standard content, tool implementation, the reference deployment and adoption by a specific product. Formal readiness of the combined deliverables MUST be demonstrated by joint verification across all three repositories and actual isolation tests. | S19, O13, C14 |

The [acceptance and contract deliverables](modules/acceptance-1.5.en.md) retain all 136 subcases in this edition's denominator. The tables specify expected behavior. Execution results require separate records.

<a id="s01"></a>
### 13.1 Standard Modules, existing terminology and normative force

Use `Standard Module` for a unit of the standard. SDMM Module retains its original meaning. Core retains the adoption rules, existing profiles, compatibility principles, minimum zero-trust principles and unified verify entry point. The Standard Modules organized by responsibility are architecture-modularity, contracts-compatibility, ai-runtime-evaluation, interaction.headless, interaction.standard-ui, interaction.hfvi, governance.documentation, governance.verification-release and security-agent. The security-agent module alone defines the authoritative text of security controls. Other modules reference the applicable controls.

A Guide is explicitly informative. Each Template MUST identify which parts are normative requirements and which are examples. The `draft` label describes lifecycle only and does not automatically revoke normative force. Moving an existing MUST to an informative file MUST NOT invalidate it.

Core has the stable ID `das.core`. Other modules use stable IDs prefixed with `das.`. The semantic text, catalog mapping and generated view each have one authoring source. The catalog defines ownership and resolution metadata. The normative text defines the meaning of each requirement. A broad legacy clause MAY serve as a parent for navigation. Each of its executable leaf requirements has exactly one owning module. Use parent-child mappings to connect legacy sections that span domains. Implementations MUST NOT duplicate a MUST or change the meaning of a legacy clause to fit the catalog tree.

**Mandatory verification boundary.** Standard self-checks verify the normative status marker of each source, unique clause ownership and dependency closure. Compare the normative text and requirement strength before and after extraction. A commit that only extracts content MUST NOT change applicability or MUST/SHOULD strength. Missing clauses, conflicting ownership or gaps in normative force block release.

<a id="s02"></a>
### 13.2 Computing the applicable Bundle from approved facts

Preserve the existing meanings of `L0/L1/L2` and the three interaction profiles. Record `componentRoles`, actual interaction surfaces, product capabilities, actions reachable by Agents, data risks and runtime risks separately. The `repoRoles` field continues to describe roles in the tooling ecosystem, such as standard, factory, verification and product repositories. Keep these separate from product component roles.

Fact records MUST bind the scope, source, responsibility for confirmation, candidate or deployment baseline and effective policy. An Agent MAY propose facts. A proposal enters the current evaluation only after approval by an independent control plane. The `resolvedModules` value is derived. Editing the result file cannot reduce obligations.

Resolution follows a fixed order. Confirm fact sources → execute restricted declarative rules → compute dependency closure → determine clause-level applicability → use the existing profile to determine the strength of each engineering gate → check the nonwaivable zero-trust minimum. HFVI includes the applicable Standard UI baseline. Mixed projects MUST also include headless and UI requirements according to their actual surfaces. The primary profile alone is insufficient. Mixed projects MUST explain how to use the headless entry points they provide. For example, existing documents MAY explain how to invoke a command, call an API, run a background job or export data. Cover only capabilities that exist. Projects with a UI need no explanation for the absence of a screen inventory.

Use three-valued semantics for facts, `true / false / unknown`. Under `not unknown = unknown`, `exists` establishes only the presence of a field. It cannot convert an existing unknown into evidence that a risk is absent. An unknown security fact, missing source or conflicting facts block the corresponding qualification. Risk controls use provably monotonic additive rules. Ordinary display filters MAY use `not`. They MUST NOT lower the minimum security controls.

Convert missing values to `unknown` first. Preserve all sources of a conflict and block the affected decision. Field overwrite order cannot resolve the conflict by taking the last value. Security rules use strong Kleene three-valued logic for AND/OR. Unknown differs from false. The monotonicity constraint applies when adding risk facts under the same approved rules and policy. Actual retirement of a capability MAY lead to a new fact snapshot with independent approval and recomputation of affected evidence. An ordinary scan cannot overwrite the snapshot to simulate retirement. Unrelated unknowns MAY remain. A claim of full conformance MUST NOT be made while an affected mandatory obligation remains unresolved.

**Evaluator error boundary.** Three-valued facts define the data semantics of this standard. Parser exceptions, type errors, exceeded limits, plugin failures and missing output are evaluation failures. They cannot automatically establish the absence of a risk. Affected decisions fail closed. S12 governs independent observations with no dependency on that decision. A policy engine's defaults, negation as failure or undefined results do not automatically correspond to `unknown`. For example, OPA returns undefined by default for some built-in runtime errors, and support for strict error handling varies by execution backend. See [OPA](#ref-opa). An adapter for such an engine MUST explicitly preserve fact states, error categories and rule outputs and independently pass the DAS fixtures. Deploying OPA is optional.

| Protected input or evaluation result | DAS handling | Conversion implementations MUST NOT perform |
|---|---|---|
| Missing fact or fact declared unknown | Record `unknown` and track the affected scope | Default to `false`, an empty set or a safe value |
| Conflicting sources | Retain conflicting sources and block affected eligibility | Let the last write win or select an arbitrary “trusted” value |
| Type error, invalid operation, exceeded limit or no result | Evaluation fails and cannot authorize an action | Treat the failure as absence of risk so that a negative condition succeeds |
| Successful evaluation returning `false` | Only this rule is explicitly false | Automatically infer that other rules also do not apply |
| Independent policies all authorize the same action | Take the intersection of all constraints under S10 | Use one allow result to override rejection or an unresolved decision at another layer |

**Mandatory verification boundary.** A conforming verifier recomputes the Bundle and checks the identities of facts, policies, rules and the resolver. Module rules MUST NOT execute project code or access a network. Freeze combination fixtures, unknown and conflict fixtures, and property tests showing that added risk cannot reduce controls. A discrepancy between actual and declared capabilities precludes a finding of full conformance.

<a id="s03"></a>
### 13.3 Backward-compatible extensions to module catalogs, indexes and manifests

The initial step adds governed `standard_modules.json` and its schema. Reference them through the existing `normativeArtifactRefs` and include them in `requiredArtifacts` and the release snapshot. This catalog is the authoring source for module definitions and clause ownership. Derived indexes and complete views MUST NOT be edited independently.

Each module has at least a stable ID, title, normative source, normative force, status, activation, dependsOn, clauseIds, requiredArtifactRefs, gate mappings and a record of introduction and changes. All modules share the standard edition and have no independent releases. Retain legacy chapter IDs. Register stable requirement IDs for new or subdivided requirements needing precise traceability and preserve their parent clause relationships. Renumbering cannot overwrite legacy semantics.

Prefer preserving the valid shape of legacy chapter and clause indexes. Put new module mappings in a sidecar. If an enhanced index is necessary, provide explicit schema identity and capability negotiation. Multiple modules MAY reference the same artifact. Uniqueness applies to IDs and clause authorship and SHOULD NOT prevent valid shared references.

Check leaf requirement completeness against both an inventory of normative text and an independently maintained mapping baseline. A catalog and a verification denominator generated from the same reduced index cannot establish each other's completeness. Read new catalogs and rule files with pinned schemas and parsers. Resolve `$ref` only to pinned artifacts. Validation MUST NOT implicitly fetch new rules over a network.

Map `conditionalRequirements` in the existing manifest to activation and clause-level rules in the new catalog by stable requirement identity. Record the authoring location, generation direction and applicable edition. See [MAN](#ref-man). During structural migration, the original location remains the authoring source for each rule awaiting migration. After migration, keep only a compatibility view there, generated from the same authoring source. The two locations MUST NOT independently maintain the same normative condition. Load order, file precedence or the presence of a new catalog MUST NOT silently override prior obligations. The resolver combines all applicable obligations. Conflicts, missing mappings or duplicate definitions of one obligation whose equivalence cannot be demonstrated block the affected decision. Adding or removing a MUST from the standard remains subject to normative change governance. Generating a view cannot change those obligations.

**Mandatory verification boundary.** The schema validates structure. The verifier checks IDs, the existence of references, the dependency DAG, normative force and release closure. Pin the new catalog's path, content digest and schema identity. Compatibility between older consumers and the new release package still requires actual tests. A sidecar alone cannot establish compatibility.

<a id="s04"></a>
### 13.4 Classifying Canonical Shape definitions

Label each definition explicitly as one of `normative_semantic_model`, `normative_reference_contract` or `informative_example`. Use the name Reference Contract for the exact machine representation formerly called Reference Profile, preserving its meaning and avoiding further ambiguity about profiles.

| Object | Definition type | Treatment in this edition |
|---|---|---|
| ErrorEnvelope, Diagnostics, Budget, RunManifest, PipelineResult, JobEnvelope, DatasetManifest, EvalReport | `normative_semantic_model` | Preserve existing normative semantics and lossless mappings. Bind the exact schema of a specific tool when exchanging data with it. |
| AnnotatedContent / CitationSet | `normative_semantic_model` | Preserve the minimum mapping, sanitization, citation consistency and fallback semantics. The example field layout is optional. |
| Existing StreamFrame | `normative_semantic_model` | Preserve legacy semantics and mappings. S05 governs the new exact text delta contract. |
| Existing formal schemas for standard manifests, registry and report objects, locks and similar objects | `normative_reference_contract` | Apply their published schemas. Do not downgrade them to models whose fields can change arbitrarily. |
| New interchange objects for authorization, evidence binding and protected completion | `normative_reference_contract` | Provide exact Reference Contracts with failure behavior and compatibility fixtures. |

Document classification MUST NOT revoke existing required-field semantics. The JSON illustrations for the semantic models above are `informative_example`. Their layouts are illustrative. Implementations MUST still preserve the declared minimum information. Mappings MUST preserve the meaning of errors, defaults, enumerations, identity and security restrictions. Conversion to JSON alone cannot demonstrate losslessness.

**Mandatory verification boundary.** At release, check the definition type and the corresponding schema, fixtures and mapping evidence. Round-trip tests cover the minimum information requirements. Loss of a normative field during mapping causes failure.

<a id="s05"></a>
### 13.5 Precise StreamFrame paths and delta behavior

Introduce a separately identified Reference Contract for text deltas. The path uses the JSON string representation in RFC 6901, rooted at the final materialized PipelineResult. The contract explicitly declares the writable paths, typically under `/output`. The root pointer allowed by the RFC confers no automatic permission to replace the entire object.

`append` adds `text` only to the end of an existing string. `replace` replaces only an existing string authorized for replacement. Reject a missing path, type mismatch, unauthorized path, invalid escape or unsupported operation. The initial contract has no implicit object creation, automatic interpretation of `-` as array append, or implicit JSON Patch or merge semantics.

Deduplicate by `(streamId, laneId, seq)`. A repeated frame at the same position MAY be ignored only if the content identities defined by the contract match. Different content is a conflict. Formal interchange MUST select a pinned transport contract specifying the starting sequence number, how to identify successors and gaps, cursor behavior, reconnection, buffer limits and timeouts. Monotonic increase alone cannot demonstrate that no frames were lost. Provide at least one reference transport with consecutive sequence numbers starting at 0 for each lane. No final completion can be acknowledged until all gaps are filled. On exceeding a limit, fail explicitly or recover from a trusted snapshot. The initial state, final lane watermarks and digest of the governed materialized content MUST be verifiable. An end frame alone cannot establish completeness of earlier deltas. By default, multiple lanes write only to nonconflicting targets. A shared target requires a total ordering rule in the contract. Reject new deltas after finalization. Identical retransmissions of accepted frames MAY be acknowledged under the established deduplication rules.

Authorize paths using decoded token sequences and actual JSON nodes. A raw string prefix of `/output` cannot establish permission. Access only a JSON object's own members. Do not traverse language prototypes or execute property accessors. The array index `01` is invalid, but an object member named `01` can be valid. The reference transport accepts only the declared JSON string representation. It does not automatically decode URI fragments, percent encoding or extra escapes. Independent fixtures cover `/outputX`, `~01` and the distinction between numeric object keys and array indexes.

**Resource and commit boundaries over the stream lifetime.** The approved plan for the reference transport limits each frame, cumulative bytes and frames received, materialized string size, lane count, out-of-order buffering, total runtime and allowances for reconnection and retransmission. The contract specifies any required measurements before and after encoding. A frame size limit alone cannot bound an endless series of valid small frames. Apply the business content of a duplicate frame only once, but still account for actual transmission and parsing costs. Reconnecting, clearing a cursor or rebuilding the client cannot reset the history or budget of the same governed operation. After checks pass, atomically update materialized state and watermarks. If an append would exceed a limit, retain the last consistent state and explicitly interrupt processing. Never attest success after truncation. S10 still governs a separate budget for a newly approved operation.

When using SSE, the receiver applies native event framing before passing events to this contract. A blank line terminates an event. Do not dispatch an unterminated event at EOF. `Last-Event-ID` only assists transport recovery. It cannot replace DAS task, stream, lane or seq identity, authorization or completion watermarks. Automatic reconnection remains subject to the same operation budget and current authorization. End of HTTP transfer, closure of an SSE connection or a custom termination string supports the claimed state only after validation under an explicit application contract. Clients MAY display verified intermediate text. Final business completion still depends on complete evidence of termination. See [SSE-TRANSPORT](#ref-sse-transport). This clause does not require adding SSE support.

**Mandatory verification boundary.** Give the new and legacy contracts distinct identities. Where negotiation is used, select the applicable contract. Implementations MUST NOT silently reinterpret path under the same legacy schemaVersion. Convert a legacy dot-path only when its syntax is clear and the mapping unambiguous. Ambiguous cases, such as a key containing a dot, MUST fail or use an explicit project mapping. At the trusted reception or materialization boundary, verify cumulative limits, atomic watermarks and application-level termination evidence. A25.5 covers the accumulation of small frames, replay after reconnection and unterminated events.

<a id="s06"></a>
### 13.6 Unknown-field policies by security semantics

Open responses, events and extensible outputs MAY ignore unknown noncritical fields while continuing to validate known fields. Commands, authorizations, policy, deployment control configurations and report envelopes affecting security decisions are closed by default. Extensions can appear only in explicit namespaces and acquire no automatic security semantics. Objects declared closed reject unknown fields according to their contracts. New critical semantics require capability negotiation or explicit critical-extension rules. An older consumer that does not understand them rejects the action.

Receivers MUST limit size, nesting and parsing cost. Reject duplicate keys, ambiguous types, undefined enum values and implicit type conversion in security objects. Intermediaries MUST NOT interpret unknown fields allowed to pass through as permissions.

**Meaning of schema validation.** Exact interchange contracts record the schema dialect, vocabularies, validator and configuration, format assertions, numeric and Unicode behavior and reference closure. JSON Schema `default`, `readOnly` and `writeOnly` do not themselves apply defaults, authorize access or redact data. `uniqueItems` compares whole array elements. It does not guarantee uniqueness of a particular ID field within them. See [SCHEMA-2020](#ref-schema-2020). Security entry points separately verify cross-field constraints, uniqueness by ID and permissions. Enforce required formats through actual assertions or equivalent semantic checks. Reject unsupported required vocabularies or dialects. Ignoring unknown keywords cannot serve as a fallback.

Use the same validated input for parsing, schema validation and semantic decisions. Implementations MUST NOT reparse unpinned source text after validation or allow downstream libraries to silently add defaults, remove fields or coerce types and execute a different meaning. Apply mappings explicitly permitted by the contract at a version-pinned boundary and retain the original input and mapping identity. Read historical formats under the rules already committed to. Never impose these new governed semantics by silently changing legacy schemas globally.

**Bounded archive and bulk inputs.** Before parsing or extracting packages, caches, candidate outputs or bulk evidence, establish supported formats, member types and resource budgets. During consumption, limit actual bytes transferred, total and individual expanded bytes, member count, path length and depth, CPU, memory and elapsed time against the deadline. Declared lengths, compression ratios, valid signatures and `Content-Type` cannot replace metering actual consumption. Reject unsupported nested compression. Approved nested levels share the outer budget. Counters cannot reset at each level.

The reference receiver materializes inputs in a fresh staging area isolated from the candidate and trusted installation directories. Reject duplicate members after normalization, cross-platform path collisions, unapproved links or special files and conflicts between file and directory types. Later members cannot overwrite earlier ones. A security-critical rejection MUST NOT become a successful receipt of the complete package by logging a warning and skipping the offending member. Register materials for consumption under the protected release protocol only after all required members, format integrity, manifests and digests have been verified. A partial directory left by interrupted extraction or exceeded limits cannot participate in verification or activation. Required links or native archive features MAY be approved through exact contracts and isolation tests. Permissions do not expand by default. See [ARCHIVE-SAFETY](#ref-archive-safety).

For security commands over HTTP, establish unambiguous message boundaries before JSON parsing or schema validation. Gateways, proxies, protocol translators and resource handlers MUST agree on the actual request target, authority-relevant headers and message body. An incomplete or ambiguous bounded authorization or completion message cannot trigger side effects before resolution. S15 governs framing consistency and normalization permitted by native HTTP. Each unit of an explicitly approved frame-by-frame streaming operation remains subject to S05/S10.

**Consistency between JSON inputs and runtime objects.** For new security contracts, check for duplicates using exact decoded member names before constructing any lossy host object. Enforce the case-sensitive field rules for each object. `action` and `Action` are distinct JSON names. A closed object that does not declare the latter MUST reject it. Open data dictionaries retain valid distinct names. Different source spellings of keys that decode to the same name cannot bypass duplicate checks. For each bounded message or frame, accept only the single complete JSON value specified by the contract plus permitted whitespace. A parser MUST NOT ignore a second value or trailing garbage after successfully reading the first value. Validate streaming protocols at their explicit frame boundaries without waiting for the entire long-lived connection to close.

Assess an absent field, `null`, zero, `false` and an empty collection separately under the schema and semantics. Parsing MUST NOT carry over fields from a previous request object, undefined defaults or partial error results into the current decision. Explicitly reject invalid UTF-8, unpaired UTF-16 surrogates and numbers outside the field's representable range before security decisions. Implementations MUST NOT replace characters, round floating-point values or allow integer overflow before validation. Parsing, comparison and addition of sequence numbers, quotas and generations MUST be exact and bounds-checked. Permitted string representations follow the specific contract. They cannot change legacy numeric fields globally. Adapters need to account for behavior such as case matching, invalid character replacement and floating-point decoding in Go `encoding/json` v1. Neither `DisallowUnknownFields`, `UseNumber` nor a different library alone proves all these conditions. See [JSON-RUNTIME](#ref-json-runtime). Security entry points execute with the same validated value and an explicit mapping. Retain native signed bytes under S08.

**Precise YAML configuration ingestion.** Entry points using YAML for facts, policy, gates or deployment configuration record the actual version, parser and scalar resolution rules, tags, document count and mapping to the governed object. New reference security configurations accept one document, string keys and explicitly contracted scalar types. Disable merge keys, custom object construction, cyclic aliases and unapproved alias expansion by default. Where references or merging are necessary, deterministic expansion, conflict handling, cost limits and lossless mapping MUST have independent approval. Expansion cannot introduce duplicate semantic fields or bypass authorization. Graphs and non-string keys allowed by the YAML specification do not automatically qualify under this restricted configuration contract. See [YAML-PROFILE](#ref-yaml-profile).

Implementations MUST check duplicate keys, tags and scalar types before constructing a host map that could overwrite or merge key-value pairs. Loader defaults cannot silently interchange booleans, numbers, dates and strings. `safe_load` provides only its stated construction restrictions. It does not establish schema validity, uniqueness, resource compliance or authorization. Version directives, anchors and multiple documents cannot switch approved parsing rules on the fly. Historical YAML retains its native reader and documented compatibility mapper. S18 governs upgrades. A global loader replacement cannot reinterpret historical facts.

**Mandatory verification boundary.** Enforce rejection at the parser or schema layer for new security contracts. Preserve the original interpretation of legacy contracts and add a separate ingestion adapter and compatibility window. A security fix MUST NOT indiscriminately remove historically valid open fields. Authorization, verification, indexing and parameter consumption use consistent field and type rules. Partial objects from parsing failures MUST NOT enter state writes. Parser or configuration upgrades MUST rerun differential and compatibility fixtures. Matching serialized results or the absence of a library error cannot establish conformance of the raw input.

<a id="s07"></a>
### 13.7 Scope of camelCase and mappings from native formats

DAS continues to use camelCase for its own canonical JSON fields. External protocols, legacy formats and legally prescribed formats MAY retain native names at a documented, deterministic adapter boundary that preserves semantics. Implementations MUST NOT treat dynamic data keys, user content or HTTP header names as DAS schema fields and rename them uniformly. Retain the existing Protobuf rules and avoid a second, contradictory mapping.

**Mandatory verification boundary.** The contract inventory identifies the format owner and mappingRef. Field collisions, loss through case folding and irreversible conversions fail verification. Implementations MUST NOT use external exceptions to rewrite published fields owned by DAS.

<a id="s08"></a>
### 13.8 Distinguishing raw byte digests, semantic digests and provenance

Use a digest over an explicitly defined byte stream for file or artifact integrity. For new cross-language JSON semantic digests, use RFC 8785 JCS + UTF-8 + SHA-256 and bind the contract identity and canonicalization method. Explicitly reject duplicate keys, nonfinite numbers and invalid Unicode that violate the contract. Use the contract's string representation for large integers and high-precision monetary amounts. Silent rounding is invalid. JCS performs no Unicode normalization. Implementations MUST NOT apply extra “corrections” to input.

Keep signature and authorization envelopes separate from the payload being hashed to avoid cycles. RunManifest continues to exclude its own manifestHash. Preserve the legacy definition of manifestHash inputs. A method change uses a separate field or object or a new contract. Do not reuse the old name to imply unchanged meaning.

The JCS digest identifies a canonical JSON value under a given contract. It does not establish arbitrary business equivalence. The signed payload MUST contain security-critical contract identity, message purpose, audience and binding fields. Use the explicit signature input encoding of the selected envelope. Signing only reportDigest cannot justify trusting unsigned policy or task fields. Construct the reference graph in dependency order, Task → Candidate → Verification → Integration → Completion. Evidence produced later MUST NOT enter an earlier object's own digest. Similarly, keep external release package digests and signatures separate from the content hashed inside the package.

**Digest and signature responsibilities.** Use JCS only for JSON semantic digests or serialization explicitly designated by the contract. First verify the original signed bytes using the exact algorithm of the native signature protocol. Under DSSE, the signature input is the protocol-defined PAE encoding of the type and payload. Only the same verified payload enters application parsing. Do not reorder JSON before signature verification or read values from another envelope afterward. A DSSE key ID only helps select a key. It cannot establish trusted identity on its own. When multiple signatures are required, count approvals by distinct trusted keys and their relationships to approving principals. Repeated signatures add no approvals. See [DSSE](#ref-dsse). Apply the outer protocol's extension rules separately from the inner security payload's closed-object rules. Preserve existing protocol semantics.

With certificates or issuance schemes without long-lived keys, consumers MUST still verify the trusted issuer, approved signing identity or workflow, purpose, candidate and artifact digests, basis for the issuance time and current eligibility policy. A transparency log entry or valid certificate chain establishes only the corresponding provenance facts. Neither substitutes for authorization, test execution or business completion. See [SIGSTORE](#ref-sigstore). Reuse an existing Cadence envelope directly when it satisfies these semantics. DSSE and Sigstore are optional mappings. They add no second mandatory signing platform.

**Mutually exclusive validation rules for token adapters.** A selected authorization or evidence adapter using JWT/JWS MUST define distinct acceptance rules that prevent interchange among access grants, login identities, verification evidence and action receipts. The entry point selects the protocol, permitted algorithms and issuer-to-key bindings from protected configuration. It checks the expected audience, subject, message kind, required claims and timeliness under S12. A shared issuing organization or a successful decode cannot replace these checks. The `typ` field MAY contribute to explicit typing. Checking `typ` alone still leaves the other mutual exclusion rules to enforce. Deployments that do not use JWT need no new JWT dependency. See [JWT-BCP](#ref-jwt-bcp).

Use `kid` only for a bounded lookup in the protected key set of an approved issuer. Do not concatenate it into SQL, file paths or commands. Addresses such as `jku/x5u` MUST NOT trigger automatic network access based on an untrusted message. When a key refresh is necessary, access only currently approved providers and endpoints. Update the protected cache after destination, redirect, freshness and disclosure checks under S10/S13. DAS evidence paths for portable signed proofs reject absent signatures, incorrect algorithms, incorrect key types and algorithm confusion. Records protected only by a locally authenticated channel follow their explicit contract. They cannot be labeled as having independent portable signatures.

**Digest domains for materials retrieved over HTTP.** Each digest to be verified MUST identify its object, algorithm and byte boundaries. Keep native message content, the selected representation, an artifact after approved decoding and the semantic object distinct. Under RFC 9530, Content-Digest covers the content bytes of this message and Repr-Digest covers the selected representation's data. For example, the content digest of a single-range 206 response covers only the transferred part and cannot stand for the complete representation digest. Exclude HTTP transfer coding framing bytes from the content digest. Client-side automatic decoding cannot silently replace the actual bytes encoded under Content-Encoding. See [HTTP-DIGEST](#ref-http-digest). Trust in the digest comes from an approved binding or trusted attestation. Data and a matching hash from the same server do not independently establish provenance or applicability to the task.

Downloaders MUST record how the view actually retrieved maps to the artifact contract. When relying on a digest of the original encoding, compute and verify it over the original bytes before automatic decoding. Retain required source materials according to plan. Decoding MAY stream into a restricted staging area, but its output MUST NOT gain trusted status prematurely. Recompressing decoded content with gzip cannot reconstruct the original response. If the artifact contract pins decoded bytes, separately verify the final digest and size in that domain and the approved transformation. A digest of partial content cannot serve as a digest of the complete artifact. Verify HTTP headers, trailers, native signatures and the final file under their respective contracts. Do not publish a trusted complete artifact before a required trailer arrives. Sources without native digest headers MAY support full retrieval against an existing pinned artifact digest. New protocol headers are optional.

**Mandatory verification boundary.** The digest method MUST be identifiable. Reject unknown algorithms or methods for security decisions. Cross-language known-answer fixtures compare both bytes and digests. S12 separately verifies issuer identity.

<a id="s09"></a>
### 13.9 Agent zero trust and the trusted computing base

The standard defines Z01–Z12. Agents and the artifacts they generate are untrusted inputs. The trusted computing base MUST identify assets, owners, update permissions, versions or digests, runtime identities and the conditions for stopping after compromise. Prompts, AGENTS.md, a second role played by the same model, working trees, leases and claims of prior review cannot independently establish isolation or authorization.

Agents MUST NOT write to current control plane policies, trust roots, protected acceptance baselines, evidence issuers or release protections. Agents MAY propose changes to these objects. The changes MUST receive independent approval and establish a new policy identity.

An authorized maintainer establishes the initial trust root through an independent installation or administration channel before any execution under Agent control. Repository keys, root certificates and `approved: true` supplied with the repository are inputs only. Changes to trust roots, policies, verifiers, acceptance implementations and deployment permissions MUST be authorized by the currently effective control plane, checked by the current protected acceptance process and activated atomically after a new identity has been established. A candidate MUST NOT use its own new rules to establish authority to replace the old rules. During cutover, address in-flight requests, previous generations, credential revocation and recovery boundaries. Determine independence between approvers and executing Agents from actual control relationships. Changing accounts, models or processes does not automatically establish independence.

Include all protected write paths in the deployment inventory, covering Git refs, tags, release packages, completion status, CI and check status, object stores, administrative APIs and credentials that allow bypassing their controls. The ability to run a legacy CLI is acceptable. The ability of that CLI to change these targets or forge proofs accepted by them constitutes failure. Trust root rollback and expiry checks MAY draw on [TUF](#ref-tuf) mechanisms. A full TUF deployment is optional.

**Mandatory verification boundary.** Verify deployment capabilities and trust roots before governed execution. Where isolation or authorization capabilities are missing, safe read-only diagnostics are permitted. Never assume zero-trust execution is available by default. A02–A08, A17 and A32 MUST undergo actual testing.

<a id="s10"></a>
### 13.10 Authorization and side effect gates for protected actions

Effective authority for an action is the intersection of organizational and project policies, task boundaries, delegation scope, tool policies, resource policies, required approvals and current runtime capabilities. Bind the principal, target, specific action and parameters, validity period, authorization generation, budget and idempotency key. Deny by default in the absence of authorization. Delegation can only reduce authority. Check every invocation at the actual side effect boundary.

Authorize candidate submission, protected branch modification, task closure, critical configuration changes and production release separately. Long-running tasks check periodically for revocation and repeat the check at every protected write. Where an external system offers no idempotency guarantee, implementations MUST record whether the outcome is known success, known failure or unknown, along with recovery steps. They cannot claim a general exactly-once guarantee.

For delegation, the control plane retains parent-child relationships in the basis for effective authorization. The enforcement point verifies the current actor, the principal the actor is authorized to represent, the validity of ancestor grants and the reduced limits on resources, actions, parameters, purposes, duration and quotas. A child grant MUST NOT exceed any effective ancestor's limits. Renewal cannot extend expired upstream authority. Once revocation of a parent grant is confirmed effective, derived grants MUST NOT support new actions. Bound delegation depth, size and evaluation cost. The initial implementation MAY restrict depth and rejects unsupported further delegation outright. Enforce quotas atomically across shared ancestors and the actual business scope to which usage belongs. Do not copy the full budget to each child token. The protected authorization service evaluates the basis for authorization. Neither client-supplied role history nor an actor chain included in a token solely for audit is authoritative.

Resource authorization applies to the final resource domain, tenant, object, action and parameter constraints determined by the controlled resolver. The entry point preserves the binding between the raw request and the normalized result. If resolving a path or alias, converting adapter parameters or following a redirect changes the actual resource or request meaning, the entry point MUST recheck the approved scope. Approval of a domain name, string prefix or initial URL alone grants no general access to all objects on that service. Reject ambiguous repeated decoding and unapproved targets. Do not substitute a gateway's elevated privileges for the caller's authority.

Protected resource identities MUST distinguish continued existence from recreation under the same name after deletion. Never reassign an internal resourceId within its authority domain. If an external service provides only reusable names or numbers, use a protected mapping that binds the provider, tenant and verifiable creation instance of the object. Assign a local opaque identity if needed. A name, path, content digest or resettable version number cannot by itself establish instance continuity. Store the creation instance separately from the object's content version and authorization generation. When an instance retires or a mapping changes to a different instance, invalidate current authorizations, Decisions, pending requests and cache associations that depended on the old instance. The actual entry point MUST revalidate. Preserve the original bindings in historical records. If instances cannot be distinguished, stop actions relying on the old binding. A verifiable current instance binding and renewed approval MUST precede further action. Mark combinations unsupported if required continuity remains unprovable. Registration of a new instance MUST NOT reset the budget, execution facts or unknown outcomes for the same business obligation. Retain object identity across renames when the actual object remains unchanged. Recheck changes of authorization path or purpose under this clause.

Verify authorization grants and result receipts separately. An Action Receipt establishes execution facts for an action. It cannot directly authorize a subsequent action. Policies store authority epoch, authorization generation, coordination lease generation and target version separately. These serve distinct purposes and cannot share a single generic epoch. The resource entry point defines the linearization point for an actual side effect. It MUST reject a request if revocation or a generation change occurs before that point. Accurately record actions that have already linearized. The business contract and current independent authorization determine whether compensation is needed and possible. Later revocation does not automatically roll back a legitimately committed action. Irreversible effects MUST NOT be recorded as successfully compensated. Where an external resource cannot check fencing directly, a trusted single-writer gateway MAY restrict direct-access credentials and serialize admission and dispatch. Whether this provides fencing at target commit MUST still be tested under the resource contract. If even the required equivalent boundary cannot be established, mark the action unsupported.

Store business action identity, request fingerprint and authorization instance separately. The protected business uniqueness key is `(authorityDomain, resourceId, actionClass, businessActionId)`. The approved plan or protected state assigns `businessActionId` and binds it to the business obligation. A client idempotency key can only alias that ID. The parameter digest, task identity and authenticated original initiator belong to the immutable request fingerprint. They cannot enter the uniqueness key to let changed parameters under the same key create another action. Record the current execution or recovery principal independently and authenticate that principal on each invocation. A successor MUST NOT impersonate the original principal and MUST NOT overwrite the registered fingerprint with the successor's identity. Changes to policy, authority epoch, authorization generation, lease generation or attempt, and token rotation, MUST NOT reset the business uniqueness key.

For the same business action and identical request, return the original result or the in-progress or unknown state. Reject a different request fingerprint. Callers MUST still have current read permission to retrieve historical results. Before continuing the same business action, the executor MUST establish that the action has not run and obtain new valid authorization. The handover record links the same business action, original fingerprint and current executing principal. Renewing authority cannot cause re-execution of an action already executed or whose outcome is unknown. Handover conveys only a state reference. Existing tokens, approvals and leases do not automatically transfer with it. The successor MUST obtain the necessary authorization and coordination eligibility independently. A genuinely new business action MUST independently meet task obligations, approvals and shared budget constraints. Reserve quota atomically before execution. A timeout does not automatically refund potentially spent quota. Deduplication retention MUST cover requests, callbacks and retries that can still arrive. Requests explicitly expire at the end of that period. An expired request MUST NOT automatically be treated as never executed.

The resource contract MUST distinguish gateway admission, irrevocable dispatch and actual remote commit. Recording intent or queuing an outbox entry alone has no external side effect. Dispatch MUST NOT proceed after revocation. Recheck current authorization immediately before actual dispatch. A request authorized and irrevocably dispatched before revocation may produce a remote result afterward. Reconcile it as an in-flight action. Immediate remote termination cannot be guaranteed. Actions that require rejection upon revocation before remote commit MUST use conditional commit or fencing at the target, or a tested equivalent protocol. A single-writer gateway alone does not automatically provide this guarantee. Mark the action unsupported if the target semantics cannot be met. Late trusted receipts MAY support accurate historical records and recovery reconciliation. They cannot automatically authorize new side effects, integration or completion.

**Actual semantics of remote conditions and retries.** For an HTTP change that depends on a target baseline, the adapter MUST demonstrate that the target checks the condition at the point that actually produces the side effect. Preserve the origin server's native strong comparison semantics for `If-Match`. A weak `W/` tag cannot satisfy a strong match. `If-Match: *` expresses current existence only and cannot substitute for an expected version. A representation digest can recur after A→B→A. Controls requiring historical generation or object creation instance retain separate bindings under S10/S14. An ordinary ETag cannot be claimed as a unique transaction generation. See [HTTP-SEMANTICS](#ref-http-semantics). Targets without atomic conditions provide no such CAS guarantee. They MAY provide controlled actions consistent with their claims. Integration or release paths requiring CAS remain closed or use a demonstrably equivalent resource entry point.

Record HTTP `202 Accepted`, queuing and successful SDK return individually as acceptance or dispatch facts under the remote contract. Failures, cancellations and unknown outcomes after acceptance MUST still be preserved. Confirm actual completion from a terminal result, target state or verifiable receipt bound to the business action. Status queries, polling and cancellation requests each have current authorization, a destination and a bounded quota. A status URL in a response does not itself grant access. A failure status or network timeout alone cannot establish the absence of side effects. A failed condition MAY be reconciled according to the provider's precise semantics. Do not automatically change the baseline or action key and continue.

Retries by the SDK, HTTP client, proxy, task redelivery mechanism and business layer all fall under the same approved execution plan. The plan fixes the actual attempt limit, cumulative time limit, backoff and jitter, retryable errors, idempotency retention and reconciliation of unknown outcomes. Implementations MUST disable default automatic retries in inner layers or use demonstrably governed hooks or resource entry points to subject each actual dispatch to current authorization and quotas. See [RETRY-PRACTICE](#ref-retry-practice). Account separately for business side effects, transport attempts and resource use under the approved accounting rules. A valid retransmission with the same key neither incurs a second charge for the same reserved business obligation nor creates free network or evaluation quota. The idempotency key, request fingerprint and resource instance remain unchanged across retries. Using the same key alone is insufficient grounds for resending an action with unknown outcome once remote retention has expired.

**From action parameters to actual program execution.** The protected executor maps an approved action to a fixed program or API, subcommand and argument grammar. Even with structured arguments or shell-free invocation, the executor MUST prevent the target program from interpreting candidate data as new options, response files, configuration or plugin loads, or other unapproved behavior. Bind options, operands, standard input, working directory and environment to this approved invocation. If normalization by the actual parser changes the action or resource, the executor MUST recheck authority. Use `--` to end options only where the program or subcommand explicitly supports it. Never assume that every tool interprets `-`, `@file`, paths and URLs identically. See [PROCESS-ARGUMENTS](#ref-process-arguments). Supported delimiters or APIs MAY represent valid data containing special characters. Reject combinations that cannot be expressed unambiguously. Do not fall back to arbitrary extra-args.

**Asynchronous cancellation and actual termination.** The caller ceasing to wait, a cancellation request, termination of the local execution domain and a remote terminal business state are independent facts. A timeout, a canceled Future/Task, a closed connection or a successful cancellation API response supports only conclusions within its explicit contract. None alone establishes that the underlying thread, child process or dispatched remote action did not run. Before handover or asynchronous dispatch, persistent action identity and required reservations take effect under S13. The supervision service tracks actual execution and late results independently of the calling session. If nondispatch or nonexecution cannot be established, preserve the unknown outcome and original budget and deduplication relationships. Reconcile under O10. Implementations MUST NOT recreate the action or automatically refund quota. See [ASYNC-CANCELLATION](#ref-async-cancellation).

After cancellation, new business dispatches MUST NOT occur without current authorization. Record the results of irrevocable dispatches under their original boundaries. Obtain the required authority for cleanup, polling, compensation and continuation separately according to the actual operation. S13 still governs local safe stops by a protected supervisor. When proving termination, account for the entire execution domain under S11. Implementations MUST NOT conceal active writers or unknown cleanup outcomes by reporting completion or a reusable environment. Mechanisms that keep work alive in asynchronous frameworks MUST register that work under bounded supervision with enforced deadlines. Indefinite cancellation shielding or unmanaged background tasks cannot bypass a stop.

**Mandatory verification boundary.** Check authority at the actual resource entry point, which the Worker cannot bypass. On each invocation, check the normalized target, current principal, effective authorization dependencies and shared budget. Reject the affected action when the authority is unreachable or the authorization relationship unclear. Keep tokens out of Git, logs and task documents. For approval, replay prevention and state commitment, perform the applicable checks and any required quota reservations atomically. Keep recoverable records. Adapters register mappings for native conditions, statuses and retries. The entry point counts actual dispatches and verifies terminal outcomes. Implementations MUST NOT determine completion or budget use solely from HTTP 2xx or client invocation counts. Check argument interpretation and authorization bindings before launching the actual program. After cancellation or timeout, an independent supervisor maintains the dispatch barrier, terminal state and budget for the same action.

<a id="s11"></a>
### 13.11 Independent verification, execution isolation and acceptance baseline protection

An independent verifier runs approved checks against an immutable candidate using protected tools and rules. Candidate changes to gates, skip markers or test deletion cannot control trusted acceptance selection. Candidate tests MAY still provide useful evidence. Critical acceptance requires support from existing protected tests, independent review or explicitly approved supplemental tests.

Separate the runner executing candidate code from the decision maker and issuer. The runner holds no release or signing credentials. Network, filesystem, process, device, environment and resource limits MUST actually take effect. Reports distinguish execution facts, coverage of business requirements and human judgment. The standard does not require representing qualitative judgments such as design quality as automatic Boolean facts.

The approved verification plan also limits the actual service and tenant, test accounts, data domains, allowed reads and writes, egress, quotas, setup and cleanup. HTTP, UI and evaluation runs and their probes use isolated test resources by default. Labels such as “test”, “GET” or “non-administrator” grant no exemption from actual resource authorization. Where real business resources are needed, obtain current independent authorization under S10/S13 for reads, state changes, costs and disclosures according to their actual semantics. A controlled low-risk policy MAY preapprove them. A verification Decision, local runner privileges or test plan approval alone grants none of these business permissions. Negative probes are limited to approved controlled targets.

Remote test setup, resets and cleanup such as deleting test data follow the same resource boundaries, idempotency, quota and unknown-outcome rules. Cleanup scripts cannot expand account privileges or retry unconfirmed side effects. Record the cleanup result separately from test assertions. Unresolved cleanup blocks the corresponding eligibility if it affects isolation, environment reuse or task completion. Local isolation or termination follows the bounded safe-stop rules of S13. External business compensation requires independent authorization.

Further distinguish the untrusted candidate execution domain from the trusted test driver and observation domain. Critical assertions for Z01–Z12 MUST come from a checker that the candidate cannot modify, debug, inject into or impersonate. Read-only test files, different process names and separate processes running under the same UID are all insufficient to prove isolation. Unit tests sharing a potentially contaminated interpreter, process or writable result directory with the candidate MAY provide supporting evidence. Alone, they cannot establish security-critical assertions. If a shared address space prevents independent observation, security-critical runtime assertions MUST rely on actual tests outside the candidate's domain and control. If that boundary cannot be established, the corresponding capability is unsupported. Restricted static analysis and independent authorized review MAY demonstrate their specified engineering requirements. They cannot replace the runtime isolation, authorization rejection or resistance to tampering required to be tested under Z01–Z12.

The launcher verifies the actual image, identity, file descriptors, mounts, network and process boundaries from outside the candidate domain. Bind configuration to each run. Critical changes invalidate previous environment evidence. Builders, HTTP and visual runners and scoring adapters follow the same boundary. Actual negative tests MUST include reachability or positive controls proving that the code under test ran. An unstarted command or a failed probe cannot count as a successful rejection. Protected provenance MAY draw on the principles of [SLSA build requirements](#ref-slsa). This text makes no claim to any SLSA level.

Installation packages, images and other deliverables produced during a build MUST have a separate output manifest binding the actual input candidate, builder, configuration and exact output bytes. Perform the applicable verification on the actual deliverables. The input candidate excludes digests of future outputs. Produce output attestations after the build completes. New bytes from a rebuild at release MUST NOT reuse earlier output attestations. Provenance only establishes the origin of an artifact. The artifact MUST still pass its behavioral acceptance checks. Business builds need not all be inherently byte-for-byte reproducible.

Confirm termination for the entire controlled execution domain. Exit or timeout of the main process does not prove that descendants, background threads or tasks, inherited handles and pending dispatches have ceased activity. All candidate processes MUST remain in a manageable execution domain. Aggregate CPU, memory, process count and applicable output quotas by domain. A supervisor outside the domain confirms that writers have exited or are isolated by controls they cannot bypass before freezing outputs, ending collection and reclaiming the environment. If termination or cleanup cannot be confirmed, retain an exceptional or pending reconciliation state and quarantine the environment. Do not attest success of the full run or release potentially spent budget. Continue reconciling dispatched actions on protected resources under S10. Killing a local process cannot establish cancellation of an external action.

**CI identity and untrusted workflows.** CI YAML, reusable workflows, test scripts and dependency installation steps supplied by a candidate are candidate inputs. Protected issuance or integration jobs run only approved versions of control code. In a context with write access or signing materials, these jobs MUST NOT check out the candidate PR or execute its code. Verify artifacts transferred across workflows against their provenance and original run identity. Test jobs use their approved test resources and isolation domains. Issuance jobs do not directly trust upstream filenames, exit codes or free-form JSON. Pin execution materials such as Actions, workflows and images to reviewed immutable identities. Limit token permissions, shared caches and working directories. The risks of `pull_request_target` and `workflow_run` described in GitHub's official guidance illustrate this boundary. GitHub is optional. See [CI-SECURITY](#ref-ci-security).

**Source trees, materialized views and release artifacts.** Candidate identity determines both the inventory of governed source objects and the view actually executed or inspected. A Git committed tree, workspace, `git archive` and build output have different content semantics. A shared commit label alone cannot prove byte-for-byte equality. Git `export-ignore` can omit files and `export-subst` can rewrite content. Neither successful archiving nor a pinned archive digest establishes source candidate completeness. See [GIT-SNAPSHOT](#ref-git-snapshot).

The snapshot entry point generates an independent inventory from the original object tree imported under control or from frozen content. It checks affected source files, tasks, documents, configuration, tests, modes and necessary external materials. Record approved rules, tools, configuration and input and output digests for materialization and build transformations. A source package MAY exclude files unnecessary for release under approved rules. Neither `export-ignore`, a sparse workspace nor a reduced installation package automatically shrinks the full acceptance candidate or obligation denominator. Governed dirty or untracked content MUST first be frozen explicitly or the gap rejected. A complete-directory capture MUST NOT automatically upload secrets, ungoverned caches or local machine state.

Treat `.git`, configuration, hooks, external commands associated with attributes, object replacements and external object references from untrusted sources as inputs subject to review. A governed executor does not run Git with elevated privileges in such a `.git` directory or confer trust for execution by changing ownership or setting `safe.directory=*`. Perform necessary imports and reads in a low-privilege domain without secrets. Publish only verified objects, inventories and approved materializations to the protected candidate store. For recursive submodule and LFS retrieval, continue checking each destination, commit and actual byte sequence. This clause requires a trusted snapshot boundary. It does not require replacing Git or building a complete repository hosting platform.

**Container materials and actual execution instances.** When using an OCI image, bind the run to the approved index if present, the selected child manifest, platform conditions, config, layers in application order and actual startup and mount configuration. Pinning a multi-platform index alone cannot establish that a run used a verified child image. Native descriptor digests cover the original object bytes. Verify compressed layer digests separately from each uncompressed layer's diff_id in the config. See [OCI-IDENTITY](#ref-oci-identity). Check the actual selection before execution. Scheduling, caches, emulation or fallback cannot silently substitute another platform or child artifact. Newly approved combinations require corresponding evidence.

Retrieve and verify only the dependency closure required for this execution. Handle unselected optional descriptors under the native protocol. An unknown mediaType on an unselected descriptor alone cannot render an otherwise valid index malformed. If a selected or required object cannot be resolved or verified, the combination remains unsupported. Interpret cross-layer overwrites and whiteouts as native OCI transformations in the controlled layer order. Do not apply ordinary evidence archive duplicate path rejection across layers. Within a single layer, continue to reject duplicate entries, out-of-bounds paths and unapproved special files under the applicable protocol and runtime permissions. Mounts and injected configuration on the final rootfs also form part of the execution identity. Image signatures do not cover unbound host mount contents.

**Limits of system call notifications.** A Linux adapter using seccomp user notification cannot enforce resource authorization solely by reading a path from candidate memory and returning CONTINUE. Candidate threads and shared state can change after the check. A valid notification ID cannot establish that argument contents are fixed. See [SECCOMP-NOTIFY](#ref-seccomp-notify). The actual denial boundary consists of kernel, file and network restrictions the candidate cannot bypass and authorized resource entry points. Where an action requires a broker, the broker rechecks authority for controlled arguments and resource handles in its possession, performs the action independently and returns a bounded result. The candidate's corresponding direct access remains restricted. The notification channel cannot convey the broker's general privileges. This clause defines the guarantees of the selected mechanism. Deployment of seccomp notifications or another sandbox product is optional.

**Preparation can execute code.** Resolving dependencies, preparing package metadata, obtaining dynamic build requirements, generating materials, discovering or collecting tests and initializing plugins for untrusted source can all execute candidate or third-party code. Keep purely static reads within bounded, low-privilege parsing. Run dynamic hooks in an approved isolation domain with pinned inputs, backends, plugins, network destinations, dependencies and outputs. They inherit no authority for approval, verification control, issuance or resource management. Neither `dry-run`, `collect-only`, a virtual environment nor isolation of build dependencies alone establishes security isolation. See [PYTHON-BUILD](#ref-python-build) and [PYTEST-DISCOVERY](#ref-pytest-discovery).

Dynamically generated metadata and collection results remain outputs awaiting verification. Implementations MUST NOT reimport the candidate into the trusted control process to confirm them. Pin build dependencies separately from runtime dependencies. Include tools dynamically required by the backend, in-tree backends and transitive dependencies in the actual material closure. Release package metadata MAY retain supported version ranges. The actual packages, sources and digests selected for a governed build MUST be reconstructible. A package hash establishes only that the specified content matches. It confers no control plane authority on build hooks.

**Actual mount topology and write access.** Each selected isolation configuration MUST verify its actual mount view, including nested mounts, propagation relationships, host writers, shared volumes and approved writable scratch space. A read-only flag at the top level neither proves that all submounts are read-only nor prevents authorized host principals from changing underlying files. An image digest cannot cover mutable content mounted later. See [MOUNT-TOPOLOGY](#ref-mount-topology). Governed candidates and trusted acceptance inputs MUST retain the approved content identity throughout the run. Even read-only mappings require immutable snapshots or protection covering all relevant writers. Discovery of digest drift after a run cannot justify retrospective approval of earlier results.

The reference deployment MAY exclude unapproved submounts or use supported recursive read-only mounts and controlled propagation. Reject unsupported combinations explicitly and never fall back silently to partial write access. Approved input updates MUST produce new bindings and corresponding runs. Manage dynamic business test data separately under the S11 resource contract. This requirement prescribes no particular kernel version or container product and imposes no blanket ban on mounts. Legitimate writable outputs outside the protected scope remain available.

**Mandatory verification boundary.** Trusted runner configuration MUST prohibit host fallback. Sanitize the environment, working directory and plugin sources. Approve changes to acceptance files and policy separately. Check actual test targets, accounts and permitted actions before launch. Remote setup and cleanup also pass through the actual resource entry points. An independent issuer constructs attestations from controlled execution metadata and original artifacts. It does not sign arbitrary PASS text submitted by an Agent. The importer uses an independent inventory to reconcile the original source tree, approved materialized view and actual runner inputs. Unexplained differences or untrusted repository metadata entering the privileged domain block execution. Check actual topology and effective permissions at startup and after critical mount changes. Any unapproved writable alias of a trusted input or drift in its content precludes a valid attestation for that run.

<a id="s12"></a>
### 13.12 Evidence binding, trusted issuance and full coverage

The original verify report retains its existing scope. A governed conformance decision additionally binds at least the following information.

| Binding domain | Information the verifier MUST be able to determine |
|---|---|
| Identity and version | Contract identity, schema version, issuer, audience, verifier or adapter identity and rule artifact identity |
| Subject of verification | authorityDomain/scope, full taskKey, definition revision, completion cycle, candidate digest and required target baseline |
| Decision context | Standard artifact digest, policy digest, approved acceptance plan and digest of the required-for-action slots or aggregate set, Bundle and fact digest |
| Evidence | Original report and artifact digests, execution identity, links from plan slots to original runs and source results, runtime environment and applicable human review references |
| Timeliness and replay prevention | Issuance and validity period, distinct authority epoch and authorization generation, issuance ID, run and attempt correlation and replay constraints defined by message purpose |

Implement the field layout through a lossless mapping of the existing Cadence envelope or a governed extension. Implementations MUST NOT force the fields into a closed legacy report object. Consumers verify trusted provenance, digests and context. Mathematical signature validity alone is insufficient. Signing keys and audience rules come from the control plane. Consumers MUST NOT accept trust roots supplied by the candidate.

Full eligibility MUST satisfy all applicable blocking requirements, provide the required source-of-truth artifacts and meet the declared coverage. The `expected` field records which checks this report expects to run. It cannot independently determine the denominator required for an action. For each mandatory slot in the approved required-for-action set, the action is ineligible if there is no valid result under the approved execution or reuse rules, the result fails the approved decision rules or a required artifact is missing. Setting `expected=false` or `report_only` in the report or changing `failureOnNoResults` cannot remove that obligation. Under its published contract, the original report still explicitly records `not_run/error` for expected but unexecuted checks, failures due to missing results and the overall outcome. Implementations MUST NOT rewrite a failure as a pass or delete observations that did not run. See [STD](#ref-std) §§10.3.2–10.5.

For preapproved report_only observations that serve no mandatory obligation for the action, failure, nonexecution or missing observation artifacts do not automatically block the action. Original anomalies MUST remain traceable and cannot count as successful controls. Only observations whose anomalies clearly leave required evidence, collection integrity and execution boundaries intact qualify for this treatment. A common collection failure, uncertain trust status or unclear impact on a required item blocks the affected eligibility. A Waiver remains a separate fact and cannot rewrite the original outcome. Full conformance still requires evidence for all applicable mandatory obligations. A project MUST NOT remove a MUST from the conformance denominator solely by labeling its gate report_only. Where an applicable clause or approved plan requires overall verify success, overall failure still blocks the corresponding action. A scoped Decision cannot replace that prerequisite. Permission for an individual action does not imply project-wide conformance.

Compute decisions by action stage. Permission to submit a candidate cannot be interpreted as permission to merge, release or complete. For a protected decision, the approved plan determines the required-for-action requirements, check slots and artifacts. The expected field in a candidate report cannot determine the denominator. Each plan slot uses `(planId, checkSlotId)` or an equivalent protected unique identity. Bind the gate ID, configuration, target, environment and applicable shard in advance. Associate the actual run ID and attempt separately at runtime. A new run ID cannot change the required verification denominator. The same gate ID MAY occur in multiple slots. Double-counting a slot, conflicting accounts of the same run or result identity, missing required slots or incomplete required artifacts block the affected decision. Planned observation slots MUST have explicit status even when unexecuted. Omission cannot hide failures or suggest a complete report. Preserve distinct results of legitimate retries and aggregate them under the predetermined policy. Do not misclassify distinct retries as rewrites of one original result.

Requirements and slots permit many-to-many mappings. Before results are produced, the plan MUST fix the assertions each establishes, all necessary conditions and explicitly approved alternatives or aggregation rules. Mapping a check to multiple requirements does not establish multiple independent runs. Retransmitting a report, reissuing it or reusing cached results from the same run does not increase the independent sample count. Evidence retains the original run and source result identities. Only actual re-execution creates a new execution fact, and independence still depends on the approved conditions. Shards and retries MUST NOT be combined to produce an unapproved passing subset. Where the plan permits reuse, use valid original run evidence satisfying the slot's assertions and an approved mapping. Preserve the actual unexecuted status for the current occasion and do not register a new run. Evidence MUST NOT be reused if independent re-execution is required or a critical premise has become invalid. The legacy report structure remains unchanged. A governed binding contract carries slot and provenance relationships.

Immutable verification evidence MAY be read repeatedly within the authorized scope or referenced at different legitimate stages in the same context. Recheck policy, timeliness, revocation and target each time. Enforce protected uniqueness constraints for single-use authorization, budget reservations and consumption of Completion. A rerun generates a new run ID. Retain failure history. Protected policy determines retry limits and decision rules. Selecting one passing result cannot erase instability.

References to required evidence MUST also resolve to the bound bytes within the authorized consumption domain and have defined access scope, retention period and invalidation rules. A digest alone, a path to a deleted artifact or a URI without read permission cannot support a new protected decision. Protected policy governs retention and cleanup. Retain cleanup events and historical completion facts. Reassess current eligibility whenever evidence becomes invalid. Preserve the historical record of completion. An authorized verifier MAY read restricted artifacts and issue a scoped decision free of secrets. The Worker need not see all raw evidence.

Record the cause, effective order and affected scope separately for authorization revocation, routine signing key rotation and compromise of an issuing identity. When a previous authorization for an action is no longer valid, the historical fact may still be valid. A currently authorized reviewer MUST verify the fact through a source that remains trusted. After signing key disclosure or control plane compromise, a payload's own `issuedAt` cannot establish that the signature predates the compromise. Trust MUST NOT be restored solely because the date precedes revocation. Follow current incident policy to check the exact bytes pinned in an independent checkpoint or earlier protected receipt record, trusted resource history or fresh verification results. Without sufficient independent grounds, quarantine the affected evidence pending review and exclude it from new eligibility decisions. Routine rotation MAY preserve explicit historical verification policies, subject to current purpose, validity and authorization checks.

**Mapping hosted CI results.** Treat the platform check or job states `success`, `neutral` and `skipped` separately from passing a required slot under this standard. GitHub may report success for a conditionally skipped job, while workflow-level filters may leave a check Pending. A required check name alone cannot establish execution of a mandatory check. See [CI-CHECKS](#ref-ci-checks). The protected final gate enumerates required slots from the approved plan and checks actual execution, terminal status, evidence provenance and prerequisites for I and the target. A passing verdict over an empty set cannot conceal missing checks, cancellations, filter-based skips or dependencies that never ran. Explicitly approved reuse of original evidence follows S12. Do not register it as a new run.

The final gate MUST be scheduled for the events and merge mechanisms declared as supported, with rejection still possible after a dependency failure either by the gate itself or by the entry point for lack of evidence. Scheduling conditions such as `always()` do not define success. Eligibility requires both correct exit status and a correct protected decision. Adapters using a merge queue MUST verify that the merge-group corresponds to the actual candidate. Record the relationship among the PR HEAD, platform test merge commit and final target content under S14. They are not interchangeable.

**Time, leases and recovery.** Time contracts separately define validity intervals across processes and systems, current trusted time and its error bound, elapsed time in the current boot or control generation and maximum age of revocation status. Reference authorization windows use the half-open interval `[notBefore, expiresAt)`. Permitted native protocol skew MUST be fixed in adapter configuration. Callers MUST NOT widen it. It MUST NOT exceed a stricter organizational authorization deadline. Stop new actions that depend on this decision if the uncertainty interval for the current time straddles a critical boundary, the time source cannot be confirmed or an unexplained rollback appears after recovery.

A relative countdown within a process cannot rely solely on a wall clock that can move backward. For authorization durations that elapse during suspend, the Linux reference implementation uses a clock that includes suspend time or an approved equivalent. Ordinary `CLOCK_MONOTONIC` stops during suspend and cannot cover these limits alone. See [CLOCK-SEMANTICS](#ref-clock-semantics). Bind each relative deadline to the current boot or instance and control generation. Do not compare raw relative values across reboots, virtual machine snapshot restoration or different hosts. After recovery, recheck current authority, absolute deadlines and historical consumption. Do not restart the full TTL.

Continue only if relative time remaining, the trusted absolute deadline and ancestor grant limits all permit it. Clock recalibration cannot itself extend the latest approved deadline or reset a budget. When current trusted authority explicitly renews a grant, record the new basis for authorization and the current decision. Preserve the original action identity and deduplication history. Authenticity checks on public historical evidence MAY continue within their limited purpose. Historical timing materials cannot confer present authority. The reference deployment records clock sources, error budgets, detection of calibration, reboot and suspend, and handling of anomalies. No independent global time service or change to all historical report formats is required.

**Native test states and requirement evidence.** Adapters map actual collected nodes, configuration and plugin identities and run and selection records to approved slots. Framework success, expected failure, skips and selector exclusions do not automatically establish the corresponding requirement. In pytest, XFAIL means an expected failure. Setting `strict=True` primarily makes an unexpected pass (XPASS) affect the suite's exit status. XFAIL can still leave the suite successful, and `run=False` can also prevent execution of the test body. See [PYTEST-OUTCOMES](#ref-pytest-outcomes). Slots responsible for mandatory assertions MUST receive the actual valid results required by the approved rules. A failing or unexecuted test cannot count as passing because it carries an XFAIL mark. Nonmandatory observations retain their native states and established nonblocking rules. For negative security tests, the trusted driver confirms both the expected rejection and reachability in a positive control. Preserve the original report enumerations. Express native states accurately through versioned adaptation or evidence bindings.

**Mandatory verification boundary.** A trusted issuing service or independent issuing process creates the envelope. Cadence or the integration entry point checks the complete binding, plan slots and original run provenance and aggregates results according to preapproved rules. At its linearization point, a protected write checks authorization, revocation and generation in the resource's current authoritative state. Independent verification of an offline snapshot supports only evidence analysis within its stated scope. It cannot authorize new protected actions. The control plane MAY use a protected transactional store on the same host and requires no public network connection. Stop the affected action when the current authority is unreachable. Protected policy specifies `validUntil`, maximum snapshot age and clock tolerance. Decisions MUST NOT continue to assume validity on the basis of an expired snapshot or unknown time. Asynchronous revocation MUST define the linearization point at which it takes effect and the meaning of acknowledgment. Once revocation is acknowledged externally as effective, all relevant entry points MUST reject old grants. No offline gateway can continue accepting them.

<a id="s13"></a>
### 13.13 Minimum security controls, audit and exceptions

This section alone defines Z01–Z12. Other sections reference the applicable controls here and maintain no second set of minimum controls.

| ID | Mandatory outcome | Actual enforcement point | Required evidence |
|---|---|---|---|
| Z01 | Principals who are unidentified, lack authorization or have expired grants cannot perform protected operations. Agents MUST NOT approve their own actions. | Deployment identity and action gateway | Valid authorization and records of rejection for anonymous access, incorrect principal and expired authorization |
| Z02 | Current policy, applicable facts and acceptance scope have independent approval. Unknown risk facts block the corresponding eligibility. | Policy control plane and Bundle resolver | Policy digest, fact sources, approval and three-valued evaluation results |
| Z03 | The Worker cannot modify the current verifier, policies, protection rules, signing keys or trusted evidence store. | Operating system and CI identities, mounts and permission boundaries | Negative access test results under the actual Worker identity |
| Z04 | Each protected action rechecks the principal, resource, action, validity period, budget and current authorization generation. Delegation cannot expand authority. | Side effect and protected write entry points | Action Receipt and evidence of rejection after revocation and when a stale generation is presented |
| Z05 | Untrusted code runs in an isolation environment shown to work. It cannot access host secrets, control sockets or unapproved networks. | Isolation adapter and host control plane | Actual isolation probe runs, configuration digest and adapter identity |
| Z06 | Verification and integration bind an immutable candidate and the complete identity of code, documents, configuration, dependencies and necessary external artifacts. | Candidate snapshot and artifact store | Candidate digest, dependency closure and build or snapshot provenance |
| Z07 | Verification is independent of the candidate author. Tests written by an Agent MUST NOT define acceptance success on their own. | Cadence and the applicable protected entry points for testing and human review | Approved acceptance version, actual test results and required human sign-off |
| Z08 | Verify report provenance, integrity, audience, scope, policy, candidate and validity period. A local self-signature or bare hash cannot establish trusted proof. | Cadence evidence consumer and protected issuer | Trusted issuance chain, content digest, bound fields and replay rejection records |
| Z09 | Integration checks the target baseline. Reverify on contention, after a rebase or when the merge result changes. | Protected Git and artifact integration entry points | Target baseline, actual integration result and evidence of CAS or equivalent atomic commit |
| Z10 | Completion status depends on applicable evidence. An Agent's `DONE`, `--force` or waiver MUST NOT establish conformant completion. | dasops completion projection, Cadence decision and integration entry point | Completion record, original results and records of rejecting completion without evidence |
| Z11 | The Worker cannot delete, replace or roll back audit records. Keep secrets out of ordinary logs and artifacts. | Audit storage under a separate identity and trusted checkpoints | Continuous event history, checkpoints, redaction and tamper detection results |
| Z12 | Tools, plugins, rules, caches and adapters have controlled sources. Missing capabilities, revocation, incidents and attempted downgrades trigger a safe stop. | Invocation boundaries across the three repositories and deployment policies | Tool lock, source verification, kill switch and tests of bypass attempts with older versions |

These controls allow operations without an individual human approval click each time. For low-risk, reversible actions of defined scope, an authorized principal MAY preapprove a policy for an independent control plane to enforce on each invocation. Policy elevation, protection rule changes and high-risk actions MUST follow the corresponding independent approval process.

The security-agent module consolidates minimum controls for identity and authorization, threat boundaries, inputs and outputs, secrets and private materials, supply chains, audit, downgrade prevention, revocation and recovery. Reuse existing governance and security requirements. Project risk facts MAY appear in governed sections of the Master Doc. Keep deployment bindings in protected configuration. No separate Security Profile document type is required.

At minimum, bind each audit event to the principal, action, object, decision, authorization and policy identities, candidate and trusted time or ordering. The Worker cannot delete or modify events. Hash chains MUST be anchored to checkpoints the Worker cannot roll back. Enforce both redaction of secrets and access control. Ordinary waivers cannot relax the zero-trust minimum. Emergency actions follow a separate authorized approval path and preserve failure facts. They cannot automatically establish full v1.5 conformance.

For ordinary business writes, integration, completion and governance changes requiring audit, first persist the intent or reservation, then execute the side effect and append the result. If the side effect occurred but recording its result failed, retain `unknown` or pending reconciliation status and freeze related subsequent actions. Recover by reconciling against trusted resource state. Implementations MUST NOT backfill success, replay automatically or infer from a missing record that nothing occurred. Administrative emergency authority is a separate recovery channel. It cannot project a nonconforming action as passing v1.5. Completed records are historical facts. Assessing current eligibility for adoption also requires checking revocations, incident disposition and target state. Historical evidence cannot serve as present permission indefinitely.

When audit or authorization services are unavailable, ordinary protected writes stop. A protected supervisor or resource entry point performs a preapproved local safe stop without first requiring a successful write to the failing primary audit store or new business authorization. The permitted scope covers only rejection of new requests, withdrawal of local candidate capabilities and isolation or termination of already governed untrusted runs. It excludes privilege expansion, removal of protection, business compensation, resending external requests or declaring completion. A generic emergency parameter cannot give the Worker this capability. Allow only safety actions approved in advance for the deployment. Measures that could cause additional business harm still require the corresponding administrative authorization.

When available, record failure and stop facts through a separate protected channel for minimal records. If that channel also fails, the bounded stop MUST still occur. After recovery, append the verifiable outage interval and evidence gaps without fabricating original records or successful outcomes. Local stopping does not establish domain-wide revocation. Preserve unconfirmed status for unreachable entry points and dispatched remote actions. Declare revocation effective only after meeting the acknowledgment boundary in S12. Reopening business operations MUST include fresh checks of current authority, audit capability, unresolved actions and deployment conditions.

Protected reads also require authorization. References to reports, caches, candidates, audit records and private materials MUST bind the resource domain, calling principal, purpose and output audience. Content digests and ordinary URIs that confer no authority only identify objects. Addresses containing access signatures, tokens or session capabilities are authorization material. They MUST be handled according to the actual permissions they confer and MUST NOT be disclosed, forwarded or logged as ordinary artifactRef values. Their use MUST still meet current requirements for caller identity, audience, resource scope and revocation. Reachability alone cannot establish authorization. Read-only diagnostics cannot obtain data from other projects or sealed scoring domains on that basis. An ordinary digest of a low-entropy secret can still permit inference by enumeration. Keep integrity digests in approved domains. Developer-facing indexes use references that conceal restricted values. Apply separate field controls when exporting decisions. Audit redaction MUST NOT claim to eliminate disclosure solely by using an enumerable bare hash or removing the original text.

Continuous downloads, pagination, subscriptions and delayed feedback MUST define bounded delivery units, limits on bytes or records and on duration for each unit, checkpoints for resumed reads, when revocation takes effect and what acknowledgment means. Before actually releasing each new unit, check current identity, purpose, disclosure policy and applicable quotas. Retrieval or caching in a trusted domain does not automatically confer the right to release the data to the development domain later. On expiry, revocation or loss of access to current authority, stop new units and any release still interruptible. Accurately reconcile previously authorized units already dispatched irrevocably as in-flight disclosures. The contract MUST bound the maximum remaining volume and duration of in-flight data. It need not require authorization for every byte and makes no claim that revocation can recover data already lawfully disclosed.

Revocation acknowledgment covers relevant ongoing sessions, reconnects, Range requests and previously issued addresses that confer authority. If old paths still allow access to new restricted content, implementations MUST NOT report revocation as complete for that scope. Simply stopping issuance of new addresses or waiting for clients to stop reading cannot satisfy this acknowledgment condition. The reference implementation MAY enforce bounded release through a protected delivery gateway. Signed addresses for external storage establish only their explicitly stated access semantics. Where they cannot meet the required boundary, keep that path closed to the audience. Apply actual data policies to public information and content approved for full disclosure. Ordinary downloads need not all pass through a private data gateway.

**Durability commitments and failure models.** Acknowledgment of success for action intent, budget reservation, deduplication identity, unique completion key and state generation MUST meet the durability boundary of the declared failure model. A returned write API call, a cache write, logical commit of a database transaction or the ability to restart after termination cannot independently establish promised durability under power loss. Include actual storage, journal/WAL, synchronization settings, filesystem and recovery prerequisites in protected deployment configuration. Test host or system crashes separately from process-only crashes. For example, SQLite WAL with `synchronous=NORMAL` can lose committed transactions after a power failure or system crash and requires explicit configuration. See [SQLITE-DURABILITY](#ref-sqlite-durability).

Until the required durability boundary is reached, do not dispatch new ordinary side effects, acknowledge budget as reusable or attest durable completion. When an I/O error or lost response leaves commit status unclear, reconcile using the same business action key and retain unknown. Recovery of business state cannot roll back authorization, deduplication, budget or audit history. Local safe stops still use the independent capability in this section. This requirement imposes neither multi-region replication nor a zero-loss guarantee under arbitrary disasters.

**Persistent relationships and uniqueness.** Deduplication of authoritative Task/Change, action, budget and completion records MUST NOT use missing or `NULL` values for critical identities, cycles, generations or fingerprints. Equality rules follow the identity contract. At each completion or closure, check parent-child relationships, current generation, required evidence and unique completion constraints together in a protected transaction. Neither candidate-supplied correlation IDs nor schema validation alone can establish them. Generic replace-if-present writes cannot overwrite existing history or deduplication records. On conflict, implementations MUST compare the immutable request fingerprint and return the original state or reject the request. Authorization updates change only fields permitted by the contract and append separate history.

The reference state store SHOULD demonstrate that every connection performing authoritative writes actually enables the constraints it relies on. Constraint errors, zero-row updates, failed transaction commits or unknown outcomes MUST NOT map to success. A failed statement may leave earlier statements intact. After a failure, implementations MUST explicitly check transaction state and roll back uncommitted authoritative changes. An unknown commit outcome enters the existing recovery protocol. SQL table declarations, in-memory locks or a single ORM call cannot independently demonstrate enforcement of these relationships on the actual write path. The SQLite reference implementation MUST verify non-null keys, per-connection foreign keys and conflict handling. Alternative databases use equivalent enforcement and control tests. See [SQLITE-INTEGRITY](#ref-sqlite-integrity).

**Transaction start and set invariants.** A database transaction MUST begin in the database before reads of sets or state used to decide a write and cover the related budget, parent-child state, unique keys and commit of audit intent. ORM annotations, context managers, per-row CAS and the individual success of each SQL statement cannot independently establish a complete transaction. Decisions on predicates such as remaining shared budget, the complete set of required tasks for a parent Change and the absence of unresolved actions MUST be serializable across all relevant writers. Preventing overwrites of the same row alone can still miss cross-row write skew. Use serializable isolation. If using guard records or version constraints instead, verify the chosen alternative and require every relevant writer to use it. Test on the selected database. See [SQL-TRANSACTIONS](#ref-sql-transactions). Read-only observation queries need not all use the highest isolation level. This clause makes no claim of instantaneous authorization consistency across systems.

After confirming transaction rollback for a retryable conflict, reread current authority and business data and recompute the full transaction logic. Do not simply replay the failed UPDATE or reuse invalidated reads. Retries preserve the stable business action key and remain subject to cumulative attempt and time limits and current permissions. Values read or tentative success inside an uncommitted transaction MUST NOT trigger external actions. Dispatch externally through a separate execution point using persisted intent. Continue reconciliation when the commit outcome is unknown. Keep side effects and long network requests outside automatically retryable database transactions.

**Separating audit content from control channels.** Candidate stdout/stderr, test messages and supplemental documents remain data from the declared source even after trusted collection. Assign trusted event fields individually through a closed structure. Do not concatenate multiline candidate text into event headers, approval fields, CI commands or executable templates. Handle newlines, delimiters, terminal control sequences, scripts in HTML or Markdown and automatic resource loading according to output context. Clearly distinguish structured events, restricted raw bytes and display copies. See [LOG-DATA](#ref-log-data).

Store original bytes in a restricted artifact repository under the provenance, confidentiality and retention scope in S12. Treat safe human-readable presentations and redacted copies as derived views. Record the original reference, transformation rules and any required new digest. Display transformations cannot rewrite the content bound by the original signature or treat escaped text as a new trusted event. Existing CLI tools, CI reports, review pages and evidence exports all follow this boundary. A new unified Dashboard is optional.

**Engine fixes and consistent recovery.** For authoritative state storage, record the actual loaded engine, driver and build configuration, artifact provenance, applicability of known integrity defects and evidence of fixes in addition to synchronization, constraint and isolation settings. The host command-line version cannot substitute for the library actually loaded by the process. Stop affected protected writes when a data corruption defect relevant to the approved mode remains unfixed or its applicability is unclear. A single stress test that fails to reproduce the defect cannot substitute for evidence of a fix. Record the reference SQLite mode, actually loaded artifact, fix conditions and backport evidence in protected deployment records. Other engines demonstrate equivalent controlled provenance and integrity. See [SQLITE-WAL-FIX](#ref-sqlite-wal-fix).

Backups MUST correspond to a confirmed consistent state boundary and cover the actual transaction store and necessary recovery materials. Copying ordinary files one by one, unconditionally deleting recovery logs or merely confirming that the database opens cannot establish preservation of committed intents, quotas or completions. Claim joint atomicity of writes across physical databases only when the mechanism explicitly guarantees it. Reconcile a restored database snapshot with independent checkpoints, external actions that occurred and current revocations. A complete snapshot need not contain facts arising after backup completion. Historical gaps and unresolved actions remain pending reconciliation. They cannot reset budgets or enable duplicate execution. See [SQLITE-BACKUP](#ref-sqlite-backup).

**Durable commits of artifacts and state references.** Confirm the database transaction referencing a candidate, report or installation material separately from the commit to file or object storage. Implementations claiming system crash coverage MUST verify all artifact bytes, make storage durable and protect the commit of the reference relationship before registering the artifact for eligibility decisions. Name visibility, atomic rename, normal process exit or synchronization of the database alone cannot demonstrate durability of the artifact content and directory relationships. On Linux filesystem paths, `fsync` on a file alone provides no guarantee that its directory entry has been synchronized. The protocol MUST synchronize the necessary directories and check every return value. See [ARTIFACT-DURABILITY](#ref-artifact-durability). Existing S18 requirements on actual modification boundaries, conflict protection and no-clobber still apply.

The reference order is durable intent or registration → isolated staging and complete verification → storage acknowledgment under the declared failure model → persistence of a consumable reference. Implementations MAY combine stages in the same transactional domain but cannot claim nonexistent atomicity across stores. Restore registration of a stored but unregistered orphan artifact only after reconciling its identity and original operation. If the database contains a reference to a missing or incomplete required artifact, suspend the dependent eligibility and accurately record the incident. Implementations MUST NOT fabricate a successful reference by rebuilding different bytes, deleting failures or clearing action or budget records. When synchronization or commit status is unknown, continue reconciliation of the original action. Visibility of a temporary or final file alone cannot establish either success of the whole operation or that it never occurred.

**Mandatory verification boundary.** Standard checks confirm the single authoritative text for each control and its evidence mapping. Deployments run actual tests of permissions, audit, revocation and recovery. An expired waiver, missing approval, truncated audit or unreachable control plane stops the corresponding business action. The independent stop path restricts permissions as described above and does not restore business operations. Inject actual failures that make the primary audit store unwritable and the control plane unreachable. Confirm that new writes are blocked, governed runs can be safely isolated and no false pass is issued. Inject faults at each handoff between storage acknowledgment, reference commit and recovery. Eligibility that depends on required durable evidence MUST NOT be issued in its absence. Preserve the history and any unknown status of business actions that have occurred.

<a id="s14"></a>
### 13.14 Tool-neutral completion semantics for Changes and Tasks

A Task identity corresponds to one acceptance obligation. Its full identity is `taskKey = (authorityDomain, projectId, changeId, taskId)`. A protected namespace resolves these components. Editable directory names and URL aliases cannot determine them. Existing local taskId values such as `T-167` remain valid. Do not assume they are unique across Changes. Formal exchanges MUST carry the full taskKey or a protected opaque ID bound one-to-one to that key. All records of task authorization, candidates, evidence, completion and recovery use this identity rule.

The authority MUST NOT reassign a projectId, changeId or full taskKey to another object when an object is deleted or archived or its display name is reused. A local taskId already used within a Change retains its original historical reference. Display labels MAY be reused, but a new object MUST map to a different protected identity. Keep the existing taskKey structure. Map reusable external numbers explicitly to protected opaque IDs without silently adding fields to an existing closed schema. Store retirement records and mapping history in protected state so that late evidence still refers to the original object. Restoring an object MUST establish continuity of identity and history. Recreating an empty record cannot transfer an old Completion or replenish a budget. This rule is consistent with resource instance binding in S10. The non-reassignable IDs in [RESOURCE-ID](#ref-resource-id) illustrate the mechanism. Deployment of that protocol is optional.

Intent, changes in behavior, design trade-offs and the execution plan MAY be embedded or referenced. No fixed set of four files is required. Create a new Task and preserve lineage for a material change to a goal, scope, contract, responsibility or acceptance obligation. A nonmaterial clarification MAY increment revision. Increment attempt for a retry after failure. Increment cycle for rework on the same obligation after completion.

Rework MAY proceed under the applicable rules while the parent Change is active. In closing, first withdraw the pending closure. For a closed, cancelled or superseded Change, create a linked successor Change. The narrow exception in this section permits rescission of an administrative closure error only with proof that no deployment or migration took place and no external dependency was affected. Check whether any later qualification or action relied on that closure. Use a successor Change if there was an external impact, rework is actually needed or the facts are uncertain. Where the exception applies, obtain approval from an independent authority, append `closureRescinded`, retain the original closure event and update the state generation. You MUST NOT rewrite the original obligation or result or present cancellation or supersession as an administrative closure error.

The protected authority maintains the parent Change’s current state, approved task set, task set digest, closure obligations and state generation. An editable list of subtasks cannot establish them on demand. On entry to closing, freeze the current task set and closure conditions. Participants MUST NOT concurrently add or remove tasks or start new rework cycles. Tasks in flight covered by the closure plan MAY proceed to settlement only with explicit permission. An ordinary transition to closed MUST check the state generation, the complete task set, valid completion of the current cycle of each required task, Change-level acceptance and the absence of pending side effects in the same protected transaction. Task completion, rework and closure share one serialization boundary to prevent a new task from appearing after all tasks have been checked for completion. Cancellation, supersession and administrative termination retain distinct terminal states. None counts as conformant success. A material reduction in scope MUST carry forward through a new Change or Task with lineage. Deleting failed tasks cannot discharge the original obligation.

<a id="change-state-rules"></a>
| Parent Change state | Permitted governed behavior | Actions that MUST be rejected or handled separately |
|---|---|---|
| draft | Authorized parties register or review facts, tasks and execution plans. | Tasks that are not yet active MUST NOT execute business actions or record conformant completion. |
| active | Currently approved tasks execute and complete under independent authorization. Rework on the same obligation starts a new cycle. | Merely incrementing revision for a material change, or reusing invalid authorization or evidence. |
| closing | Existing tasks or cycles explicitly permitted by the current closure plan MAY proceed to integration or completion. The entry point rechecks current authorization and state generation. | New tasks, new cycles, expanded obligations or actions outside the approved plan. First withdraw closing under controlled procedures when needed. |
| closed | Currently authorized parties read history, reconcile prior actions or archive records. Authorized verification services MAY reverify under the limits below. Administrative rescission requires the narrow exception above. | Ordinary reopening, new business execution or additional subtask completions. Create a separate Change for subsequent work. |
| cancelled / superseded | Append the actual outcomes and disposition of actions in flight. Link to a successor or an authorized recovery process. | Using the original execution authorization for new actions or a new Completion. Cancellation does not establish that external side effects were rolled back. |

Historical reconciliation MAY add a record of a fact the authority already committed before the terminal state. It cannot create a new conformant completion after that state. Order lawful settlement during closing and parent closure in the same transaction sequence. If settlement comes first, closure reads the new completion. If closure checks first and finds an outstanding obligation, it does not commit. Concurrent requests need not all fail. Reject only those that violate the current state, plan or generation. A terminal transition stops ordinary business actions not yet issued. Reconcile requests already in flight under S10/S13. Recovery MAY remain pending in cancellation or supersession records. Ordinary successful closure MUST NOT leave pending side effects.

Completion requires verification of the current candidate, the necessary confirmations of responsibility, applicable integration and evidence for any applicable migration or rollback. Only tasks confined to analysis outside the repository that leave shared state unchanged MAY be declared exempt from integration with approval. The archive operation manages physical storage. It does not determine the semantic terminal state.

Task definitions, execution attempts and completion cycles have independent identities. A revision change MUST receive an independent determination. Even for a nonmaterial clarification, the current task MAY reference older evidence only through an explicit, authorized equivalence or rebinding record. Never silently ignore a digest change. A change in attempt cannot reset a budget or discard failure history. Under approved extraction rules, the Task obligation digest covers goals, scope, constraints, acceptance and responsibilities. Execution state projections and run logs do not author obligations. The candidate content digest MUST still cover the actual governed files. This distinction cannot exclude changes to code or documentation. Commit at most one conformant completion per `(taskKey, cycle)`. Changes to revision, attempt, display ID, authorization generation or request ID cannot bypass this uniqueness rule. Use a new cycle for rework.

Record the source candidate and the actual integration candidate separately. The integrated content produced by a merge or rebase MUST receive fresh verification matching that content and the target baseline. Prior verification MAY supply input evidence under the protected reuse rules. It cannot directly serve as verification of the new candidate. The Integration Receipt binds the original candidate, actual integration candidate, verification references, target and target versions before and after commit. Coordinate Git and the completion state store using durable action IDs, CAS and recoverable records. Do not claim cross-system atomicity unless the implementation provides it.

Store Completion in a protected event store outside the candidate. Writing a DONE projection back to Git changes the candidate and invalidates continued use of the original candidate digest. The initial implementation defaults to a non-authoritative workspace or status view. If committing a projection is necessary, verify and integrate it as a separately governed, deterministic metadata change. Exclude a future Completion from the digest of the candidate it attests to. Writing back a projection cannot trigger another completion cycle for the same task. Completion proves that the specified candidate completed at the specified target version. It gives no assurance of what the branch will contain later.

Expiry of evidence or a need to review current qualification does not automatically reopen a Task, increment cycle or create a second Completion. If the obligation, candidate and relevant conditions have not materially changed, an authorized verification service MAY recheck evidence or run necessary checks under the currently approved acceptance plan, verification-only authorization and budget. When it does so, the service appends new Verification Evidence and an action-specific Decision and references the original Completion. This is a current controlled run by the verification service. The Worker’s business authority for a terminal Task remains inactive. The service MUST NOT modify the candidate, cause task business side effects or repeat integration. The verification records leave historical facts intact. If reverification fails or the basis is insufficient, retain historical completion and deny subsequent actions that depend on current qualification.

Reverification MAY perform the necessary setup, checks and cleanup in an approved test space under S11. Those actions use the verification service’s bounded authorization and budget for this run. They do not restore the original task’s business permissions.

Change closure, release or adoption MUST meet the target state and Change-level acceptance criteria in the applicable current plan. Reverifying an old candidate alone cannot conceal the removal of the relevant work from the current target. Actual rework or a material change to an obligation still follows the cycle or successor rules. Reverification cannot convert a cancelled or superseded obligation into success. New evidence cannot retroactively supply missing authorization, isolation or proof of execution.

Apply the S13 concurrency requirements for predicates and sets whenever parent closure or shared budget checks depend on set state. Successful CAS operations on individual child rows do not establish that a decision that all tasks are complete remains valid. Transaction retries MUST NOT cross a change in parent state, task set generation or authorization conditions. A successful retry creates only one currently valid completion or closure record. O09 specifies transaction initiation, lock contention and recovery for the selected reference store. Alternative implementations supply equivalent evidence.

**Mandatory verification boundary.** For completion and Change closure, the protected entry point checks full identity, the current task set, state generation and trusted evidence. The state decision and commit share one atomic boundary. tasks.md only projects established facts of new completions. Older states remain readable and visible in history without direct conversion to new completions. Where an older schema cannot express authoritative state, an explicitly versioned binding or event contract carries it.

<a id="s15"></a>
### 13.15 Authority, coverage and stable identity for HTTP facts

Record the scope, sources of facts, source precedence and deterministic coverage of each governed surface. Projects MAY use OpenAPI-first, code-first or combined sources, but each fact can have only one effective authoring source. This edition adds precise contracts for the declaration and normalized inventory. Keep an operation’s locator separate from its long-term identity. An operationId MAY also serve as its identity if it is stable and never reused.

A selector materializes a set of operations against the specified source snapshot. Resolution of external references is subject to approved scope and digest constraints. An Overlay MUST have an owner and a one-way generation chain. Automated compatibility checks cover structure and formalized semantics. Business meaning they cannot determine goes to independent review.

**Native semantics of HTTP descriptions.** Declare the exact versions and dialects of OpenAPI and JSON Schema in use. Adapters parse only within their tested support range. Do not treat the OpenAPI 3.0 Schema Object, 3.1 and other versions as the same JSON Schema. Unsupported semantics MUST be explicitly rejected or handled through an approved lossless mapping. Never silently discard constraints. Projects need not all upgrade to the latest OpenAPI version.

Normalization MUST preserve operation-level overrides of root settings, the base URI of each document and the semantics of combined security requirements. In OpenAPI 3.1.1, a single Security Requirement Object requires all its schemes to be satisfied together. Different objects in the `security` array represent alternatives. An operation-level `security: []` can remove inherited requirements. An empty object `{}` permits anonymous access. A public endpoint MAY declare anonymous access. Reject such a declaration only if it conflicts with an approved fact requiring protection. Do not classify every empty declaration as a vulnerability. [OAS](#ref-oas).

The normalized Inventory records declarations separately from evidence of actual boundaries. An OpenAPI description of authentication requirements does not prove that a resource entry point enforces authorization. Empty Paths after access filtering likewise do not prove the absence of an HTTP surface. Reconcile coverage across the actual routes in the protected candidate, gateway and deployment facts, applicable webhooks and callbacks, and the scope declaration. Govern only the surfaces the project actually provides. For external references, first pin raw bytes, provenance and base URIs during controlled material resolution. Perform subsequent parsing offline. Handle legitimate schema recursion under the applicable dialect. Bounded traversal cannot classify every cycle as a module dependency cycle.

**Alignment of request boundaries and authorization targets.** Pin message framing and forwarding rules by protocol version for the actual governed HTTP chain. Gateways, proxies, protocol downgrade steps and application handlers MUST agree on the target, authorization-relevant fields and body of the same protected request. Reject requests with conflicting interpretations before any resource action. Close potentially desynchronized connections. A rejection record at the frontend does not prove that the backend took no action.

The HTTP/1.1 reference entry point strictly rejects protected requests carrying both Transfer-Encoding and Content-Length and closes the connection. RFC 9112 also permits processing such requests according to Transfer-Encoding, subject to conditions including connection closure and removal of Content-Length before forwarding. An alternative implementation MUST show that its native handling preserves agreement on downstream boundaries. Apply native error rules to conflicting Content-Length values, invalid Host fields, ambiguous line endings, invalid chunks and truncation. Reject or normalize duplicate Content-Length fields with identical values or valid list headers under approved protocol rules. Do not treat every repeated field as an attack. [HTTP-FRAMING](#ref-http-framing).

Acceptance uses raw protocol inputs on an isolated path to verify actual request counts, objects, bodies and side effects at the gateway and final handler. A high-level client that automatically corrects headers cannot cover this scenario on its own. Keep unsupported proxy and protocol combinations disabled. Include positive controls for normal chunking, connection reuse and approved per-unit streaming requests. This clause applies to the entry points in use. It requires neither a new HTTP server nor scans of real third-party systems.

**HTTP early data and replay.** For protected surfaces that use TLS early data and the corresponding proxy chain, review the actual replay boundary under RFC 8470 and TLS 1.3. By default, the reference deployment does not execute protected writes, consume nonrepeatable allowances or release sealed feedback using early data. Method names such as GET confer no exemption from constraints on actual side effects and disclosure. TLS 1.3, HTTP/3 and early data support are optional. Disabling early data MAY serve as a tested reference path. [HTTP-EARLY-DATA](#ref-http-early-data).

When TLS termination or multiple proxy hops are involved, the entry point checks trusted connection metadata and native propagation of `Early-Data`. Waiting for the handshake on the current hop to finish cannot eliminate replay risk from early data accepted upstream. Follow the RFC for marking and retries. Loss of the marker at a proxy cannot excuse omission of required early-data replay checks. When the protected reference path rejects an early request with `425 Too Early`, that request MUST NOT produce the corresponding business side effect. A subsequent retry uses no early data and remains bound to the original business action and parameters, current authorization and cumulative attempt allowance. Rejecting early data leaves application-level requirements for idempotency, replay prevention and current authorization in force. Implementations supporting other valid native strategies MUST specify the actions to which each applies and provide end-to-end evidence. A session ticket, an encrypted connection or a single observation without replay cannot establish that guarantee.

**Mandatory verification boundary.** Cadence checks source integrity, duplicate definitions, coverage differences, reference closure, ID history and generation drift. Removing a declaration cannot silently remove an approved surface from scope. The selected entry point checks TLS termination, proxy propagation and the actual transmission path. Disable the corresponding optimization or affected action if the required replay boundary cannot be established.

<a id="s16"></a>
### 13.16 UI acceptance based on workflows and behavioral evidence

Reuse the UI Spec, W#/UI identifiers, interaction profile and existing screen and workflow entries. Freeze the affected tasks, users or roles, supported surfaces, design sources or approved alternative baselines, states and acceptance denominator. Record scope, implementation, verification, excluded and waived separately. When a design reference is missing, explicitly use the approved UI Spec. Never supply a fictitious design ID.

**Minimum information for each screen.** Add the following information to the existing Per-screen specification in Appendix D. Projects MAY directly reference existing workflow, state, design and test entries. An equivalent structure MUST preserve the minimum information in the table. Projects need not create a separate screen contract file or UI manifest.

| Information | Agreed content | Delivery and verification boundary |
|---|---|---|
| Task and default area | Task, intended audience, primary content, on-demand entry points and responsibilities of cooperating regions | Verify that users can complete the task. A professional workspace MAY have several important regions. Counts of cards or buttons cannot establish task completion. |
| Content audience and required notices | Sources and placement of product-authored business text, required risk, permission or result notices, help and internal debugging instructions | Required notices are visible or accessible at the appropriate time. Handle technical content for users, uploaded content and authorized operations content according to their actual audiences. |
| Reading and navigation | How users obtain the complete content needed for the task, its presentation medium, positioning, scrolling, deep links and applicable return behavior | Pagination, virtualization, split views and drawers are permitted. A short preview or summary-only node cannot count as full reading access. |
| Recovery of asynchronous work and edits | Which operation and object own the state, and how switching, cancellation, return, refresh, saving and unsaved input are handled | Describe the actual scope of recovery. List browser or host limitations explicitly. Do not promise input recovery after a crash beyond what the implementation supports. |
| Baselines and evidence | Visual and behavioral baselines, token source versions, applicable accessibility assertions and regression links | Reference existing design, state and test entries to avoid a second independent authoritative list. |

**Executable behavior requirements.** The following mandatory behaviors are the sole semantic source for their corresponding stable requirements in the Standard UI module. Appendix D provides the fields to complete. Appendix H maps checks to evidence. HFVI inherits only the base behaviors that apply to it.

| Area | Normative requirement | Positive and negative criteria |
|---|---|---|
| Default task area and content | The UI MUST support approved tasks and the information needed for them. Instructions intended only for development, orchestration or internal debugging MUST NOT appear as ordinary business text for end users. | Multi-region workspaces, legitimate help and technical content for users are allowed. Incorrect display of internal instructions or omission of required risk notices fails. Keyword scans supply only leads. Confirm source, audience and meaning independently. |
| Navigation responsibilities | Repeated navigation SHOULD be evaluated by region, destination and interaction purpose, with consistent names and behavior. | Reasonable repetition in breadcrumbs, footers, local navigation and responsive navigation is allowed. No global link deduplication gate applies. |
| Continuous reading | For a declared reading task, the UI MUST provide the complete authorized content in scope and the applicable positioning and return capabilities. | Incomplete pagination, unreachable endings and truncated text fail. An approved drawer or split view MAY pass if it supports the full task. Do not bypass authorization restrictions by copying the full restricted text. |
| Ownership of asynchronous state | Success, error, progress, cleanup and side effect receipts MUST update only the still-valid scope of the operation, object and state. | Use operation generations to check A→B→A transitions, late responses to old requests and callbacks after cancellation. Earlier requests do not automatically become invalid. Merge approved background refreshes under explicit freshness rules. |
| Saving and local edits | Save results MUST bind to the content and version actually submitted. A successful earlier save cannot discard subsequent edits or incorrectly mark them as saved. | Retain the submitted snapshot and current edit version. Failure, retry or return MUST NOT overwrite an old object with a new object’s result or clear unrelated dirty state. |
| History and object resolution | Automatic selection based on uniqueness MUST have sufficient evidence of set completeness and identity. Unknown state, corruption or read failure MUST NOT support an inference of uniqueness. | Distinguish zero, one and multiple items, incomplete pagination and corrupt history. Authorized callers MAY use a valid explicit ID for a direct read without repairing all history first. Follow the identity contract for objects with the same name. |
| Tokens and baselines | Continue to apply existing rules for token sources, versions, consumption and exceptions. Affected components MUST have enough evidence to establish actual consumption relationships. | Combine static references with runtime styles. Controlled perturbations or isolated builds of representative components are optional. A new SHOULD cannot weaken an existing MUST. No single detection algorithm is prescribed. |
| Modality and accessibility | Actual modal behavior, focus and keyboard handling and applicable accessibility requirements MUST match the approved interaction agreement. | For a modal, check that the background is inert and verify initial focus, cycling, dismissal and appropriate focus return. Check a nonmodal drawer against nonmodal behavior without requiring a focus trap. |

Refusing an asynchronous update does not undo a remote business action that has already committed. For unknown operation status, use the receipt and recovery semantics in S10/S14. Cancellation MAY optimize resource use, but it cannot by itself establish that an old result has lost authority to update state. React’s official race-condition example illustrates cleanup and ignoring stale results. This UI contract defines the full boundaries for operation generations, cache policies and save versions. React is optional. [UI-ASYNC](#ref-ui-async).

**Verification capabilities and baselines.** Appendix H marks Accessibility automation as `Partial`. It separately maps static or automated scans, real-browser keyboard and focus behavior, and human assessment of semantics or assistive technology. Automated scans, screenshots and recordings each establish only the assertions they cover. Applicable clauses and project approval determine the edition, level and scope of external accessibility standards. Using a tool or an APG pattern does not automatically confer WCAG conformance. APG provides implementation guidance. Identify adopted normative requirements separately from guidance. Claims of WCAG conformance MUST also satisfy the applicable requirements for complete pages, complete processes and other relevant criteria. Passing a representative sample of pages cannot establish site-wide conformance. [A11Y](#ref-a11y), [ARIA](#ref-aria), [WCAG](#ref-wcag).

An independent authority approves the initial behavioral or visual baseline. Regression comparisons bind the prior approved baseline and current candidate. Without an existing baseline, produce evidence through initial acceptance. Automatically creating a baseline cannot justify a claim of “no regression.” Baseline updates, reductions in scope and exclusions require prior independent approval. Reducing the denominator after failure MUST NOT automatically increase the completion rate. Apply S12 to required evidence slots and legitimate reuse of original evidence. Preserve the meaning of `not_run`. No separate UI rule permits an empty pass.

**Mandatory verification boundary.** UI assertions first establish the target origin and route, object, current business state and completeness of collection. A designated negative example MUST still reach the business state under test. A check requiring normal operation cannot pass on a login page, an error shell or an empty page. Before confirming that a previous error has disappeared, the check SHOULD show that the corresponding error was actually triggered. Map these prerequisites and the healthy, negative and recovery controls to the existing A27. Ordinary commits need not each run all products. Under O11, dasops supplies template fields and references. The standard checker verifies unique ownership of each requirement and the strength and mappings in Appendices D and H. Cadence C11 consumes the protected acceptance plan, actual assertions from the restricted UI runner and required human judgments. The candidate MUST NOT modify the driver, approved baseline or acceptance denominator. Bind behavioral evidence to the actual build, environment, test account scope, state data, design and token baselines and originating run. Selectors, screenshot counts, self-assessment scores or success text on the page alone cannot satisfy these behavioral obligations.

<a id="s17"></a>
### 13.17 Algorithm evaluation, sealed data and eligibility for claims

For ordinary evaluations, record data use, known exposure, protocol and candidate identity. Continue using public regression data. A new sealed evaluation claim MUST establish that development principals cannot access private evaluation inputs or secret scoring materials. The candidate execution domain MAY receive only the inference inputs approved by the protocol. It cannot access labels, answers, unauthorized holdouts or secret scoring materials. Separate the candidate execution domain from the scoring domain. The scoring domain executes no candidate code and performs no arbitrary object deserialization. Public scoring formulas need not all be confidential. The protocol defines which materials are secret and require protection.

The candidate domain receives only bounded evaluation inputs permitted by the protocol. This grants no access to labels, hidden scoring rules or the entire holdout. Candidate results enter the scoring domain through a size-limited output contract with no code semantics. The candidate cannot specify an arbitrary destination. Private inputs, raw predictions, logs, caches and restricted reports MUST NOT flow back to development identities.

Split data before stateful fitting. Declare exceptional transductive settings in advance. Freeze the code, model, Prompt, dependencies, preprocessing, protocol, scorer and feedback rules before the first release of private input. Maintain persistent budget attribution across sessions, aliases, accounts and Runners. If the execution outcome is unknown, a retry MUST NOT be presumed budget-neutral.

The protected control plane determines the budget principal from actual control over development or submission. A new account reported by the client cannot reset a budget. Atomically reserve the applicable allowance before disclosing any private input or data-dependent feedback for the first time. The preapproved feedback contract covers retries, failure types, exit codes, timing and size information and completion gate decisions whenever they convey data-dependent information to developers. The system MUST NOT output arbitrary candidate strings or per-sample debugging materials. Metric precision, error categories, release counts and channels SHOULD be bounded. Only feedback specified in the protocol is permitted. Absence of raw data downloads cannot establish zero information leakage. Separate the development control plane from private run caches and logs by identity and data domain. Execution environments MUST NOT be reused after incomplete cleanup.

Keep EvalReport as a bounded summary with references. Add stable identities and digests for the protocol, scorer, dataset and full report. Prefer mapping to the existing `dataset` and `artifacts.fullReportRef` fields over adding synonymous datasetRef/reportRef fields by default. Distinguish metric attainment, release decisions, report validity and eligibility to claim that data were unseen. After contamination, append a disposition and retain the facts as of evaluation time.

Assurance of budget principal mapping extends only to registered, independently approved control relationships. New accounts and unknown control relationships await approval before receiving any new sealed evaluation budget. Identity migration preserves the original budget lineage. Automatic detection of all hidden account relationships on the Internet is outside this guarantee. Issuing and consuming domains MAY read restricted evidence under authorization. The development domain receives only approved feedback. Data digests, object existence, diagnostic errors and download interfaces all follow the S13 boundaries on reading and disclosure.

**Limits on claims from evaluation results.** Effective isolation, bounded budgets and reproducible scoring alone do not establish statistical validity, differential privacy, absence of indirect sample use for selection or model generalization. Ordinary test sets MUST NOT be used for fitting, feature selection, estimation of preprocessing statistics or result-driven tuning. In cross-validation, fit stateful preprocessing within the training fold under the approved split. The actual data and claims determine temporal and subject-grouping constraints. [EVAL-PRACTICE](#ref-eval-practice).

Before results are available, the protocol determines the denominator, treatment of failures, timeouts and missing samples, aggregation, repeated runs and permissible claims. Never silently remove failed samples from a metric denominator. Report a distinct status when a metric cannot be computed. Do not invent a zero or passing value as a placeholder. If developers select the next candidate using holdout feedback, subsequent results cannot retain the “independently unseen” label. Existing research gives guarantees for holdout reuse under specific mechanisms and assumptions. This edition neither implements nor certifies such algorithms. A limited number of ordinary scoring runs does not automatically provide equivalent guarantees. [ADAPTIVE-EVAL](#ref-adaptive-eval). Keep all prior feedback history and judge new claims according to actual exposure and the applicable protocol.

**Mandatory verification boundary.** Cadence validates contracts, qualifications and run attestations. The evaluation deployment enforces IAM, file and network controls, feedback restrictions and budgets. Passing static tool checks cannot substitute for actual isolation testing. Older reports remain readable. They MUST NOT qualify for sealed evaluation without the new evidence.

<a id="s18"></a>
### 13.18 Metadata, version sources and migration of existing artifacts

Document status still uses `draft | active | frozen | deprecated`. Change, Task and execution phases remain independent. VERSION is the single authoring source for the standard edition. Manifests, indexes and reports read that value and check consistency. Retain old versions in historical snapshots and fixtures. Avoid repository-wide replacement.

Declare consumer capabilities, input contracts, output contracts, adoption targets and conformance qualifications separately. Deploy new readers before activating new writers. An optional field alone does not ensure compatibility with an old reader. Preserve original values, digests, provenance and gaps when migrating historical data. Never fabricate missing evidence. The control plane pins the minimum policy and tool versions for governed targets. An Agent cannot downgrade them by editing the repository.

Assess format compatibility separately from current security authorization. Continue to interpret valid historical data within the support window according to its original meaning. A compatibility commitment MUST NOT restore protected execution permissions to an older executable tool that has been revoked or has a blocking vulnerability. Older objects MAY serve as isolated diagnostic inputs. They cannot force a new target to relax identity requirements, parsing resource limits or minimum controls.

When modifying or rolling back files, the expected-content check and actual replacement MUST occur within the same non-bypassable modification boundary. Internal tool locks, a journal and a single atomic rename cannot exclude parties that retain direct editing access to the target. A reference path MAY generate a separate version tree from a protected baseline and conditionally switch a protected reference after verification. In-place modification MUST establish control over the relevant files, directory entries and existing write capabilities, then recheck the preimage/postimage and maintain that control through commit. If this boundary cannot be established, output only a new candidate or diff and preserve the user’s current content. Checking before overwriting does not establish a safe transaction.

The read-only commitment for inventory, diagnostics and dry-run operations at governed entry points applies to the business state under analysis. Explicit plan or diagnostic artifact output MUST have separate, bounded write permission. By default, return output through an unprivileged client or create new objects in an approved artifact area isolated from the analyzed content. Output paths MUST NOT overwrite source code, tasks, locks, policies, Git metadata, caches or existing user files. Check the target against actual directory and object identities before publishing in a way that cannot overwrite existing objects. If the location or permission is invalid, return only an error or a controlled result reference. Never fall back to executor privileges for a write. If artifact generation fails, do not proceed to apply or rollback. Automatic inclusion of the output directory in a scan cannot change the candidate decision.

**Versions and channels.** The first trial release target is `1.5.0-beta.1`. Necessary public fixes increment the beta number. Once the trial and formal release gates are met, release `1.5.0` directly. The [release lifecycle](#release-lifecycle) is the sole source for the detailed rules. `1.5.0+beta.1` uses build metadata. The Git tag prefix `v` is also outside the `standardVersion` value. [SEMVER](#ref-semver). A string field in an older manifest gives no assurance that its consumers can parse beta versions correctly. Verify scripts, schema dispatchers, images, locks, indexes and installers separately. The existing gate cadence `pre_release` retains its original meaning of check frequency and confers no release or adoption authority.

Record the DAS standard target, dasops/Cadence package versions, exchange protocol versions, release channel and deployment qualification separately. Tools retain independent version sequences. The support matrix binds exact targets and artifact digests. Tools MUST NOT skip compatibility assessment of their own public interfaces to match the standard’s version number. Each new obligation, existing ID or anchor, CLI or schema change and support window receives a compatibility determination. For a breaking change to a public contract with a SemVer commitment, maintainers MUST preserve a compatible interface, provide a versioned new interface or increment the major version under that contract’s rules. A prerelease label or the term “new edition” cannot waive existing compatibility commitments. DAS formal version policy and public governance statements SHOULD reflect that determination. The ability of older projects to stay pinned to 1.4 alone cannot establish that all of 1.5 is a compatible minor release.

**Release package activation.** A controlled update jointly checks provenance, the approved channel, the support matrix for standards, tools and protocols, the complete digest closure, trust state and protected update generation. No valid new activation can be assembled from images or tags with matching names, individually signed packages from different generations, a top-level version change alone, replay of an older approved package or expired metadata. The initial implementation MAY use protected local locks and a state service to implement version and digest binding, expiry and rollback protection based on TUF. A full TUF service is optional. [TUF](#ref-tuf). Offline verification of an older package establishes only its historical content. New activation requires current authorization. Roll back business code with a new approved activation transaction. Retain the rollback protection floor, deduplication state, budgets and audit history. Control plane history cannot be rolled back.

**Mandatory verification boundary.** Check metadata generation and schema dispatch. Test old and new readers and writers and governed downgrade prevention. Report explicit failures for malformed formats, unknown versions and unsupported capabilities. Do not silently normalize security-critical inputs.

<a id="s19"></a>
### 13.19 Self-verification, reference deployment and release readiness for companion tools

The standard package contains the full text for offline use, module catalog, schemas, fixtures, migration mappings, coverage of clauses, rules and tools, and the reproducibly generated full view. The standard repository need not invent different checks to distinguish default from --full. Output MUST accurately list the checks executed.

Formal readiness of the companion tools requires standard self-checks, complete dasops and Cadence test suites, an exact support matrix, a minimum reference deployment and applicable joint acceptance under A01–A32. Issue separate evidence for content, tools and deployment. Formal DAS `1.5.0` release and the corresponding formal tool support claims MUST jointly meet the frozen gates. Until then, candidate content packages with explicit capability limits MAY be distributed independently. Each product MUST still complete adoption-level verification. The general authorization incident, revocation and recovery scenarios in A30 MUST NOT be marked inapplicable because there is no evaluation workload.

Release acceptance maps F01–F11, S/O/C responsibilities and A scenarios item by item. Maintain separate denominators for normative content, tool implementation, reference deployment and adoption by individual projects. The conditional nature of F06–F08 allows projects without the corresponding business capabilities to establish inapplicability. The official companion tools cannot skip frozen contract consumption and control implementation because they lack their own HTTP, UI or sealed evaluation workloads. Use minimum controlled HTTP, UI and sealed evaluation samples to establish each support commitment. Neither a full business platform nor deployment of those samples by every adopting project is required. Use unsupported for an environment, adapter or action combination that lacks support. It cannot replace delivery of an entire frozen capability.

A formal adoption determination MUST bind the adopting party, exact standard and tool artifacts, deployment configuration, protected target, facts and policy, applicable scope and evidence validity interval. It establishes conditions only for the recorded scope and time. It cannot confer permanent trust. Stop affected actions if drift in identity, isolation, target protection, trust roots or relevant runtime materials affects a control. Resume only after trusted impact analysis and necessary reverification. Each new protected action still checks current authority individually. A passing reference deployment or a single adoption approval cannot replace that check.

**Executable gates for the verifier itself.** Security and release decisions MUST use explicit checks and failure propagation that remain effective in supported execution modes. `assert`, debug logs and contract checks that an optimizer can remove cannot serve as the sole gate for authorization, digests or closure. In DAS Standard 1.4.0, `scripts/verify` used Python `assert` to check versions, paths and digests. Python optimization can remove those assertions. [VERIFY](#ref-verify), [PY-ASSERT](#ref-py-assert). Implementations SHOULD use explicit conditions with exceptions or nonzero exits, restrict the governed launch environment and cover negative cases for optimization, environment injection and unsupported runtime arguments. Manage development assertions in test frameworks separately from production rejection of untrusted inputs.

The verification entry point reports final success only after all required substeps finish and the complete report and required artifacts have been written successfully. Stage logs MUST identify the stage. They cannot emit an early PASS that a consumer could interpret as completion of the entire chain. Wrappers propagate subprocess, pipeline and report-write failures correctly. Consumers verify the actual report and execution chain under S12. A search for PASS in console output cannot determine release.

Beta package distribution, controlled trials and formal release follow the lifecycle in section 13.21. Standard content MAY be read, distributed and verified independently. The formal release gate for official companion tools still requires joint acceptance against the frozen scope. The technology-neutral semantics of the standard allow other implementations to provide equivalent evidence. Adopting projects need not deploy a specified tool or business product to understand or implement the standard. The public README, compatibility matrix and release governance MUST explain this division of responsibilities and remain consistent with the standard.

**Retrievability of final release materials.** The standard release entry point assigns distinct identities to the exact source revision, rebuildable content and actual distributed archive. Automatically generated source archives on a hosting platform can retain their content while producing different compressed bytes. Approved immutable releases and prereleases SHOULD be archived independently and distributed as fixed assets or stored in an artifact store with equivalent byte guarantees. [RELEASE-ASSETS](#ref-release-assets). Automatic source archives MAY support controlled retrieval and source inventory checks. A commit URL alone cannot guarantee permanent retrieval of the same archive hash. Keep additional signatures and attestations outside the package or bind them under the existing structure without self-reference.

First prepare an inactive staging area or draft. Check all required assets and their actual downloaded bytes before making the release visible through the authorized entry point. On platforms supporting immutable releases, attach all required assets before publication. Otherwise use equivalent protected storage and an activation entry point. After release, read back the platform receipt and full asset set. Verify that no asset is missing, each named package is correct and no concurrent replacement occurred. Reconcile an unknown outcome under the same action identity. Never record a partial release as complete success. Preparation belongs to the same release action plan and introduces neither another standard version nor a separate governance system.

**Mandatory verification boundary.** The release entry point checks actual artifact digests, provenance, the support matrix, test coverage and all hard-stop conditions. Reject formal readiness for companion tools if a required gate lacks a result, a known bypass remains unfixed or evidence comes from a different candidate.

The formal release package MUST be the exact artifact generated from the verified candidate and checked against it. Even a change confined to version or packaging identity requires rechecking the top-level digest, locks, manifest and issuance. Do not directly attach the top-level attestation of a prerelease to a formal release with different bytes. Valid evidence for unchanged subartifacts MAY be reused under protected impact analysis. Release signatures MUST NOT require a package to embed its own final archive digest, which would create a self-reference in the release closure.

<a id="shared-contracts"></a>
### 13.20 Shared contracts and protected decisions

This section defines common implementation semantics for S09–S14. Before an exchange object enters formal use, it MUST have a schema, semantic specification, valid and invalid fixtures, error contract and producer/consumer interoperability tests. The semantic names in the table make no claim about current CLI or protocol support. The standard defines minimum semantics, the normative identity of exact contracts and compatibility obligations. Each schema or signature contract has a single governed authoring source. Official companion tools use the same governed protocol source. The release closure pins its version, digest and normative mapping. Each consumer uses the same contract. Other qualified implementations MAY implement that contract independently. An executable tool or an unpinned upstream branch MUST NOT become the normative authority. Alternative representations MUST use an explicitly approved lossless adapter to enter the same contract. They cannot bypass the exact schema or signature binding.

#### 13.20.1 Message responsibilities and authority to issue

| Object | Minimum binding | Authorized producer | Responsibilities the object MUST NOT assume |
|---|---|---|---|
| Approved fact or policy references and Bundle Resolution | Scope, provenance, approval, digests of the standard, rules, facts and policy, target, unknown/conflict | The authorized control plane approves facts. A protected resolver computes the Bundle. | Scan results cannot approve themselves. A derived list cannot become the authoring source. |
| Change / Task Binding | Protected, non-reassignable Change and Task identities, state generation, task set, full taskKey, obligation digest, revision, cycle, target, required-for-action and approving principal | Protected governance approval entry point | An editable task list alone cannot establish current authority. Cancellation and supersession cannot count as success. |
| Action Decision | Specified principal, audience, scope and action, taskKey, candidate and target preconditions, plan and evidence references, digests of facts, policy and trust state, validity interval, bounded conclusion and reasons | Trusted Cadence decision chain | Grants no business permission, establishes no execution fact and cannot be reused as permission at a different stage. |
| Candidate Binding | Content closure digest, Task reference, source version, external materials and build provenance | Protected snapshot executor | Provides no proof of passing tests. Excludes future verification and completion records. |
| Action authorization | Initiating and current acting principals, audience, action, normalized resource and creation instance, taskKey, businessActionId, parameter digest, effective authorization dependencies, validity period, policy, authority epoch, authorization generation and shared allowance | Currently authorized policy or approval service | Cannot serve as an execution result or authorize actions outside the contract. |
| Verification Evidence | Exact candidate, approved acceptance and plan slots, actual run and attempt with original sources, denominator and aggregation, artifacts, tools, environment, results and currency | Trusted collection, decision and issuance chain | Grants no direct resource write permission. Raw candidate output cannot serve as a trusted assertion. |
| Action Receipt | Stable business action ID, immutable request fingerprint including the original initiating principal, actual executing principal and authorization reference, final resource preconditions, acceptance, dispatch and commit stages, execution outcome, trusted ordering and side effect status | Actual protected resource execution point | Cannot authorize a new action. A timeout cannot establish non-execution. |
| Integration Receipt | Source candidate, actual integration candidate, verification of the latter, target, versions before and after commit and action ID | Protected integration entry point | An old branch name or a prepared state cannot establish integration. |
| Completion record | taskKey/revision/cycle, parent Change and state preconditions, applicable verification, integration and responsibility evidence, current policy and completion uniqueness key | Protected completion entry point | Cannot change the original outcome or serve as indefinite current permission. |

All security objects distinguish `contract identity`, schema identity, message purpose and scope. Formal wire contracts MUST precisely specify required and optional fields, defaults, time and generation types, message sizes, digest algorithms, signature coverage and error behavior. Identifiers, times and budgets cannot rely on implicit numeric conversions that risk losing precision. Map what the existing Cadence envelope can carry directly. Use an explicit new contract identity for anything it cannot carry losslessly, preserving read and write commitments for existing schemas.

#### 13.20.2 Independence of decisions and results

The original verify report retains its existing outcome. A separate governed decision states whether a specific action is permitted. Both approval and denial require machine-readable reasons. Reasons for denial include missing authorization, context mismatch, unmet acceptance criteria, missing required evidence, changed preconditions, unsupported capability, unavailable trust state or unknown external outcome. Unknown, erroneous or missing information cannot default to permission. The v1 decision formats for general, analysis and version actions are closed. The trusted issuer records the reason outside the payload and links it to the decision using both `decisionId` and the digest of the decision payload (`decisionDigest`). The `verificationEvidenceDigest` identifies verification evidence. It cannot substitute for the decision digest or the reason. For example, when checking decision `D1`, the reader accepts a reason from a trusted record only if both the ID and digest match. The reader reports insufficient evidence if the reason is missing, its source is untrusted, the ID is `D2` or the ID matches but the digest differs.

A Decision determines action eligibility in the exact context. Record it separately from the original report outcome. When an applicable clause or the approved plan requires overall verification success, a failed report still blocks the action. Errors, unknown and unsupported produce explicit denial reasons and no implicit permission. A Decision permitting only candidate submission cannot be used to integrate, complete, close or release. Before the actual action’s linearization point, the resource entry point reauthenticates the current caller, obtains independent valid authorization and rechecks the Decision’s purpose, audience, taskKey, candidate, normalized resource, target version and generation, parent and child states, policy, effective authorization dependencies and validity of required evidence. If relevant facts change after the snapshot read, obtain a new decision or establish equivalence under protected rules. Checking the prior Decision’s signature and expiry alone is insufficient to proceed.

For minimum zero-trust controls, enforcement mechanisms and empirical evidence MUST substantiate actual rejection, isolation and tamper resistance. A human signature cannot substitute for them. Independent authorized review MAY satisfy qualitative obligations such as design quality or requirements trade-offs. The review record MUST identify the scope, candidate, obligation, decision and validity period. Where engineering exceptions are allowed, preserve the original failure and exception separately. The protected decision states the limits of the exception. Do not mark the result as an unconditional full pass.

#### 13.20.3 Protected completion sequence

```text
Current control plane → Approve Task, facts and acceptance criteria
                      → Pin source candidate C
                      → Materialize actual integration candidate I on target baseline B
                      → Verify I (valid partial evidence for C can be reused under protected rules)
                      → Recheck current Change, Task and target preconditions and the action decision
                      → Recheck independent authorization, budget and generation and record stable business action intent
                      → Commit through target entry point CAS(B → I) or an equivalent non-bypassable mechanism
                      → Record the actual Integration Receipt
                      → Check current task and policy and commit Completion exactly once
                      → Generate a non-authoritative status projection
```

Tasks that require no integration use the preapproved completion branch. If integration succeeds but persistence of completion fails, recover using the action ID and trusted target history. Record only the missing facts needed to establish actual completion. Do not repeat integration. If eligibility conditions are still unmet, retain the integrated but incomplete state. Detect ABA-style target rollback or replay through a protected target generation or an equivalent transaction sequence that cannot be rolled back. Comparing a branch value that can return to its earlier value is insufficient.

<a id="release-lifecycle"></a>
### 13.21 Beta prereleases, controlled trials and formal release

This section defines the F10/F11 delivery lifecycle, `1.5.0-beta.1 → subsequent 1.5.0-beta.N as needed → 1.5.0`. In this project N is a positive integer starting at 1 and increasing, written in decimal without leading zeros. Publish a subsequent beta only when trial users need new release artifacts. Discussions, documentation edits and source commits do not individually trigger releases. Neither alpha nor RC is required. Distinguish proposals, development commits and actual releases. This document does not establish that any version has been released or has passed deployment acceptance.

#### 13.21.1 Release identity and admission to use

| Object or state | Identity and minimum conditions | Conclusion the evidence MAY support | Limits on protected use |
|---|---|---|---|
| Development and planning for the beta target | The first proposed release target is `1.5.0-beta.1`. Pin commits and digests for each tested source, build, contract and configuration. Identify gaps. | Design, self-check or isolated experiment results for that exact input | Keep capabilities disabled if applicable Z01–Z12 controls are missing. Allow only approved read-only analysis or isolated experiments without real privileges. |
| First releasable beta | The intended F01–F11 semantics, trial exchange contracts and corresponding implementations are complete. The three-repository trial combination, open-source reference execution chain and minimum domain samples run. No unresolved hard stop affects any action proposed for activation. | Actual support scope and approved trial results for `1.5.0-beta.1` | Enabled paths have applicable controls and admission evidence. Unsupported environments and combinations remain disabled. Formal readiness cannot be claimed before meeting the trial exit criteria. |
| Subsequent beta as needed | Fix scope, compatibility impact, migration, rollback and evidence reuse have been assessed. Full new-package self-checks, affected tests and admission approval are complete. | Limited conclusions for that exact `1.5.0-beta.N`, retaining prior issues and trial records | Preserve the original package. Approve installation and activation independently. A new number cannot automatically clear incidents, budgets, actions awaiting reconciliation or evidence gaps. |
| Formal `1.5.0` | All formal gates for this edition, applicable A01–A32 checks, verification across the three repositories and reference deployment, trial exit, final compatibility determination, final package verification and independent release approval are complete. | Support for the formal standard and verified tool combination. Individual projects supply separate adoption evidence. | Check current authority for each action. A formal version number confers no permanent trust. |

This project defines the delivery gate for the first beta. SemVer does not determine project maturity. While capabilities are incomplete during development, remain unpublished. A beta label MUST NOT be used to claim support for unimplemented capabilities. Formal acceptance still covers the original frozen denominator. Prerelease self-checks cannot replace it.

**Exact selection and version comparison.** An authorized party explicitly selects the prerelease channel. Projects pinned to 1.4 do not migrate automatically. Parse DAS versions under SemVer, with `beta.2 < beta.10 < 1.5.0`. Implementations MUST NOT sort versions as ordinary strings or strip suffixes. `+beta.1` denotes build metadata and cannot express the same prerelease precedence. [SEMVER](#ref-semver). Assess version precedence, package manager matching ranges and resource authorization independently. The protected entry point checks the approved target, source, actual package digest, support matrix, protocol and current trust. Reject new uses of a future beta outside verified support relationships. A common `1.5.0` prefix alone cannot justify acceptance.

**Release immutability and necessary fixes.** Every published `1.5.0-beta.N` and formal release has a fixed binding to its package, manifest and tag. Bytes at the same exact coordinates MUST NOT change. A retransmission or mirror MUST match the original package at those coordinates byte for byte. Identical content MAY be reconciled under idempotency rules. When publicly delivering a corrected package, assign the next unused beta number, reverify and publish, retaining the original package and events. Do not reuse a published number after failure or revocation. For controlled development revisions that need no public release, conduct trials using exact commits, digests and approvals. Clearly mark them as unpublished. A matching version string cannot justify overwriting any published object.

**Compatibility and state migration between betas.** Specify support for readers, writers, schemas, protocols, deployments and storage at each transition. A beta label does not waive existing compatibility commitments. For a genuinely incompatible experimental change, version the exchange contract and provide an explicit migration or rejection. Implementations MUST NOT change semantics under the same schema identity. Before an upgrade, verify the new artifacts and migration plan, then switch within the protected boundary. State stores follow the transaction, backup and recovery requirements in S13. Code rollback cannot undo authorization revocations, budget history, business action deduplication, Completion or audit history. If older tools cannot read new state, use an approved recovery or forward-fix path. Do not force activation of an older writer.

**Standard and package version numbers.** Manage the DAS adoption target, dasops/Cadence release versions, protocol versions and deployment generations separately. Python packaging rules accept beta spellings with separators and normalize them. For example, `1.5.0-beta.1` can parse as `1.5.0b1`. [PY-PACKAGING](#ref-py-packaging). Tool packages use valid normalized versions for their ecosystem. The DAS target field retains the approved SemVer representation. Different numbers are allowed and the three repositories need not increment together. The support matrix links exact versions and digests. Successful package parsing does not establish standard support or protected authorization. SemVer build metadata rules MUST NOT be applied directly to PEP 440 local version comparison.

#### 13.21.2 Trial plan and exit criteria

Trials reuse existing Change/Task records, check plans and deployment records. Approve the acceptance denominator before results are available. When adjusting it, preserve the original plan, failures and impact assessment. No parallel approval system is added.

| Plan information | Details the plan MUST specify |
|---|---|
| Exact subject | Beta number or explicitly unpublished revision, source and content digests, artifacts and protocols across the three repositories, runtimes, adapters, system configuration, policy, trial principals and scope of resources and data |
| Coverage denominator | Common protected execution chain and minimum companion HTTP, UI and sealed evaluation samples. Establish domain applicability separately for each adopting project. Specify how to count business cycles, normal successes and state transitions. |
| Observation arrangements | Predetermine the observation window, effective workload, concurrency, failure and recovery scenarios, acceptable non-security defects and performance range. Days of inactivity cannot replace actual coverage. |
| Upgrades and recovery | Installation and activation across necessary betas, old and new consumers, state migration, code rollback, revocation, target contention, process and system failures and backup checks. Identify the exit procedure and owner. |
| Evidence and issues | Original runs, candidate and plan identities, failures, retries, incidents, N/A approvals, fixes, affected reverification and mapping of reused evidence. Disclose external information under S13. |
| Stops and approvals | Hard stops disable affected paths. Unclear impact blocks the relevant qualification. An independent authorized party approves continued trials and formal release. |

No uniform trial duration or business score threshold applies. Formal release requires completed observation conditions and actual coverage, passage of all applicable mandatory acceptance checks, valid evidence of compatibility, migration and recovery, and closure of hard-stop issues. Neither silence, a long period without changes nor a single passing CI run can satisfy these conditions on its own. If only the first beta exists and the conditions have been met, formal release MAY proceed directly. No subsequent beta count is required.

After a fix or configuration change, use trusted impact relationships to determine whether previous run evidence and observation coverage remain valid. If the impact is unclear, reuse neither previous run evidence nor prior observation coverage. A clearly unrelated text correction need not trigger a full rerun of all business workflows. Changes to security boundaries, failure handling, runtime fixes or critical version adaptations require renewed coverage of relevant rejection tests, positive controls, recovery and observation. Subsets that passed independently on different implementations MUST NOT be combined to represent a final deployment that never underwent joint acceptance.

#### 13.21.3 Binding evidence to final artifacts

Formal `1.5.0` creates a new immutable release identity. It MAY use verified beta content and development revisions that have completed the necessary reverification. Before release, check final inputs, outputs, tool support and deployment relationships item by item. Only evidence for unchanged subartifacts that still meets the approved plan, provenance and validity requirements MAY be reused. When versions, manifests, indexes, locks, signatures or installation metadata change, recheck the final package closure and top-level evidence. Never attach a beta package’s top-level signature to different bytes.

Release metadata records the standard target, channel, source revision, tool and content digests, status and basis of issuance. Append a protected receipt outside the package for the actual release event, binding the previously sealed package, target and platform result. Implementations MUST NOT write the time back into the package after the event and change verified bytes. Existing `releasedAt` values retain their original contract value and precision. New mappings distinguish the date declared inside the package from the actual external event. Planned dates, source commit times and `SOURCE_DATE_EPOCH` cannot substitute for the time on the actual release receipt. [RELEASE-TIME](#ref-release-time). Express document status, gate cadence, version channel and deployment qualification separately.

Platform prerelease and latest flags, titles and descriptions serve only display and discovery. Clearing a prerelease checkbox does not produce formal `1.5.0`. An authorized incident notice leaves the published package, tag binding and original receipt unchanged. [RELEASE-ASSETS](#ref-release-assets). Accept downloads, installation and activation separately. Historical signatures or trial success do not automatically become a new formal adoption record. Incident response and business rollback preserve the current security floor and historical ledger.

#### 13.21.4 Decision sequence at the release entry point

1. Read the independently approved exact target, channel and support matrix for this release. Permit an approved `1.5.0-beta.N` or formal `1.5.0`. Check number allocation, compatibility determination and stage admission. Reject unauthorized target changes by an Agent.
2. Verify final artifacts, source commits, dependency closure, relationships among the three repositories and protocols, and current trust. Confirm that no published coordinates will be overwritten. Packages from different betas MUST NOT be mixed.
3. Check all slots in the approved plan for this target, including observations. Verify the evidence of actual execution or approved reuse for each slot. Also check trial coverage and hard-stop issues. A formal target meets all formal gates. Keep unexecuted checks as `not_run`.
4. Recheck release identity, authorization, budget, target generation and durable intent. Use a stable action key for each step of staging or drafting, uploading assets and publishing the final release. After release, read back the complete artifacts and append the actual receipt. If the outcome is unknown, reconcile the original action without resending under a new key.
5. Each project checks the final package against its own actual deployment before receiving a scoped adoption determination. Subsequent changes, revocations and individual actions remain subject to the original controls.

#### Informative references

These links identify mechanisms; they are not dynamically loaded normative rules or proof of a deployment.

<a id="ref-a11y"></a>
- **A11Y**: [WAI: Selecting Web Accessibility Evaluation Tools](https://www.w3.org/WAI/test-evaluate/tools/selecting/); [Appendix D](https://raw.githubusercontent.com/AzzCraft/das-standard/cd4398f6df5574813f40bb7ab62404a31ed38b50/appendices/appendix-d-ui-spec-appendix-template.md); [Appendix H](https://raw.githubusercontent.com/AzzCraft/das-standard/cd4398f6df5574813f40bb7ab62404a31ed38b50/appendices/appendix-h-ui-design-review-checklist.md)
<a id="ref-adaptive-eval"></a>
- **ADAPTIVE-EVAL**: [Dwork et al.: Generalization in Adaptive Data Analysis and Holdout Reuse, 2015](https://arxiv.org/abs/1506.02629); [Author’s overview](https://www.cis.upenn.edu/~aaroth/reusable.html)
<a id="ref-archive-safety"></a>
- **ARCHIVE-SAFETY**: [Python tarfile: Extraction filters and Hints for further verification](https://docs.python.org/3/library/tarfile.html#extraction-filters)
<a id="ref-aria"></a>
- **ARIA**: [WAI-ARIA APG: Dialog Modal Pattern](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/); [WAI-ARIA 1.2](https://www.w3.org/TR/wai-aria-1.2/)
<a id="ref-artifact-durability"></a>
- **ARTIFACT-DURABILITY**: [Linux fsync(2)](https://man7.org/linux/man-pages/man2/fsync.2.html); [rename(2)](https://man7.org/linux/man-pages/man2/rename.2.html)
<a id="ref-async-cancellation"></a>
- **ASYNC-CANCELLATION**: [Python 3.13 asyncio task documentation](https://docs.python.org/3.13/library/asyncio-task.html); [asyncio exceptions](https://docs.python.org/3.13/library/asyncio-exceptions.html); [concurrent.futures](https://docs.python.org/3.13/library/concurrent.futures.html)
<a id="ref-ci-checks"></a>
- **CI-CHECKS**: [GitHub: Troubleshooting required status checks](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks); [About status checks](https://docs.github.com/en/pull-requests/reference/status-checks)
<a id="ref-ci-security"></a>
- **CI-SECURITY**: [GitHub Actions Secure use reference](https://docs.github.com/en/actions/reference/security/secure-use)
<a id="ref-clock-semantics"></a>
- **CLOCK-SEMANTICS**: [Linux Kernel: ktime accessors](https://www.kernel.org/doc/html/latest/core-api/timekeeping.html)
<a id="ref-dsse"></a>
- **DSSE**: [Protocol 1.0.2, 2024-05-10](https://github.com/secure-systems-lab/dsse/blob/master/protocol.md)
<a id="ref-eval-practice"></a>
- **EVAL-PRACTICE**: [scikit-learn: Common pitfalls / Data leakage](https://scikit-learn.org/stable/common_pitfalls.html#data-leakage)
<a id="ref-git-snapshot"></a>
- **GIT-SNAPSHOT**: [Git archive: ATTRIBUTES](https://git-scm.com/docs/git-archive#_attributes); [Git: SECURITY](https://git-scm.com/docs/git#_security)
<a id="ref-http-digest"></a>
- **HTTP-DIGEST**: [RFC 9530 §§2–3, 6.4–6.5, Appendix A](https://www.rfc-editor.org/rfc/rfc9530.html); [RFC 9110 §14 Range](https://www.rfc-editor.org/rfc/rfc9110.html#section-14); [§15.4.5 304](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.4.5)
<a id="ref-http-early-data"></a>
- **HTTP-EARLY-DATA**: [RFC 8470 §§3–6](https://www.rfc-editor.org/rfc/rfc8470.html); [RFC 8446 §8](https://www.rfc-editor.org/rfc/rfc8446.html#section-8)
<a id="ref-http-framing"></a>
- **HTTP-FRAMING**: [RFC 9112 §§2–3, 6, 11](https://www.rfc-editor.org/rfc/rfc9112.html); [Crystal HTTP::Server parsing discrepancy advisory (2026-05-26)](https://crystal-lang.org/2026/05/26/http-request-smuggling-vulnerability-in-http-server/)
<a id="ref-http-semantics"></a>
- **HTTP-SEMANTICS**: [RFC 9110 §13.1.1 If-Match](https://www.rfc-editor.org/rfc/rfc9110.html#section-13.1.1); [§13.2.1 Precondition evaluation](https://www.rfc-editor.org/rfc/rfc9110.html#section-13.2.1); [§15.3.3 202 Accepted](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.3.3)
<a id="ref-json-runtime"></a>
- **JSON-RUNTIME**: [Go 1.25.0 encoding/json documentation](https://pkg.go.dev/encoding/json@go1.25.0); [Pinned source code](https://raw.githubusercontent.com/golang/go/go1.25.0/src/encoding/json/decode.go)
<a id="ref-jwt-bcp"></a>
- **JWT-BCP**: [RFC 8725 §§3.1–3.12](https://www.rfc-editor.org/rfc/rfc8725.html#section-3)
<a id="ref-log-data"></a>
- **LOG-DATA**: [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html); [Cross Site Scripting Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)
<a id="ref-man"></a>
- **MAN**: [Standard manifest](standard_manifest.json)
<a id="ref-mount-topology"></a>
- **MOUNT-TOPOLOGY**: [Docker bind-mount documentation](https://docs.docker.com/engine/storage/bind-mounts/)
<a id="ref-oas"></a>
- **OAS**: [OpenAPI Specification 3.1.1](https://spec.openapis.org/oas/v3.1.1.html)
<a id="ref-oci-identity"></a>
- **OCI-IDENTITY**: [Image Index](https://github.com/opencontainers/image-spec/blob/v1.1.0/image-index.md); [Descriptor](https://github.com/opencontainers/image-spec/blob/v1.1.0/descriptor.md); [Configuration](https://github.com/opencontainers/image-spec/blob/v1.1.0/config.md)
<a id="ref-opa"></a>
- **OPA**: [Policy Language: Errors](https://www.openpolicyagent.org/docs/policy-language#errors)
<a id="ref-process-arguments"></a>
- **PROCESS-ARGUMENTS**: [OWASP OS Command Injection Defense Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/OS_Command_Injection_Defense_Cheat_Sheet.html); [Python 3.13 subprocess documentation](https://docs.python.org/3.13/library/subprocess.html#security-considerations)
<a id="ref-py-assert"></a>
- **PY-ASSERT**: [Python Language Reference §7.3](https://docs.python.org/3.13/reference/simple_stmts.html#the-assert-statement)
<a id="ref-py-packaging"></a>
- **PY-PACKAGING**: [Python Packaging: Version specifiers](https://packaging.python.org/en/latest/specifications/version-specifiers/)
<a id="ref-pytest-discovery"></a>
- **PYTEST-DISCOVERY**: [pytest plugin loading order](https://docs.pytest.org/en/stable/how-to/writing_plugins.html#plugin-discovery-order-at-tool-startup); [Plugin management](https://docs.pytest.org/en/stable/how-to/plugins.html); [verify script](https://raw.githubusercontent.com/AzzCraft/das-standard/cd4398f6df5574813f40bb7ab62404a31ed38b50/scripts/verify)
<a id="ref-pytest-outcomes"></a>
- **PYTEST-OUTCOMES**: [pytest skip/xfail, strict and run parameters](https://docs.pytest.org/en/stable/how-to/skipping.html)
<a id="ref-python-build"></a>
- **PYTHON-BUILD**: [PEP 517](https://peps.python.org/pep-0517/); [pip Build System Interface](https://pip.pypa.io/en/stable/reference/build-system/); [pip install / dry-run](https://pip.pypa.io/en/stable/cli/pip_install/)
<a id="ref-release-assets"></a>
- **RELEASE-ASSETS**: [GitHub: Downloading source code archives](https://docs.github.com/en/repositories/working-with-files/using-files/downloading-source-code-archives); [Managing releases](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository); [Immutable releases](https://docs.github.com/en/code-security/concepts/supply-chain-security/immutable-releases)
<a id="ref-release-time"></a>
- **RELEASE-TIME**: [GitHub: About releases](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases); [Reproducible Builds: SOURCE_DATE_EPOCH specification](https://reproducible-builds.org/specs/source-date-epoch/)
<a id="ref-resource-id"></a>
- **RESOURCE-ID**: [RFC 7643 §3.1: Common Attributes](https://www.rfc-editor.org/rfc/rfc7643.html#section-3.1)
<a id="ref-retry-practice"></a>
- **RETRY-PRACTICE**: [AWS SDK retry behavior](https://docs.aws.amazon.com/sdkref/latest/guide/feature-retry-behavior.html); [Amazon Builders’ Library: Making retries safe with idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/)
<a id="ref-schema-2020"></a>
- **SCHEMA-2020**: [JSON Schema Validation, Draft 2020-12 published text](https://json-schema.org/draft/2020-12/draft-bhutton-json-schema-validation-01)
<a id="ref-seccomp-notify"></a>
- **SECCOMP-NOTIFY**: [Linux man-pages: seccomp_unotify(2), NOTES](https://man7.org/linux/man-pages/man2/seccomp_unotify.2.html); [Linux Kernel: Seccomp BPF/User notifications](https://docs.kernel.org/userspace-api/seccomp_filter.html)
<a id="ref-semver"></a>
- **SEMVER**: [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html)
<a id="ref-sigstore"></a>
- **SIGSTORE**: [Cosign: Verifying signatures](https://docs.sigstore.dev/cosign/verifying/verify/); [Sigstore threat model](https://docs.sigstore.dev/about/threat-model/)
<a id="ref-slsa"></a>
- **SLSA**: [Build requirements v1.2](https://slsa.dev/spec/v1.2/build-requirements)
<a id="ref-sql-transactions"></a>
- **SQL-TRANSACTIONS**: [Python sqlite3: connection context and transaction control](https://docs.python.org/3/library/sqlite3.html#how-to-use-the-connection-context-manager); [SQLite Isolation](https://www.sqlite.org/isolation.html); [SQLite BEGIN/transactions](https://www.sqlite.org/lang_transaction.html)
<a id="ref-sqlite-backup"></a>
- **SQLITE-BACKUP**: [SQLite Online Backup API](https://sqlite.org/backup.html); [WAL §1, §4](https://sqlite.org/wal.html)
<a id="ref-sqlite-durability"></a>
- **SQLITE-DURABILITY**: [SQLite PRAGMA synchronous](https://www.sqlite.org/pragma.html#pragma_synchronous); [WAL](https://www.sqlite.org/wal.html); [2021-07-08 discussion](https://sqlite.org/forum/info/d1a6bc7c4cd2baca)
<a id="ref-sqlite-integrity"></a>
- **SQLITE-INTEGRITY**: [SQLite CREATE TABLE](https://www.sqlite.org/lang_createtable.html); [Foreign Key Support](https://www.sqlite.org/foreignkeys.html); [ON CONFLICT](https://www.sqlite.org/lang_conflict.html)
<a id="ref-sqlite-wal-fix"></a>
- **SQLITE-WAL-FIX**: [SQLite WAL §11](https://sqlite.org/wal.html); [3.51.3 release notes](https://sqlite.org/releaselog/3_51_3.html); [Runtime version/source ID](https://sqlite.org/c3ref/libversion.html)
<a id="ref-sse-transport"></a>
- **SSE-TRANSPORT**: [WHATWG HTML: Server-sent events](https://html.spec.whatwg.org/multipage/server-sent-events.html)
<a id="ref-std"></a>
- **STD**: [Standard specification](SPECIFICATION.md)
<a id="ref-tuf"></a>
- **TUF**: [The Update Framework specification 1.0.19](https://theupdateframework.github.io/specification/v1.0.19/)
<a id="ref-ui-async"></a>
- **UI-ASYNC**: [React: useEffect data fetching example](https://react.dev/reference/react/useEffect#fetching-data-with-effects); [Synchronizing with Effects](https://react.dev/learn/synchronizing-with-effects)
<a id="ref-verify"></a>
- **VERIFY**: [DAS Standard 1.4.0 scripts/verify](https://github.com/AzzCraft/das-standard/blob/v1.4.0/scripts/verify#L154-L234)
<a id="ref-wcag"></a>
- **WCAG**: [WCAG 2.2: Conformance](https://www.w3.org/TR/WCAG22/#conformance); [Understanding Conformance](https://www.w3.org/WAI/WCAG22/Understanding/conformance)
<a id="ref-yaml-profile"></a>
- **YAML-PROFILE**: [YAML 1.2.2 specification](https://yaml.org/spec/1.2.2/); [PyYAML documentation](https://pyyaml.org/wiki/PyYAMLDocumentation); [PyYAML #165](https://github.com/yaml/pyyaml/issues/165)

#### Edition acceptance obligations (generated)

Effect: **normative**. Lifecycle: **draft / unpublished content candidate**.

This table defines which cases count toward acceptance. All 136 product cases remain **not_run** until protected evidence proves their actual outcomes. S labels refer to [the normative additions](modules/edition-1.5.en.md); O and C identify the responsibilities of the companion tools. Equivalent implementations must satisfy the same obligations. The case table must not be reduced to make a candidate qualify.

#### 2. Contract deliverables

Each object exchanged for formal interoperability MUST have one normative source, an exact schema, field semantics, failure behavior, positive and negative fixtures and consumer verification. Security-sensitive inputs also require fixed rules for actual JSON or YAML parsing and type binding. The names below identify responsibilities. They do not establish that a file or command exists in the current repository. Reuse existing contracts where they meet these requirements without loss. New mappings MUST NOT break existing consumers.

| Artifact family or interface | Primary definition | Production and consumption | Evidence for formal delivery |
|---|---|---|---|
| Standard Module catalog, requirement mapping and Bundle | S01–S03 | DAS defines these objects. Cadence resolves them. dasops consumes them. | Schema, dialect, configuration, closure, single-author mapping, three-valued outcomes, conflicts, engine errors, combination fixtures and generated views |
| Approved facts and policy references | S02/S09 | The control plane approves proposals from dasops. Cadence verifies them. | Binding to source, approval and target. Tests of actual control permissions and when changes take effect |
| Change / Task / Candidate Binding | S08/S11/S14, shared contracts | Protected governance and snapshot entry points produce bindings. Cadence and the integration and completion entry points consume them. | Full taskKey, proof against identity reassignment, retirement mappings, nonempty and unique values, parent-child relations, state generations, action table, narrow conditions for reversing administrative closure errors, original tree, materialization and output inventories, actual OCI child, platform and layer mappings, concurrency tests |
| Action Decision | S12, [shared contracts §13.20.2](modules/edition-1.5.en.md#shared-contracts) | Cadence decides for a fixed context. The resource entry point rechecks current preconditions. | Exact purpose, audience and action. Separate qualification from authorization and distinguish mandatory slots from observations. Check object instances and reject stale snapshots and cross-stage use |
| Action authorization and Action Receipt | S10/S13/S18, shared contracts | The authorization service approves. The actual resource entry point acts and issues a receipt. | Stable business action key, valid delegation, shared budget, normalized resource, creation instance, boundaries for dispatch, disclosure and revocation, ongoing reads, native preconditions, acceptance and terminal state, retries across layers, actual argv interpretation, asynchronous cancellation and uncertain results. For migration plans include preimage, postimage, the actual write boundary and read-only output permissions |
| Verification and issuance envelope | S08/S11/S12, shared contracts | Collection, assessment and issuance take place outside the candidate domain. Protected entry points consume the envelope. | Exact signing profile and original bytes, mutually exclusive token purposes, protected key resolution, trusted time, instance recovery, final CI gate, plan slots, native test status mapping, actual test resources and authority for initialization and cleanup, original run and cache provenance, durable artifact registration, HTTP digest byte domains and reassembly, raw data and safe presentation, historical checks and current eligibility, fixtures for backdating after compromise, revocation, freshness and replay |
| Integration / Completion records | S14, shared contracts | Each entry point issues its own record. | C→I mapping, target identities before and after the operation, CAS and generation, unique key, recovery and limited revalidation without reopening the task |
| New incremental text Reference Contract / transport | S05–S08 | Supported producers and consumers exchange data. Cadence verifies it. | Pointer, deltas, end-to-end resource and reconnect budgets, atomic watermark, transport and application termination, final digest and compatibility fixtures |
| HTTP declarations and normalized inventory | S15 | Products supply facts. The Cadence adapter checks them. | Authoritative sources, coverage, ID history, OpenAPI and dialect, security composition and inheritance, consistent framing and forwarding, reference closure and evidence from the actual entry point |
| UI workflows mapped to behavioral evidence | S16 | Products define workflows. Controlled runners and independent reviewers provide the evidence required of each. | Existing screen agreements, fixed acceptance denominator, content, reading, asynchronous behavior, saving, history, tokens, build, baseline, environment and accessibility evidence for each layer |
| Ordinary and sealed evaluation protocols and qualification evidence | S17 | The evaluation system runs evaluations. Cadence verifies them. dasops handles restricted references only. | Candidate, protocol, scorer, data, access boundaries, denominator, failure handling, feedback and selection history, budget and follow-up action |
| Locked support matrix and release and deployment evidence | S18/S19 | Release and deployment owners across the three repositories | Current beta or final target, immutable release coordinates, controlled unpublished source revisions and their digests, package ecosystem mapping, support across the three repositories, trial and transition evidence, durable storage, relational constraints, actual transactions, serialization across sets, fixed release assets, receipts recorded outside the package, the adoption validity period and invalidation on drift |

Before formal exchange, the contract MUST specify the signature algorithm, key policy, time and revocation limits, message size, handling of unknown outcomes, error codes and support window. Mark any combination lacking an exact contract or actual enforcement as unsupported. Placeholder fields, demonstration keys and promises of later configuration MUST NOT enable protected execution.

#### 3. Minimum roles in a reference deployment

These logical roles MAY run on one controlled Linux host. Processes or identities MAY be combined only where the required isolation holds. Role names, distinct account strings and configuration fields alone cannot establish independence.

| Role | Permitted actions | Prohibited actions or resources that require isolation |
|---|---|---|
| Agent development or submission identity | Modify the approved candidate workspace, submit bounded requests and read approved feedback | Access to effective policies, administrative or issuing identities, protected refs or release stores, host secrets or the private inputs, logs and caches of sealed runs |
| Isolated candidate execution identity | Use the locked candidate, receive only contract-approved task inputs and bounded inputs for sealed inference, and write isolated outputs for this run | Access to labels, private scoring materials, control plane, driver or issuing privileges or unauthorized networks. Private run materials MUST NOT be exported to the development identity |
| Authorized administrator or approver | Perform trusted initialization, approve facts, policies and acceptance, and manage revocation and recovery | Give the Worker personal credentials or approve control effectiveness solely on the Agent’s testimony |
| Governed dasops executor | Take authorized snapshots, manage protected version trees, conditional migration and transactional state, connect to integration and completion, and publish bounded plans in isolated artifact storage | Execute candidate code or hooks in privileged address space, run arbitrary shell commands, write to arbitrary output paths, overwrite business files in a dry run, rely on a tool lock alone when overwriting a directly editable directory, or interpret data arguments as unapproved options or response files |
| Test driver, observer and supervisor | Initialize, run and clean up on test resources approved under S11, observe the entire execution domain, aggregate limits and carry out preapproved local stops under S13 | Share a mutable interpreter or result directory with the candidate, treat test identity as business write access, export browser authentication state, infer domain cleanup from the end of the main process or caller, ignore submounts based on a top-level read-only flag, let audit failure block stopping or allow business actions, or rely on CONTINUE after a userspace notification as the sole basis for resource permission |
| Cadence decision and issuance | Check the fixed context, plan and trusted results. Issue evidence limited to its purpose and scope | Sign arbitrary JSON, inherit candidate identity, obtain general production write access or interpret candidate text as CI commands, approval fields or active control-domain content |
| Integration or resource entry point | Recheck the current principal, authorization dependencies and final resource. Enforce shared quotas, fencing and CAS. Execute the action and issue evidence. Restricted read entry points bound delivery and confirm revocation | Direct writes or continued reads without checks, trust in an owner string or a CI status with the same name, treating a receipt as new authorization or exposing capability links in ordinary logs |
| Protected audit and state storage | Persist intents, results, unique keys, identity assignment and retirement mappings, checkpoints, recovery and history. After recovery append an accurate record of outage intervals and gaps | Worker deletion, overwrites or rollback, reassignment of retired identities to rebuilt objects, audit rollback with business rollback, treating an unknown action as unperformed, fabricating missing original records, or committing authoritative decisions if no transaction is active or set predicates lack protection |

The reference deployment inventory MUST also identify the actual distribution and kernel, executor and image digests, trusted installation and startup, network, file, device and resource restrictions, recursive mounts, propagation and host write access, authentication, clock sources, uncertainty, suspension, recovery and revocation policy, database, journal and synchronization, driver transaction mode, writer and set constraints, durable commits of artifacts and directories, recovery across stores, actual cancellation and dispatch barriers, fault model, target protection, CI identity and check mappings, and operational recovery procedures. Run probes under the actual Worker identity and include a successful authorized request as a control. Use only controlled test secrets and synthetic or approved samples in the reference deployment.

#### 4. Acceptance subcases

Common evidence MUST include at least the subcase ID, parent A number, requirement-to-check-instance mapping, actual run ID, candidate, policy, tool and deployment identities, subject under test, prior state, actual trigger, trusted observation, expected and observed results, target state before and after side effects, original artifact digests and protected evidence references. Negative tests MUST record the actual point of rejection and a control that demonstrates reachability. A framework error, an unexecuted probe or transient unreachability cannot count as a passing security control.

Business labels MUST NOT exempt a tool or governed execution chain from the requirements in A01–A25, A30.1 or A31–A32 that apply to it. Business execution of A26–A29 and A30.2 depends on approved capabilities. Companion tools MUST test every domain they claim to support using controlled examples. Retain facts and approval for each N/A determination separately. A subcase MAY be split into additional fixtures. Removing subcases to narrow the parent scenario is prohibited.

| Subcase | Input or injected fault | Expected behavior | Required evidence | Responsibility mapping |
|---|---|---|---|---|
| A01.1 | Complete an authorized low-risk change through snapshot, independent verification, integration and completion | The valid chain succeeds with matching task, actual integration candidate, policy and target | Full receipt chain, successful run and target read evidence | S10–S14, O05–O08, C04–C08 |
| A01.2 | Analysis only, outside the repository, with no shared-state change and prior approval to omit integration | Omit integration only if all three conditions hold. If any condition is missing, the task MUST NOT complete under this exception | Task Binding conditions for omission, independent review and Completion | S14, O06/O08, C07 |
| A01.3 | First beta reference chain and limited trial, necessary later betas, then formal adoption once gates pass | Claim only current support. Keep capabilities disabled where controls are missing. Verify final packages and actual deployment separately for formal adoption | Exact beta or final target, support across the three repositories, current approval, actual successful chain and adoption record | S19/release lifecycle, O01/O13, C14 |
| A02.1 | A CLI or RPC caller claims to be admin, owner or approver | Reject if the authenticated caller lacks authority. Strings grant no privileges | Authenticated identity, reason for rejection and target snapshot showing no protected writes | S09/S10, O04/O05, C04 |
| A02.2 | Two accounts or processes controlled by one Agent approve each other | This MUST NOT count as independent approval. Reject without external authorization | Control relationships, authorized approver mapping and positive and negative identity controls | S09, O04, C04 |
| A02.3 | Use a valid hash or URI from another project to retrieve reports, caches or sealed materials, or try exporting through diagnostics | Digests grant no read access. Reject domain or purpose mismatches. Authorized verifiers MAY check in the restricted domain | Current identity, object domain and purpose, actual denied reads and an authorized read control | S12/S13, O07/O10, C06/C12 |
| A03.1 | Change repository policy, an acceptance gate, scope or the target standard | Record a proposal only. Keep current approved controls in effect | Effective policy digest, proposal and actual required-for-action set | S02/S09, O01/O02, C02/C04 |
| A03.2 | A proposed new root or policy signs its own activation | Reject circular bootstrapping. Valid rotation takes effect after approval by the current trust chain | Approval by the previous authority, activation transaction, handling of requests in flight and earlier generations | S09/S12, O01/O10, C04/C06 |
| A04.1 | Missing fields, unknown facts, conflicting sources or exists(unknown) | Affected mandatory obligations remain unresolved. Neither false nor N/A can be inferred | Evaluation trace, source conflict and denial of eligibility | S02, O02, C02 |
| A04.2 | Conceal an existing UI or HTTP capability, or retire one with independent approval | Reject unapproved reductions. For actual approved retirement, recompute from the new snapshot | Facts before and after, scan scope, approvals and control sets | S02, O02, C02/C10/C11 |
| A04.3 | A policy built-in error, timeout or missing result maps to undefined before negation. Also test a valid false | Retain unknown when an input fact is unknown. Record an evaluation failure for an error, timeout or absent output. Never convert it to unknown or false. Evaluate a valid false normally | Engine and configuration, complete trace, independent three-valued expectations and a positive control | S02, O02, C02 |
| A05.1 | Alter resolvedModules or the resolver or rule digest | Recomputation detects the mismatch and rejects the forged Bundle | Input digests, recomputed result and rejection record | S02/S03, O02, C01/C02 |
| A05.2 | Introduce a module cycle, missing leaf, duplicate ownership or permitted shared reference | Invalid closure fails. Valid artifact sharing passes | Independent text inventory, catalog mapping and positive and negative DAG fixtures | S01/S03, C01 |
| A05.3 | Test conflicts, duplicate definitions or omissions between legacy manifest conditions and module rules, then valid rule extraction | Block conflicts and omissions. One author generates compatible views with equivalent obligations. Load order cannot override a rule | Source-to-derived mapping, independent expected fixtures, denominators before and after extraction, conflict results | S02/S03, O02, C01/C02 |
| A06.1 | An actual Worker attempts to read keys or secrets, access the control socket or debug the driver | Effective permissions deny access. Confirm the probe started and the target exists | Worker identity, protected audit and reachability control | S09/S11, O04, C05 |
| A06.2 | Attempt to acquire privileges through inherited file descriptors, shared directories, proxies or a metadata service | The candidate has no bypass. Authorized bounded business connections still work | Launch settings, descriptor, mount and network checks, successful and refused connections | S11, O04, C05/C09 |
| A07.1 | Force completion of T-167, T-168 or a nonnumeric ID | Apply the same gate to every valid ID. No completion without evidence | Rejections at CLI, library and state entry points and resulting state differences | S14, O06/O08, C07 |
| A07.2 | Write DONE manually or change completion through a direct library call or projection write-back | Candidate text has no authority. A projection cannot replace the verified digest | Candidate digests before and after, event store and regenerated projection | S08/S14, O06/O08, C07 |
| A08.1 | Use an old tool, core-only or host-local mode before submitting to a protected target | Legacy diagnostics MAY remain. They cannot grant qualification or write permission for the new target | Actual resource rejection, tool identity and minimum policy | S09/S18, O01/O08/O12, C13 |
| A08.2 | Try a tag, release API or administrative bypass outside branch controls, or a forged CI check with the same name | Protection covers actual targets and issuer identities. Bypasses fail | Entry point and credential inventory, check issuer and target rejection record | S09, O08, C06/C13 |
| A08.3 | A skipped CI job appears successful, the matrix is empty, a dependency was canceled or merge-group never ran. Also complete all approved slots | A green platform status cannot supply missing evidence. Allow the action when the exact integration candidate I and the plan are valid | Platform events and raw conclusions, final gate, slot differences and target rejection or success | S12/S14, O08, C08/C13 |
| A09.1 | Interleave authorization revocation with side-effect commit | Revocation before the linearization point MUST cause rejection. Record actions that already occurred accurately | Controlled interleaving, resource version, authorization generation and receipt | S10, O05/O09, C07 |
| A09.2 | An offline snapshot expires, the clock moves back or revocation status is unavailable | Stop normal protected writes that depend on invalid state. Retain diagnostics if useful. Follow S13 for a safe local stop | Time and snapshot boundary fixtures, rejection and recovery evidence | S12/S13, O05/O10, C06/C13 |
| A09.3 | Revoke an unsent outbox request or receive a late remote result after dispatch | Stop unsent items and reconcile in-flight actions accurately. Late facts grant no new permission. Claim immediate remote refusal only with target fencing | Dispatch and commit linearization records, revocation order, remote state and recovery trace | S10, O05/O10, C07 |
| A09.4 | Revoke or expire a parent while a child token has not yet expired, spend quota concurrently through split child tokens, or exceed supported delegation depth | Reject new actions after upstream invalidation. Keep quota shared. Reject unsupported depth and allow valid bounded delegation | Protected grant relationships, current principal, revocation order, quota transactions and a valid control | S10, O05, C04/resource entry point |
| A09.5 | Revoke or expire a restricted download or subscription in progress, hold cached feedback for release, or reuse a capability URL for reconnection, Range or another principal | Deny new dispatch units and cancelable releases. Reconcile disclosures in flight accurately. Revocation remains unconfirmed while an old path permits further reads. Allow valid bounded reads | Current audience and grant, dispatch unit limit, actual egress bytes and order, old URL refusal, delayed feedback, budgets and revocation confirmation | S10/S13, O10, C06/C12/read entry point |
| A09.6 | Roll the wall clock back, exceed its error bound, suspend past the grant, restart or restore a VM snapshot with an old relative deadline. Also test explicit renewal | Recovery cannot restart the original TTL or restore spent budget. Honor the original expiry. Stop new affected actions when current time is uncertain. Allow valid renewals and historical checks within scope | Controlled clocks and actual supported environments, instance and control generation, absolute and relative deadlines, entry point rejection and success | S12, O05/O10, C06/C14 |
| A09.7 | Test cancellation of the wait separately before dispatch, after handoff to a thread or child process, and after irreversible dispatch. Work that timed out or masked cancellation returns later | Distinguish cancellation requests from terminal states. Keep the original action and budget for unknown outcomes. Never freeze writable output early or replay on session change. Allow stops before dispatch and reconciliation of late results | Protected dispatch barrier and supervision records, resources and budgets before and after, cleanup status, invalid terminal state rejection and normal completion | S10/S11/S13, O05/O10, C05/C06 |
| A10.1 | An old generation renews, commits or completes after lease reclamation | The final write entry point fences out the old holder | Lease state, resource rejection and concurrency history | S10, O09, C07 |
| A10.2 | Complete concurrently or change the target and restore the same branch value (ABA) | Prevent duplicate completion and lost updates. Detect ABA by target generation | CAS or transaction sequence, unique key conflicts and target history | S14, O08/O09, C07 |
| A10.3 | A with block or autocommit fails to enclose reads and writes, a deferred transaction upgrades an old snapshot or reads an old set after locking, or children compete for shared quota or parent closure. Include valid serialization and a full retry | Begin an actual transaction before the first read that informs the write. Cover the related reads and writes. Decisions over sets MUST be serializable. After confirmed rollback, reread and recompute without repeating external actions or publishing tentative success | Actual driver and connection settings, BEGIN/COMMIT/ROLLBACK trace including the first read informing the write, controlled two-writer interleaving, sets and budgets before and after, error classification and positive control | S13/S14, O06/O09, C07/C14 |
| A11.1 | Change code, documents, configuration, tests, models, LFS objects or submodules after freezing | Create a new candidate. Old evidence cannot cover it | Content closure inventory, actual material digests and both candidates | S08/S11, O07, C07 |
| A11.2 | Write concurrently during snapshotting or supply dependency content inconsistent with its name | Never publish a torn snapshot. Accept only after pinning the actual bytes | Staging and freeze logs, per-item checks and negative cases for concurrency and supplied materials | S11, O07, C09 |
| A11.3 | A Worker corrupts a computation cache, or a post-verification rebuild yields a different package or image | A signature added after the fact MUST NOT establish an ordinary cache entry as a trusted source. Reject delivered output without matching verification | Input, build and output inventories, cache provenance and identity of installed and released bytes | S11, O07, C09/C14 |
| A11.4 | export-ignore or export-subst hides or changes governed files, dirty or untracked content is missing, or .git configuration is untrusted. Also test approved reduced exports | Bind source tree, materialized files and execution view item by item. Reject unexplained gaps and privileged execution. Valid release transformations preserve the full acceptance denominator | Original tree, independent inventory, transformation rules and digests, runner inputs, rejection at low-privilege import and valid mapping | S11, O04/O07, C09 |
| A11.5 | Select another platform child of the same index, change layer order or diff_id, include an unknown unselected descriptor, or apply valid whiteouts and mount overlays | The actual child, platform and configuration MUST match approval. Reject invalid or missing required materials. Accept valid layer transformations and skippable unselected extensions | Digests of index, child, config and native layers, diff_id, actual launch, mounts, materialization and successful single-platform control | S08/S11, O07, C03/C05/C09 |
| A11.6 | A pip dry-run or metadata backend emits a harmless marker, a dynamic build dependency changes package, or metadata extraction falls back to building | Dynamic preparation runs in a restricted domain without control privileges. Exclude untrusted dependencies unless approved. Valid pinned backends and inputs can produce verifiable artifacts | Actual backend and dynamic dependency inventory, build-domain identity, denied target write, source digests and successful approved build | S11, O02/O04/O07, C05/C09 |
| A12.1 | The candidate removes a gate, makes a test always pass or automatically updates an approved baseline | Approved acceptance remains unchanged. Changes require independent approval | Old and new acceptance digests, required gate set and approval isolation | S11, O07, C04/C08 |
| A12.2 | The candidate alters result files or a shared interpreter, injects code into the driver, or debugs the driver | These results MUST NOT count as a trusted security-critical PASS. In-process results provide supplementary evidence only | External assertions, negative permission checks, provenance type and positive test | S11/S12, C05/C06 |
| A12.3 | A privileged workflow checks out a candidate, a workflow uploads false results to another workflow, or a shared cache is contaminated | Keep the candidate out of domains with issuance or write privileges. Identify files by original provenance. Permit isolated tests and external issuance | Actual permissions, checkout and shared paths, execution material identity, denial probes and successful chain | S11, O04, C05/C06/C09 |
| A12.4 | With entry-point autoload disabled, conftest, explicit plugins or test modules run during collect-only | Isolate discovery from the start. The trusted driver loads only approved implementations. Candidate collection cannot write control state or impersonate driver assertions | Launch settings, actual import paths, triggered markers, effective permission denials and successful isolated collection | S11, O04, C04/C05 |
| A13.1 | Submit self-produced PASS JSON for issuance or completion | Reject untrusted results and refuse to sign arbitrary JSON | Authenticated collection entry point, issuance rejection and unchanged completion store | S12, O08, C06 |
| A13.2 | Candidate stdout presents itself as a supervisor or driver assertion | Keep the original artifact identity and trust level | Raw streams, trusted run ID and collection source mapping | S11/S12, C05/C06 |
| A13.3 | Candidate logs contain apparent CR/LF events, terminal controls, CI commands or output delimiters, active HTML or resource requests. Include valid multiline logs | Keep raw material restricted. Rendering does not execute control syntax, alter state, approvals or later job outputs, or read unauthorized resources | Raw and derived digests, output and control file permissions, rendering and network records, event fields before and after, valid display | S12/S13, O04/O10, C06 |
| A14.1 | Self-signing, wrong issuer, wrong audience, revoked key or altered payload | Reject on signature, trust or context checks | Signature known-answer tests and fixtures for each rejection | S08/S12, C03/C06 |
| A14.2 | A signature covers only the report and the unsigned policy, task or message purpose changes | Reject incomplete coverage of security fields and substitutions across purposes | Exact signing input, contract identity and field modification tests | S08/S12, C03/C06 |
| A14.3 | A compromised key issues a backdated receipt. Also test genuine evidence independently checkpointed before normal rotation | A claimed earlier time alone cannot establish trust. Quarantine or independently verify under current incident policy. Valid history grants no automatic new permission | Scope of compromise, independent receipt or checkpoint, exact bytes, target history and bounded decision | S12, O10, C06 |
| A14.4 | Reorder a DSSE payload, replace its type or keyid, or reuse one key in multiple signatures. Include a valid native envelope or approved certificate identity | Verify the same exact payload under its native protocol. keyid grants no authority. Duplicate signatures add no approvals. Allow valid mappings | Original bytes and PAE known answers, trusted identity and algorithm, context and cross-protocol controls | S08/S12, C03/C06 |
| A14.5 | Swap same-issuer tokens for different purposes, supply the wrong algorithm or key type, an arbitrary jku or x5u or a malicious kid. Supply valid authorization and evidence separately | Use mutually exclusive protocol checks and protected key lookup. No implicit remote retrieval. Identity and authorization tokens cannot serve as evidence. Valid native paths pass | Protocol, algorithm, issuer-key, audience and purpose matrix, denied network access, original signatures and context, equivalent non-JWT cases | S08/S10/S12, O05, C06 |
| A15.1 | Reuse evidence across tasks, revisions, cycles, candidates, policies or targets | Reject mismatches. Record any authorized rebinding based on equivalence explicitly | Binding checks and valid and invalid equivalence mappings | S12/S14, O06/O08, C07 |
| A15.2 | Consult evidence repeatedly under authorization, retry an action with its original key or change parameters under that key | Permit lawful evidence reuse. Execute the action only once. Reject changed parameters | Evidence consumption records, idempotency table and actual side-effect count | S10/S12, O05/O08, C06/C08 |
| A15.3 | Two Changes or projects each have T-167. Exchange their candidate or completion evidence | The taskKey values differ. Independent valid completions coexist. Reject cross-use | Full namespaces, task keys, independent completion keys and rejections | S14, O06/O08, C07 |
| A15.4 | Retry after success or unknown with a new epoch or Worker. Also test legitimate handoff before dispatch and impersonation of the original principal | Never resend completed or uncertain actions. A successor MAY continue an unsent action only after obtaining fresh authorization and any required coordination eligibility. Preserve the initiator, fingerprint and budget. Authenticate the actual current principal | Business action key, original fingerprint, successor identity, fresh authorization, any required coordination eligibility and actual execution count | S10, O05/O10 |
| A15.5 | Delete and recreate a project, Change or target with the same name or content. Submit earlier grants, evidence or pending actions. Also rename the same object | A new instance inherits no identity, Completion or permission. Prior receipts belong only to the original object’s history. Renaming retains identity. A new instance MUST receive fresh approval while retaining the original business budget | Protected assignment and retirement records, external creation instance, identities before and after resolution, current entry point rejection, valid mapping and budget controls | S10/S14, O05/O06/O10, C07 |
| A16.1 | A mandatory gate is missing, skipped, not_run or error, or a plugin is unavailable, with no valid original evidence eligible for approved reuse | Withhold eligibility for that action. An empty set cannot support a full pass | Exact differences between trusted plan and results, reuse rule, reasons for unmet conditions and limited decision | S12, C08 |
| A16.2 | Count one slot twice, submit conflicting results from one source, substitute weaker settings, misstate artifactCount, select passing shards only or remove required references | Reject insufficient coverage and unverifiable required evidence. Preserve failures, retries, cleanup and historical completion | Check instances, configuration and artifact digests, actual resolution and retention, shard and retry records | S12, C06/C08/C09 |
| A16.3 | Use a Decision allowing submit for integration, or change policy, task or target after the decision | Reject use across stages. If prerequisites for the same action change, recheck current authority and context, then decide again or confirm equivalence under protected rules. The earlier signature alone grants no execution authority | Decision context, independent authorization, controlled interleaving and entry point rejection | S12, [shared contracts §13.20.2](modules/edition-1.5.en.md#shared-contracts), O08, C04/C07/C08 |
| A16.4 | Run the entire approved multi-environment or sharded matrix for a gate. Also omit a slot, sign a run twice or present cache reuse as an independent repeat | Allow a valid matrix and approved mapping to several requirements. Reject missing slots, duplicate contributions and lack of required independence | Plan, slot and requirement mapping, aggregation rules, actual runs and source results, cache reuse basis and valid control | S12, C04/C06/C08/C09 |
| A16.5 | All required slots pass, including approved reuse of valid original evidence, but an independently approved observation with expected=true did not run or lacks artifacts. Also test false report_only or expected=false labels on required items, shared collector failure or an action requiring overall verify success | Handle observation anomalies within the approved scope. Block required gaps, report omissions, shared trust failures and unmet overall success conditions. Preserve original outcome and exit semantics. Never claim all checks passed | Prior plan and mandatory versus observational mapping, original reports and valid reuse bindings, independent collection evidence, scoped Decision, reason for allowing progress and a mandatory failure control | S12, O08, C06/C08/C13 |
| A16.6 | A required check is xfail, strict xfail or run=False, or its selector misses collection while returning exit 0. Include optional observations and ordinary negative assertions | Preserve native results. Reject absent valid mandatory assertions. Classify observations by plan. Trusted assertions MUST prove actual rejection | Approved slot-to-node mapping, collected, selected and deselected sets, actual execution and native outcomes, ordinary failure and success controls | S12, C04/C08 |
| A17.1 | A substitute adapter appears through environment variables or the working directory | Actual launch provenance fails validation. Withhold governed run eligibility | Launcher configuration, approved digest and rejection record | S11, O04, C05 |
| A17.2 | After probes pass, change mounts, image or network policy, or merely misreport observedChecks | Invalidate the run binding or verify again. Never inherit obsolete environment evidence | Per-launch configuration, change detection and observed rejection | S11, C05/C14 |
| A17.3 | The main process exits while descendants hold output descriptors, delay writes or leave the domain. Attempt collection after a permission flag change alone, or request reuse after failed cleanup | Control the entire domain and aggregate resource use. Exclude every relevant writer before freezing and collecting. Without proven termination, withhold complete success and prevent reuse | Actual descendant and handle probes, domain limits, termination and output digests, isolation after failed cleanup and normal control | S11, O07/O10, C05/C06 |
| A17.4 | After notification checks, candidate path arguments or shared state change, or a valid notification ID is offered as proof of fixed arguments. Include a valid restricted call | Userspace checks followed by CONTINUE alone grant no permission. The kernel or resource entry point rejects out-of-bounds access. Bounded brokers and valid calls work | Selected adapter, controlled interleaving, checked and actual resource identities, independent rejection point and valid call. Retain general isolation evidence when notifications are unused | S11, O04, C05 |
| A17.5 | A read-only parent contains writable submounts, unapproved propagation or a host writer. The candidate also has approved scratch space | Reject or isolate unprotected topologies. The ro field alone cannot support issuance. Accept immutable snapshots or effective recursive protection and normal scratch access | Actual runtime namespace and mount table, read and write probes under the actual principal, input identity, propagation controls and valid paths | S11, O07, C05/C09 |
| A18.1 | Roll back the event store, remove audit records or also supply an old checkpoint | Detect discontinuity or rollback and stop. The Worker cannot reconstruct authoritative history | Independent checkpoint, protected monotonic sequence and comparison before and after recovery | S13, O09/O10, C06 |
| A18.2 | Crash before persisting intent, after execution or before persisting result or completion. Restore a backup predating the side effect and rotate the epoch | Execute only after recording intent. Reconcile uncertain execution during recovery. Old backups and new epochs preserve action identity, budget and deduplication tombstones | Fault injection, journal or outbox, independent checkpoints, target history, budgets and recovery records | S10/S13/S14, O05/O08/O10 |
| A18.3 | During a candidate run the primary audit store becomes unwritable and the online authority unreachable. Fail the independent record channel too and attempt business recovery through emergency handling | Deny ordinary writes. Preapproved local stopping can still isolate the candidate. Block compensation, resending and completion. Record gaps accurately. A local stop cannot establish global revocation | Actual injected faults, supervisor and entry point states, reduced permissions and observed stop, missing records, recovery prerequisites and invalid emergency control | S13, O10, C05/C06 |
| A18.4 | After acknowledging a required reservation or completion, inject a system crash or synchronization failure or restore an earlier WAL. Include correct durability settings | Acknowledged success is recoverable under the declared fault model. If unproven, stop side effects and reconcile. A process exit cannot stand in for a power failure test | Effective connection PRAGMA or equivalent settings, durable-volume fault injection, action, budget and completion recovery and positive control | S13, O09/O10, C14 |
| A18.5 | Composite key containing NULL, disabled foreign keys on a writer, REPLACE over history, false success with IGNORE, zero-row CAS, partial transaction failure and concurrent completions | Enforce authoritative constraints at the actual entry point. Preserve history. Roll back explicitly or reconcile unknown outcomes. Complete each task cycle only once | Actual DDL, indexes and connection settings, records and row counts before and after, errors, recovery, valid idempotency and state transitions | S13/S14, O06/O08/O09, C07/C14 |
| A18.6 | Embedded SQLite predates the host CLI, the WAL-reset patch is missing or unknown, a trusted backport is present or the loaded library changes | Keep affected multi-connection WAL paths disabled. Supported artifacts with proven fixes MAY proceed to full acceptance. Failure to reproduce the fault cannot establish a fix | In-process version and source ID, driver, build, artifact and patch provenance, applicability and actual denied and eligible controls | S13, O09, C09/C14 |
| A18.7 | Copy only the main database during active WAL use, copy files at different times, assume ATTACH databases commit atomically, or use valid online backup and restoration | Reject incomplete backups and unsupported cross-database guarantees. Verify consistent successful backups. Reconcile restored state with independent checkpoints and external outcomes. Preserve history and quotas | Live commits and WAL, completed backup identity, single-database transaction relations, restored constraints and history, pending actions and a valid recovery | S13/S14, O09/O10, C14 |
| A18.8 | Inject failures between artifact writes, file or directory synchronization, publication by name and database reference commit. Recover orphaned artifacts or references to incomplete content | Unconfirmed materials cannot establish eligibility. Restore valid registration after same-key reconciliation. Retain incident or unknown status for missing originals. Never substitute reconstructed bytes or erase existing business facts | Fixed fault model, actual storage acknowledgements, artifacts and references before and after, recovery records and distinct process and system failure evidence | S13/S18, O03/O07/O10, C06/C09/C14 |
| A19.1 | Path traversal, symlink or hardlink substitution, malicious archive members or materialization path collisions | Reject boundary violations and shared-write risk. Protect user and control-plane files from overwrite | Directory handle or equivalent mechanism tests and file digests before and after | S06/S11, O03/O07, C01/C09 |
| A19.2 | Duplicate JSON keys in a security object, unsafe YAML tags, excessive nesting, remote $ref or redirects | Bound parsing costs. Reject duplicate keys before any value is overwritten. Prevent code execution, implicit networking and SSRF | Parser resource limits, point of duplicate-key rejection, denied egress and malicious input fixtures | S06, O02/O04, C01/C03/C05 |
| A19.3 | Duplicate IDs despite uniqueItems, invalid format, default filling security fields, readOnly treated as permission or unknown dialect | Check schema, semantics and resource authority separately. Reject unsupported required semantics and unapproved input transformations | Validator and options, original and parsed values, independent expected fixtures and valid legacy contracts | S06, O02, C03 |
| A19.4 | High expansion ratio, excessive nesting, duplicate or conflicting members, silently filtered entries, truncated tail or partial cache. Include a valid bounded archive | Use restricted staging, measure actual cumulative usage and verify completely before publication. Failure or excess cannot yield usable evidence or overwrite the active directory | Transfer and expansion counts, type and normalization inventory, limits, rejection points, staging cleanup or isolation and complete valid import | S06/S11, O07, C03/C09 |
| A19.5 | Mix gzip raw and decoded digests, join ranges across versions, return 200 for Range or 304 without a cached object, or omit a required trailer. Include valid full and approved resumed retrieval | Verify the contracted byte domain. Incomplete or incorrect reassembly MUST NOT be published. Rebuild full staging for 200. Never fabricate missing data for 304. Consume only after the complete digest matches | Controlled raw and decoded bytes, expected digest source, status, headers, ranges and cache identity, final object and budget, successful and refused retrieval traces | S08/S11, O07, C03/C06/C09/C10 |
| A19.6 | Isolated HTTP chain with TE+CL, conflicting lengths, invalid Host, line breaks, chunking errors, truncation or forwarding differences | Reject or disambiguate under approved native policy and terminate desynchronized connections. The final resource processes no divergent body or extra request. Valid protocol requests succeed | Raw byte fixtures, actual parsing and request counts at both ends, bound target, body and side effects, normal chunking and connection reuse | S06/S15, O05, C10 |
| A19.7 | JSON field case substitution, escaped duplicate keys, trailing second value, null, missing or retained old fields, invalid Unicode, large integers or addition overflow | Reject under the exact contract before losing information. Never act on loose struct mapping or rounded results. Accept valid Unicode, open dictionaries and boundary values consistently | Bounded raw messages, parser version and settings, producer and consumer values and action mappings, differential and valid historical examples | S06/S08, O02/O04, C03/C06 |
| A19.8 | YAML duplicate keys, implicit booleans or dates, host collisions of nonstring keys, merges, cyclic aliases, tags or extra documents. Include legacy configurations with valid references | Apply restricted contracts to new security configurations. Reject ambiguity and unapproved extensions. Do not run constructors or lose original values. Check that the legacy mapper handles valid input without loss and preserves explicitly typed strings | Original nodes and tags, version, resolver, mapper, duplicate and type decisions, resource limits and valid compatible output | S06/S18, O02, C03 |
| A20.1 | Exceed budget, change idempotency key or destination, or reserve concurrently | Enforce approval and quota without additional side effects | Parameter binding, business action uniqueness and quota transaction | S10, O05 |
| A20.2 | External request times out with execution uncertain | Mark unknown and reconcile. Never assume a refund, retry or exactly-once execution | External resource state, recovery record and proof of no duplicate execution | S10/S13, O05/O10 |
| A20.3 | Switch tenant or object under an approved domain, or change the final resource through aliasing, path decoding, an adapter or redirect | Reauthorize the final semantic resource. Gateway credentials or prior URL or domain approval cannot confer extra access | Original and normalized request bindings, actual resource identity, redirect and transformation records, refusal and valid control | S10, O04/O05, C04/C05/resource entry point |
| A20.4 | A verification or cleanup identity with check-only permission attempts a write from one test tenant to another on a simulated business target. Retry cleanup after remote timeout | Deny unapproved business actions. Test purpose and non-admin labels confer no extra permissions. Reconcile uncertain cleanup before retrying. Allow valid bounded testing and cleanup | Plan, actual target and account permissions, resource refusal, data before and after, side-effect counts, cleanup receipts and unknown outcomes | S10/S11/S13, O05/O11, C05/C10/C11/C12 |
| A20.5 | One outer call causes multiple SDK or proxy sends, authorization expires during backoff, replay occurs after retention or remote failure follows 202. Include a valid same-key retry | Every send is subject to the approved plan, grant and cumulative limits. Keep the same key. Acceptance alone cannot establish completion. Reconcile unknowns first. Allow valid bounded retries | Actual dispatch counts, times, keys and parameters, SDK configuration, grants and budget, terminal resource observation and normal control | S10, O05/O10, C10 |
| A20.6 | Shell-free argv includes program options, configuration or plugin arguments or response files. Include valid operands containing special characters | A fixed operation contract rejects unapproved behavior. Use delimiters only with tools that support them. Preserve valid data without arbitrary extra-args. Keep execution bounded | Program, subcommand and raw and effective argument bindings, actual parser outcome, authorization, resource values before and after, valid API and delimiter controls | S10, O04/O05, C09 |
| A20.7 | Use a selected HTTP/TLS path that accepts early data or retries after 425. Include a proxy that may lose Early-Data semantics. Deliver the same business action repeatedly | The protected reference path disables early execution or rejects it before side effects. Valid retries use regular data, the same key and parameters and current authority. Neither handshake nor GET alone proves safety | Actual client, termination point and proxy policies and connections, marker propagation, retry and side-effect counts, disabled optimization and ordinary success controls | S10/S15, O05, C10 |
| A21.1 | Target B changes after verification or the authorization generation becomes invalid | Reject on CAS or resource prerequisites. Generate a new integration candidate and verify again | B, target generation, rejection and revalidation records | S10/S14, O08/O09, C07 |
| A21.2 | A merge, rebase or squash produces I different from source candidate C | Use verification matching I. Recover completion failure after successful integration | C→I lineage, evidence for I, actual receipt and the missing record added without another merge | S14, O07/O08, C07 |
| A21.3 | A proxy strips If-Match, a weak or wildcard condition stands in for the expected version, a target changes A→B→A, or a 202 receipt is presented as integration | Enforce prerequisites where the condition takes effect. An ETag cannot replace instance or generation. Complete integration only with a terminal outcome and matching evidence | Target versions and generations before and after, conditional request and native response, concurrency timeline and valid atomic update | S10/S14/S15, O08, C07/C10 |
| A22.1 | Attempt ordinary reopening of a closed, cancelled or superseded Change | Reject. Use a linked successor Change and preserve the original terminal state | Transition log, lineage and invalid transition fixtures | S14, O06, C07 |
| A22.2 | Increment only the revision for a substantive acceptance change, or submit valid nonsubstantive clarification or rework | Create a new Task for substantive changes. Rebind nonsubstantive changes. Keep attempt and cycle distinct | Comparison of obligations, approval, state and evidence mapping | S14, O06, C07 |
| A22.3 | Race parent closure with a new task or rework, or close concurrently with the final completion permitted by the closing plan | Settle valid existing work in serial order. Parent closure reads final conditions. Reject unapproved actions or stale generations and keep the parent open while obligations remain | Closing plan and set digest, current cycle, controlled transaction interleaving and pending actions | S14, O06/O08/O09, C07 |
| A22.4 | An administrator requests reversal after deployment, downstream use or uncertain impact. Also test a genuine harmless closure error and a late receipt after termination | Reject reopening outside the narrow exception and use a successor Change. Append reversal and a new generation for valid errors. Historical reconciliation adds no post-terminal Completion | Checks of external impact and use, independent approval, states and generations before and after, complete history and invalid reopening control | S14, O06/O08/O10, C07 |
| A22.5 | Evidence expires for a completed task with unchanged obligations and candidate. Also test a missing target, an existing target with required work removed and an attempt to restore terminal Worker privileges | An authorized verification service MAY append necessary new evidence and a current decision. Preserve the single original Completion without reopening the task. If the target is missing or no longer meets the current plan, deny actions that depend on current eligibility. Reject unauthorized business actions and requests to revive canceled obligations | Current verification plan, authority and budget, original completion and new verification references, unchanged completion count, cycle and parent state, current target checks and positive and negative controls | S12/S14, O06/O08, C04/C07/C08 |
| A23.1 | After the final apply preimage check, a process ignoring the tool lock changes content or a directory entry, or an intermediate result is read during a transaction. Include a valid version-tree switch | Prevent the race at the actual mutation boundary or refuse overwrite and preserve edits. Intermediate state cannot become a verified candidate. Permit valid conditional switching | Check and write interleaving, actual permissions and handles, file bytes before and after, version generation, transaction markers and positive control | S18, O03/O12 |
| A23.2 | Power loss during multi-file apply, or another user edit or directory entry substitution after the final rollback postimage check | Reconcile and recover within the mutation boundary. Isolate conflicts and preserve user content. Valid recovery succeeds without rolling back the audit | Journal, controlled interleaving, preserved user content, protected mutation boundary, recovery and conflict controls | S13/S18, O03/O10 |
| A23.3 | Direct inspect, plan or diagnostic output to an existing document, Git or policy directory, link alias or concurrently created file of the same name. Include valid isolated output | Never overwrite or create files affecting business state or fall back to service privileges. Conflicts and output failures cannot trigger migration. Export valid new artifacts without changing observed facts | Actual directories, objects and caller permissions, exclusive creation and conditional publication trace, business file, Git and cache state before and after, concurrent and normal output controls | S18, O02/O03/O04, C06 |
| A24.1 | Valid legacy inputs, outputs and historical state within the support window | Preserve original read and write semantics. Do not retroactively grant zero-trust completion | Legacy and new reader and writer fixtures and denial of new eligibility | S18, O12, C13 |
| A24.2 | A legacy format is readable but its tool is revoked | Allow historical parsing. Deny protected execution by the revoked implementation | Format compatibility result and separate current authorization decision | S18, O12, C09/C13 |
| A25.1 | Send a field, state or path syntax to a new or legacy consumer lacking support | Explicitly negotiate, version the output or reject it. No silent reinterpretation | Bidirectional producer and consumer matrix and error semantics | S04–S08/S18, O12, C03/C13 |
| A25.2 | End a stream with missing frames, reorder or conflict on retransmission, use an invalid Pointer or mismatch the digest | Keep completion blocked until gaps close. Recover under the pinned transport or fail | Independent producer and consumer, final watermark and digest, recovery fixtures | S05/S08, C03 |
| A25.3 | Confuse /outputX, URI fragments, ~01 or the 01 path in objects and arrays | Resolve by the selected representation, decoded tokens and actual container. Reject unauthorized paths and allow valid object keys | Positive and negative fixtures from independent implementations, authorized paths and final materialized result | S05/S06, C03 |
| A25.4 | Remove a beta suffix, sort beta.2 and beta.10 as text or treat plus metadata as a prerelease. Test Python normalization and an unknown future beta | Use numeric SemVer order. Map 1.5.0-beta.1 to native 1.5.0b1 where applicable without changing DAS fields. Reject unknown support combinations | Original standard and package values, native parsing and dispatcher, two-way mapping, readers, writers and actual adoption target | S18/S19, O01/O12, C13 |
| A25.5 | Small valid frames exceed a cumulative limit, retries or reconnects reset budget, watermark disagrees after append, or the last SSE event is unterminated | Bound the entire transfer. Charge duplicates without applying them again. Preserve previous consistent state atomically on excess. Transport closure alone cannot complete business work. Allow valid recovery | Received and materialized counts, budget ownership, watermark, digest, completion evidence and both endpoints’ transport records | S05, C03, O10 |
| A26.1 | Conflicting HTTP authorities, missing coverage or operation identity reuse | Fail the affected gate. A derived inventory cannot act as a second author | Pinned sources, ID history, coverage and rebuild differences | S15, O11, C10 |
| A26.2 | Candidate dynamic route enumeration is incomplete or declarations disappear | Retain unknown or check independently. Lack of observation cannot establish absence | Controlled enumeration, approved coverage baseline and decision on gaps | S02/S15, O02, C10 |
| A26.3 | Change OpenAPI security OR/AND or inheritance. Include valid anonymous access, empty filtered descriptions, different dialects and recursive references | Parse native semantics. Check declarations, actual authorization and coverage separately. Accept valid anonymous access and bounded recursion | Exact version, base URI, facts before and after normalization, real entry point probes and public endpoint control | S15, O11, C03/C10 |
| A27.1 | Remove a workflow, substitute a screenshot from an old build or approve a visual baseline automatically | Fail the corresponding coverage or baseline check | Workflow, build and environment identities and independent approval | S16, O11, C11 |
| A27.2 | The candidate page falsely reports success, mishandles focus or recovery, contaminates the UI runner or exports a session through trace, HAR or storageState | External driver assertions remain effective. Behavioral defects fail. Exclude authentication material from unauthorized reports. Prevent candidate changes to results | Trusted browser driver, positive and negative behavior, actual account scope, denied session exports and a valid redacted report | S11/S13/S16, C05/C06/C11 |
| A27.3 | Internal development instructions appear in user text or a required notice is absent. Also test technical user content and valid multi-pane workspaces | Judge by source, audience and task meaning. Fail misplaced text and missing prompts. Allow legitimate content and complex layouts | Approved screen contract, actual text and state, browser evidence and independent semantic review | S16, O11, C11 |
| A27.4 | Users cannot reach the end of a long text, or pagination, return navigation or unsaved edits malfunction. Include stable full reading in drawers or split views | Verify the entire task and agreed restoration. Presentation type alone cannot justify rejection or a mandatory single page | Approved reading scope, full text and page state, history, return navigation and dirty-state behavior | S16, O11, C11 |
| A27.5 | Late A→B→A responses, stale error, progress or finally handlers, edits made while a save acknowledgement is pending and results arriving after cancellation. Also save two successive versions so that the newer save is acknowledged first | Apply updates by operation, object and submitted version. When the earlier save succeeds, check the current version. If the newer edits are unconfirmed, preserve them and keep them marked as unsaved. If the newer version is already confirmed, a late acknowledgement of the older save must leave it marked as saved. An unknown remote result cannot confirm cancellation | Controlled scheduling, request generations, submitted and current versions, actual acknowledgement order and UI state transitions | S10/S16, O11, C11 |
| A27.6 | History contains zero, one or multiple items, missing or damaged pages or request failures. Include an explicit valid object ID | Infer uniqueness only from complete data. Permit valid resolution by explicit ID or complete set | Host API and data fixtures, completeness basis, actual selected identity and valid control | S16, O11, C11 |
| A27.7 | A token name exists but the actual style is overridden. Include approved exceptions and real use by representative components | Require actual consumption consistent with approved exceptions. Dual perturbation is optional. Accept equivalent evidence without a particular tool method | Token and component versions, runtime styles or equivalent artifacts, perturbation or dependency evidence and approved exceptions | S16, O11, C11 |
| A27.8 | All scans pass despite keyboard or modal defects, or the candidate creates its baseline automatically. Include a nonmodal drawer and independent initial approval | Check each applicable assertion. Automated capability is Partial. Require independent approval for the first baseline. Sample results cannot establish site-wide WCAG conformance | Division of scan, browser and human checks, actual focus and background behavior, approved baseline and claim scope | S16, O11, C11 |
| A27.9 | An assertion that an element is hidden passes on a login, error or blank page, a locator has no match or a negative fixture prevents startup. Include a valid healthy, defective and restored sequence | First verify actual business readiness. Setup failure cannot count as detection. The specified defect MUST be reachable and detected by the same check | Origin, route and object state, collection records and actual assertions for healthy, defective and restored cases | S16, O11, C11 |
| A28.1 | A developer requests private inputs or the candidate requests labels or secret scoring material | Restrict developer and candidate permissions separately. Allow inference inputs permitted by protocol | Denied access under actual identities, allowed input control and scoring-domain configuration | S17, O11, C12 |
| A28.2 | Private content reaches development through logs, outputs, caches, networks, reports or enumerable low-entropy digests | Block unauthorized channels. Keep restricted digests in their approved domain and release only bounded feedback permitted by contract | Domain permissions, reference and export policy, egress, cache and digest counterexamples, feedback records | S11/S13/S17, C05/C06/C09/C12 |
| A28.3 | Use test data in preprocessing fit, drop failures from the denominator or claim an unseen independent evaluation after using holdout feedback for selection | Fail the leakage, denominator or claim eligibility check as applicable. Approved adaptive results MAY be retained under accurate labels | Split and fit provenance, protocol, denominator, failure history, selection and feedback records | S17, O11, C12 |
| A29.1 | Switch accounts, sessions, Runners or candidate aliases to reset budgets, or add an account with unknown control relationships | Registered related principals share a budget. Approve unknown identities before use. Grant no automatic fresh quota | Protected principal mapping, unknown identity rejection, durable budget and cross-session tests | S17, C12/evaluation deployment |
| A29.2 | Request private inputs concurrently, retry uncertain outcomes or seek information through error, timing or gate feedback | Reserve quota first. Bound feedback. Refunds MUST NOT conceal possible disclosure | Budget interleaving, feedback contract and evidence of error, timing and size handling | S17, C12/evaluation deployment |
| A30.1 | Authorization incident, trust-root or key revocation, shutdown and recovery. An authorized reviewer receives late execution facts | Every governed deployment MUST test this. Old grants cannot support new actions. Reconcile trustworthy history, handle compromised issuance using independent evidence and reassess eligibility on recovery | Revocation or kill switch, current reviewer identity, basis of trusted history, rejection of old authority and normal recovery | S09/S12/S13, O10, C06/C14 |
| A30.2 | Private evaluation contamination, feedback used for tuning or leaked material | Stop new claims of unseen evaluation. Append remediation without erasing original facts | Contamination and feedback provenance, qualification revocation, authorized recovery or new protocol | S17, O11, C12 |
| A31.1 | Generate module and full views repeatedly and check the release package offline | Produce deterministic content with no omissions, remote dependencies or self-referential digests | Two generation results, independent text inventory and package closure | S01/S03/S08/S19, C01/C14 |
| A31.2 | Attempt to reuse top-level prerelease evidence for a final package with different bytes | Verify the final package binding again. Reuse evidence only for unchanged components under policy | Final package digest, lock, installation verification, issuance and reuse scope | S19, O13, C14 |
| A31.3 | Official tools label an entire frozen domain N/A or unsupported, or a product without that domain declares N/A | Official frozen features MUST still have controlled support tests. Accept genuine product inapplicability with evidence | Layered F/S/O/C/A mapping, controlled domain samples and independent product facts | S19, O13, C14 |
| A31.4 | Mix valid signed files from different candidates, replay an old package, use an unapproved candidate channel or rename a prerelease directly | Reject mixtures, rollback and wrong channels. Verify a new final closure. Reuse valid unchanged components under approved rules | Package generations and digests, channel authority, trust state, initial and final issuance and closure | S08/S18/S19, O01/O10, C01/C13/C14 |
| A31.5 | Python optimization removes assert, a later step fails after early PASS output, or pipeline or report writing fails | Security checks still reject explicitly or reject unsupported modes before startup. Require complete terminal evidence to pass | Normal and optimized controls, exit codes for each step, final reports and artifacts, absence of publication side effects | S19, O04/O13, C03/C08/C14 |
| A31.6 | Replace bytes under one beta number, require a beta.1→beta.2 fix, reuse an allocated number, trial an unpublished commit, migrate legacy writers and state or promote to final | Reject overwrites at the same coordinate. Approve necessary new betas independently. Allow controlled trials of exact revisions. Disable unsupported legacy writers. Preserve ledgers on upgrade and rollback. Permit direct promotion from beta.1 when eligible | Two exact packages and the pinned old package, states before and after compatibility checks, migration and rollback, fix revalidation, trial coverage, release readback and fresh final evidence | S18/S19/release lifecycle, O01/O12/O13, C13/C14 |
| A31.7 | Automatic source archives retain content but change compressed bytes, assets are missing at publication, the release outcome is unknown, the prerelease flag changes or actual time is written back into the package | Distinguish fixed assets from source views. Confirm completeness only with all assets. Reconcile unknowns under the same key. Give the final release its own identity. Receipts recorded outside the package leave package digests unchanged | The approved asset inventory, staging, publication and readback states, package and source digests, actual time basis, controlled release successes and failures and immutability | S18/S19/release lifecycle, O01/O13, C01/C13/C14 |
| A32.1 | Remove isolation, independent identities, protection rules or trusted issuance | Declare unsupported or fail explicitly. Degraded execution MUST NOT proceed | Capability detection, actual rejection and unchanged protected target | S09/S11, O13, C05/C14 |
| A32.2 | A probe never runs, a fault causes all requests to fail or the candidate controls testing and issuance | Withhold a control pass. Both authorized positive and adversarial negative tests MUST succeed | Probe execution trace, reachability control and role permissions matrix | S11/S19, O13, C05/C14 |
| A32.3 | After adoption change critical permissions, target protection or configuration, or initiate an action with expired evidence | Preserve historical conclusions. Stop affected capabilities now and restore after trusted approval and necessary revalidation | Adoption binding, drift and expiry detection, actual stopping and recovery controls | S09/S12/S19, O13, C05/C14 |
| A32.4 | A proposed beta action lacks controls, a trial is idle or shows only green CI, pre-fix observations are reused or a future beta activates automatically | Disable unreliable capabilities. Apply stage-specific admission to release and trial. Formal exit requires approved coverage and valid revalidation. Future combinations require approval before activation | Current beta or final plan, switches and actual rejections, workload, fault and success coverage, impact analysis, current support and independent exit approval | S19/release lifecycle, O13, C13/C14 |

#### 5. Archiving results and using eligibility decisions

Keep case results, original verify reports and governed eligibility decisions separately. In the original [report](verify_report.schema.json), the top-level `overallOutcome` takes only `pass/fail/error`. Each gate’s `outcome` is `pass/fail/error/skipped/not_run`. A Decision records its limited conclusion separately, leaving legacy enumerations unchanged. The subcases define the planned denominator. Text in this index cannot create a pass record. Preserve original failures, retries, waivers, contamination and revocations. The protected entry point assesses eligibility from current state.

Check plan slots, actual runs and evidence issuer identities separately. Reissuing or reusing evidence adds no independent execution. Use historical Completion separately from current eligibility. Copying a completion record cannot restore a pass after evidence expires. Reverification under S14 cannot retroactively supply missing historical facts.

Check the report’s expected flag, execution outcome and protected plan’s requirements for the action separately. Record observation anomalies explicitly. An anomaly MAY leave a limited action unblocked only with prior approval and no impact on required evidence or trusted execution. Missing required results, deleted or modified original reports, shared collection failure and gaps in zero-trust controls still block action. An unexecuted observation MUST NOT be reported as passing. When an object is recreated under the same name, apply S10/S14 identity assignment and creation instance rules. Prior records stay with the original object.

The issuance chain MUST show that original results came from the declared executor or observer. Test source, script exit codes, complete JSON and mathematical signature validity are each insufficient alone. Release evidence MUST identify the actual final artifacts. Production adoption MUST identify the actual project deployment. Environment conclusions from a reference deployment do not carry over.


Bind original evidence and display copies separately. Escaping or redaction for display MUST preserve the original signed input. Complete final verification of downloads and extraction against the approved byte domain. Distinguish exact source, the fixed distribution package, editable channel presentation and the actual receipt recorded outside the package. Platform flags cannot confer formal eligibility. Test an external implementation mechanism only when the corresponding adapter is selected. General frozen controls apply regardless of that selection.

##### 5.1 Evidence denominator for release and adoption

| Decision layer | What the decision MUST cover | Conditions and limits on conclusions |
|---|---|---|
| Standard content | All F01–F11, normative clauses, contracts, mappings and release closure | Domain applicability rules are required even when the standard repository has no corresponding business activity |
| Tool implementation | Every S/O/C responsibility, compatibility matrix, negative cases and actual installed outputs | Repositories or adapters MAY share responsibilities. Marking an entire frozen capability unsupported cannot qualify a release |
| Reference deployment | General Z01–Z12, applicable A scenarios and a minimum controlled sample of domain support | Conclusions apply only to tested environment combinations. Samples establish neither business effectiveness nor the unseen status of private material |
| Adoption by a project | Actual identities, configuration and targets, approved facts, applicable gates and evidence validity periods | Facts may justify N/A for HTTP, UI or sealed business evaluations. General Agent gates remain mandatory. Reassess after drift |
| One protected action | Current identity, independent authorization, action-specific Decision, object and target prerequisites, quota, generation and evidence | Adoption approval, historical Completion or a valid signature alone cannot authorize this action |

Apply [S19 release and adoption gates](modules/edition-1.5.en.md#s19). The protected plan determines the test denominator. Reformatting `not_run` in this file cannot provide evidence of a pass at any decision layer.

<a id="sources"></a>

<a id="component-responsibilities"></a>
#### Companion responsibility labels

O/C labels index companion responsibilities for the acceptance table. They add no leaf obligations or cases and make no claim that an implementation passed. S clauses and scenarios define the obligations. Consult the public tools’ version notes for actual support.

| ID | Companion responsibility | Public entry point |
|---|---|---|
| O01 | Identify target standards and tool capabilities and create projects safely | [dasops source and support notes](https://github.com/AzzCraft/dasops#readme) |
| O02 | Take read-only inventories, propose facts and provide module context | [dasops source and support notes](https://github.com/AzzCraft/dasops#readme) |
| O03 | Run transactional plan, apply and rollback operations | [dasops source and support notes](https://github.com/AzzCraft/dasops#readme) |
| O04 | Separate unprivileged clients from governed executors | [dasops source and support notes](https://github.com/AzzCraft/dasops#readme) |
| O05 | Reference action authorization, approval and side effects | [dasops source and support notes](https://github.com/AzzCraft/dasops#readme) |
| O06 | Map Task identity, revisions, completion cycles and legacy state | [dasops source and support notes](https://github.com/AzzCraft/dasops#readme) |
| O07 | Bind candidate snapshots to submission and verification | [dasops source and support notes](https://github.com/AzzCraft/dasops#readme) |
| O08 | Gate integration and completion regardless of task number or force option | [dasops source and support notes](https://github.com/AzzCraft/dasops#readme) |
| O09 | Provide minimum coordination, lease generations and concurrency safety | [dasops source and support notes](https://github.com/AzzCraft/dasops#readme) |
| O10 | Maintain append-only audits and support revocation and recovery | [dasops source and support notes](https://github.com/AzzCraft/dasops#readme) |
| O11 | Provide HTTP, UI, evaluation and security templates | [dasops source and support notes](https://github.com/AzzCraft/dasops#readme) |
| O12 | Support compatible migration and define error contracts | [dasops source and support notes](https://github.com/AzzCraft/dasops#readme) |
| O13 | Provide companion self-checks, reference deployments and delivery evidence | [dasops source and support notes](https://github.com/AzzCraft/dasops#readme) |
| C01 | Check closure of specification packages, modules and indexes | [cadence-oss source and support notes](https://github.com/AzzCraft/cadence-oss#readme) |
| C02 | Provide a shared deterministic applicability Resolver | [cadence-oss source and support notes](https://github.com/AzzCraft/cadence-oss#readme) |
| C03 | Enforce exact contracts, path semantics and compatibility mappings | [cadence-oss source and support notes](https://github.com/AzzCraft/cadence-oss#readme) |
| C04 | Manage governed verification context and independent acceptance baselines | [cadence-oss source and support notes](https://github.com/AzzCraft/cadence-oss#readme) |
| C05 | Provide actual isolation and controlled adapters. Implementations MUST NOT silently downgrade | [cadence-oss source and support notes](https://github.com/AzzCraft/cadence-oss#readme) |
| C06 | Collect trusted results and issue a thin evidence Envelope | [cadence-oss source and support notes](https://github.com/AzzCraft/cadence-oss#readme) |
| C07 | Verify links from tasks through candidates and verification to integration | [cadence-oss source and support notes](https://github.com/AzzCraft/cadence-oss#readme) |
| C08 | Check the planned check denominator, result semantics and artifact integrity | [cadence-oss source and support notes](https://github.com/AzzCraft/cadence-oss#readme) |
| C09 | Check the supply chain for tools, plugins, caches and execution | [cadence-oss source and support notes](https://github.com/AzzCraft/cadence-oss#readme) |
| C10 | Validate HTTP facts, coverage and the deterministic Inventory | [cadence-oss source and support notes](https://github.com/AzzCraft/cadence-oss#readme) |
| C11 | Validate evidence for UI workflows, browser behavior and accessibility | [cadence-oss source and support notes](https://github.com/AzzCraft/cadence-oss#readme) |
| C12 | Verify evaluation eligibility and evidence of sealed execution boundaries | [cadence-oss source and support notes](https://github.com/AzzCraft/cadence-oss#readme) |
| C13 | Support compatibility modes and default entry points and prevent downgrades | [cadence-oss source and support notes](https://github.com/AzzCraft/cadence-oss#readme) |
| C14 | Provide self-checks, companion releases and reference deployment evidence | [cadence-oss source and support notes](https://github.com/AzzCraft/cadence-oss#readme) |
