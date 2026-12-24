# Author history and reviewed current revisions

Current normative authors retain their existing paths. `migration/legacy/v1.4.0/` contains the 17 exact original sources bound by `legacy_normative_baseline.json` and the validator’s independent baseline pin. These archival bytes are validation inputs, not current navigation or a second normative author. Missing history is an error; it is never reconstructed from current text.

`tests/compat/v1.5.0-beta.1/standard-content.zip` freezes the complete 122-member Beta1 content candidate produced before Beta2 author changes, from local source commit `021fa0e98feb1bc3a46974254e4f4557f58082c9`. Its independent SHA-256 is `7cd12a2d23ba3003fc6ac2692ccbd5363e174861077d13b0bf7ecad98181c2b3`; its snapshot SHA-256 is `14127d57dd2030a44db8abe3b16e3fcf8cbe9acc8790cc2255578a785a963b22`. This is historical candidate evidence, not a published release or qualification.

## ST02 — 1.5.0-beta.2

Author: [Appendix H](../appendices/appendix-h-ui-design-review-checklist.md). Change H.2 Accessibility from Yes to Partial and clarify the separation of automated scans, real browser keyboard/focus checks, and human or assistive-technology evidence in H.3. S16 and A27.8 already carry that distinction. Existing leaf IDs, owners, obligation strengths and activation conditions remain unchanged. Unrun checks are not passes and a scan alone is not WCAG conformance.

Original normalized body SHA-256: `8a0625fb9e228e7583be609eff4d4dc5978dc76208f3a6e37ee0ed91c238add1`. Reviewed current normalized body SHA-256: `5750e438af3bd60d93aeed0b6e0f175c87c575d6461467594fd313cb642290f7`. The validator independently pins the exact new body; further changes, even in this file, require another reviewed revision.

## Q03 — reviewed Beta2 corrections, 2026-12-14

This revision implements the confirmed conflicts from the 2026-12-13 comments review and PR11 audit. It is a change to the **current Beta2 candidate**, not a reinterpretation of Beta1. All 17 original authors, the complete Beta1 archive, their independent pins, historical IDs and owners remain unchanged. The original ST02 record above describes only that earlier revision.

### Decisions and scope

- DEC01 / ST11: correct the L0 overview to the existing detailed MUST for applicable Tier 0/1 deterministic replay; do not relax the detailed requirement to match a weaker summary. Separately, ST18 retains the existing MUST for critical HFVI deterministic replay and required keyframe evidence, under its own actual applicability.
- DEC02 / ST12: provide the full verification entry as MUST, consistent with the detailed main specification. A small repository may run the same checks in fast and full modes; no artificial extra check set is required.
- DEC03 / ST18: a composite entity with interacting elements has explicit invariants as already required by K.4. General aggregate guidance remains SHOULD, and runtime debug validation remains SHOULD. Merely grouping unrelated elements does not make them a composite entity.
- DEC04 / ST04, ST14: correct hard-budget, cancellation and unknown-outcome descriptions to existing S10/S13/S14 behavior. Stopping locally does not prove a remote business result. Reconciliation and cleanup require bounded resources and applicable authority; no rekeying, budget reset or unlimited cleanup exception is created. Include the glossary as a **supporting navigation summary** with authoritative clause links, not a second normative author.
- DEC13 / ST06: Tier 2 still means byte-identical repeated output. Live-service checking is a separate, approved, bounded and isolated activity; its precautions are not conditional on being Tier 2. Tier 0/1 default offline BDD and their distinct replay obligations remain intact. The two existing leaf IDs retain their historical `tier2-` spelling for identity continuity; their current applicability now names the real activity.
- ST15: ordinary shared scoring remains shared and locally runnable. The existing S17 sealed-evaluation path runs in an authorized isolated evaluator and can withhold protected references; a developer cannot declare a result qualified by selecting a fact. Authorized applicability and sealed-path obligations remain separate.
- ST03 (existing S16): all applicable UI work retains a UI Spec, with depth proportional to complexity. A version-pinned approved design source can be an interactive prototype or an approved alternative. Prototype-specific links and exports apply when an interactive prototype is actually the baseline; they do not force a fictitious prototype onto every UI.
- ST13: correct Governance references and document lifecycle vocabulary; RFC decision outcome stays distinct from document status. Add the required governing-standard field without adding a second RFC owner role.
- METHOD-07/08 and ST19: link scenarios to both W and FR; distinguish test substitutes, real boundaries and expected-result reasoning. These author corrections do not implement the complete trace parser, independent test collection or all product scenarios.
- ST22: correct the import-linter example for the declared 2.5.2 parser: named unique contracts with explicit types; verify legal imports and two real illegal dependency cases.
- ST14: Appendix L preserves the SHOULD to emit a report. When one is emitted, expected/executed/artifact-count fields are MUST as already required in the main specification. Canonical and advertised registry/snapshot duties retain their actual MUST condition; broader recommendations remain SHOULD.

DEC05–DEC11 proposals were not adopted by the Q03 correction batch. Later candidate decisions are recorded below with their own scope. No new universal DDD, product-line, process-engine, AI-threshold or database-migration platform is mandated. The existing 136 acceptance cases remain their own execution denominator.

### Exact catalog semantic changes

All 2,723 current requirement IDs and owners are preserved. Exactly 20 existing fields differ from the frozen Beta1 semantic catalog: 12 strengths and 8 applicability expressions. The history test lists the exact old and new values; all other semantic fields still compare exactly. Conditions below are physical applicability facts, not check results or permissions. Missing facts stay unknown; a false preview is not an authorized exemption.

| Requirement | Field | Previous | Current Beta2 |
| --- | --- | --- | --- |
| `das.ai-runtime-evaluation.data.no-private-only-success` | `activation` | `{"op":"fact","key":"activity.eval_success_criteria"}` | `{"op":"all","args":[{"op":"fact","key":"activity.eval_success_criteria"},{"op":"fact","key":"evaluation.ordinary_shared"}]}` |
| `das.ai-runtime-evaluation.data.shared-scoring-artifact` | `activation` | `{"op":"fact","key":"activity.shared_scoring_logic"}` | `{"op":"all","args":[{"op":"fact","key":"activity.shared_scoring_logic"},{"op":"fact","key":"evaluation.ordinary_shared"}]}` |
| `das.architecture-modularity.bdd.tier2-cost-controls` | `activation` | `{"op":"all","args":[{"op":"fact","key":"activity.bdd_scenario"},{"op":"fact","key":"scenario.tier_2"}]}` | `{"op":"all","args":[{"op":"fact","key":"activity.bdd_scenario"},{"op":"fact","key":"scenario.live_service_check"}]}` |
| `das.architecture-modularity.bdd.tier2-isolated` | `activation` | `{"op":"all","args":[{"op":"fact","key":"activity.bdd_scenario"},{"op":"fact","key":"scenario.tier_2"}]}` | `{"op":"all","args":[{"op":"fact","key":"activity.bdd_scenario"},{"op":"fact","key":"scenario.live_service_check"}]}` |
| `das.contracts-compatibility.multirepo.no-hidden-success-definition` | `activation` | `{"op":"fact","key":"activity.cross_repo_scoring_contract"}` | `{"op":"all","args":[{"op":"fact","key":"activity.cross_repo_scoring_contract"},{"op":"fact","key":"evaluation.ordinary_shared"}]}` |
| `das.contracts-compatibility.multirepo.scoring-locally-runnable` | `activation` | `{"op":"fact","key":"activity.cross_repo_scoring_contract"}` | `{"op":"all","args":[{"op":"fact","key":"activity.cross_repo_scoring_contract"},{"op":"fact","key":"evaluation.ordinary_shared"}]}` |
| `das.governance.verification-release.tooling.report-artifact-count-refs` | `strength` | `SHOULD` | `MUST` |
| `das.governance.verification-release.tooling.report-executed` | `strength` | `SHOULD` | `MUST` |
| `das.governance.verification-release.tooling.report-expected` | `strength` | `SHOULD` | `MUST` |
| `das.governance.verification-release.verify.provide-full-gate` | `strength` | `SHOULD` | `MUST` |
| `das.interaction.hfvi.hfvi.vis-header-doc-id` | `strength` | `SHOULD` | `MUST` |
| `das.interaction.hfvi.hfvi.vis-header-governing-standard` | `strength` | `SHOULD` | `MUST` |
| `das.interaction.hfvi.hfvi.vis-header-interaction-profile` | `strength` | `SHOULD` | `MUST` |
| `das.interaction.hfvi.hfvi.vis-header-owner` | `strength` | `SHOULD` | `MUST` |
| `das.interaction.hfvi.hfvi.vis-header-parent-master-doc` | `strength` | `SHOULD` | `MUST` |
| `das.interaction.hfvi.hfvi.vis-header-scope` | `strength` | `SHOULD` | `MUST` |
| `das.interaction.hfvi.hfvi.vis-header-status` | `strength` | `SHOULD` | `MUST` |
| `das.interaction.hfvi.hfvi.vis-header-updated` | `strength` | `SHOULD` | `MUST` |
| `das.interaction.standard-ui.ui.ambiguous-behavior-enough-exported-images` | `activation` | `{"op":"all","args":[{"op":"any","args":[{"op":"fact","key":"surface.ui"},{"op":"fact","key":"surface.hfvi"}]},{"op":"fact","key":"activity.ui_spec_doc"},{"op":"fact","key":"ui.behavior_ambiguous_in_words"}]}` | `{"op":"all","args":[{"op":"any","args":[{"op":"fact","key":"surface.ui"},{"op":"fact","key":"surface.hfvi"}]},{"op":"fact","key":"activity.ui_spec_doc"},{"op":"fact","key":"ui.behavior_ambiguous_in_words"},{"op":"fact","key":"design.interactive_prototype_baseline"}]}` |
| `das.interaction.standard-ui.ui.ambiguous-behavior-prototype-link` | `activation` | `{"op":"all","args":[{"op":"any","args":[{"op":"fact","key":"surface.ui"},{"op":"fact","key":"surface.hfvi"}]},{"op":"fact","key":"activity.ui_spec_doc"},{"op":"fact","key":"ui.behavior_ambiguous_in_words"}]}` | `{"op":"all","args":[{"op":"any","args":[{"op":"fact","key":"surface.ui"},{"op":"fact","key":"surface.hfvi"}]},{"op":"fact","key":"activity.ui_spec_doc"},{"op":"fact","key":"ui.behavior_ambiguous_in_words"},{"op":"fact","key":"design.interactive_prototype_baseline"}]}` |

### Independently reviewed current source pins

Only declared edition metadata and generated tails are normalized. The previous H pin includes ST02; other previous pins are the original normalized author pins. The original historical pins remain independently enforced in the frozen baseline. Further edits need another reviewed revision; changing a manifest hash alone cannot authorize them.

| Current author | Previous reviewed SHA-256 | This reviewed SHA-256 |
| --- | --- | --- |
| `DAS_GOVERNANCE_COLLABORATION.md` | `49bd8815ab6017f0561d4f9afa5ddcb66178b701dba0d49c441c51be9b036a3a` | `c8bd5252254e95dc896d4e36799078225145cc09ac0b6c2b53e1269859734554` |
| `SPECIFICATION.md` | `9d8170f669fcd7f15312183e985a336d7ce82937a76e41883fa0a8a994e41d2d` | `f5eecf96dfa262f6cb36a159462012699db4bd3d790bcc110e82623a9d2b4b6a` |
| `appendices/appendix-c-project-master-doc-template.md` | `2ea034e4091b8b0ae52497526f1078dea324625f37c2d9ac1d284046118880f3` | `5026cd0689794a3e07f39c99dce7d4885092ade0e23d37b1c3d1722e4355f727` |
| `appendices/appendix-d-ui-spec-appendix-template.md` | `f4c7a497968c3db446d27e2a84322b3cfef203235b0c22620382da7cf99d3189` | `24d7899dd658b1932f5639a33a2e21ff8b85759a889920f073ab114759e5c56c` |
| `appendices/appendix-e-multi-repo-contract-driven-standard.md` | `454edb5c34e45903b6e80d7c67952f69867be2a69f0e71254b043e39509baa3e` | `67436c2ad1d6b4d5f7aa8998b0b8353ec9603497bbd09ebfe1f0f0a3dd686d4e` |
| `appendices/appendix-g-ai-product-engineering-principles-addendum.md` | `ebd8d774047414c4dfaeac2e935bbbc82e3225b5563778a3b2064501a3dcbc87` | `04e61594f7d892504db2c0d3c9d4c0541c65fde8c2fa306e71213593f83bd41f` |
| `appendices/appendix-h-ui-design-review-checklist.md` | `5750e438af3bd60d93aeed0b6e0f175c87c575d6461467594fd313cb642290f7` | `6fc10845763fb406bfca2b6496d471febcb8673f673fbd3a43d20b18862544db` |
| `appendices/appendix-j-bdd-scenarios-verification-playbook.md` | `c3bfab6cf5b4b9ab3a74a3699e184d21818c5ec38166793aa3b09ef3efd99d6c` | `83b6cedd5bbe10e87c353da2b33311a079cc009c79111cdc9b7e19b03494cb75` |
| `appendices/appendix-k-hfvi-vis-template.md` | `c184d42790ac882be868add0b3cd21d848e5567106c270346defa51bb454fef3` | `031758ac16f178b750ec34782b3053b6931f1e7c35260e15a136997c77c0ea6a` |
| `appendices/appendix-l-tooling-standard.md` | `ed54539b573babbb0e5a3152ed86aef6d809ddf1585c8a1eae7ea6ad67565f26` | `336a4933870722d7f74195accf06aa02a8a2ded0b73b7ab1ed81bd4757305386` |
| `modules/edition-1.5.md#s14` | `a38ddb828750cd272db1e094bd05977e59d30ac03e7236a00273ff7baf0b23ff` | `bfdb001348f9f2b67a8aaf9a40a989ca4ac3bf46bd4e74113c6ce4391ae6de1f` |

The S14 group change only corrects its mistaken §4.1 reference to the existing narrow exception in that same section. It does not widen the exception. `standard_manifest.json` includes `glossary.md` as supporting; declared supporting references take precedence over filename heuristics when classifying snapshot artifacts.

Catalog schema 3.0.0 and the existing exchange shapes remain usable because their structures have not changed. **Semantic equality with Beta1 is not claimed.** New Beta2 content digests must be propagated to real consumers, and the current candidate requires fresh execution evidence. Old local R02/R03 build evidence does not qualify these new bytes. Formal version compatibility and publication approval remain separate gates.

## DEC05 — boundary meaning and identity continuity (2026-12-14)

Candidate decision for METHOD-01-A, following the user's instruction to continue Beta2 development. The four existing recommendations retain their stable IDs, normative owner, applicability class and SHOULD strength because they still concern explaining implementation boundaries and their relationship to domain responsibility. Their Beta1 text is not retroactively reinterpreted. The old catalog and content ZIP retain the original interpretation. This is an explicit candidate revision, not publication approval.

| Stable ID (under `das.architecture-modularity`) | Beta1 interpretation | Beta2 candidate interpretation |
| --- | --- | --- |
| `domain.boundary-context-owner-record-contract` | Repo/module should correspond to a bounded context | Explain the business context or technical responsibility; business context retains owner, data authority and public contracts |
| `domain.unjustified-boundary-merge-or-formalize` | Missing context rationale suggests merging or formalizing a context | Missing business **or technical** rationale suggests merging or justifying the actual boundary; a justified technical module is not suspect merely for lacking domain semantics |
| `ddd.monolith-context-module` | Prefer one module per context in a modular monolith | Document one or more implementing modules per context; public entries remain required |
| `ddd.multi-repo-primary-context` | Prefer one primary context per repo | State the repo's primary responsibility and implemented contexts; multiple isolated contexts are permitted |

One context spanning modules and multiple contexts sharing a repo are MAY permissions, not additional universal artifacts or obligations. `ddd.multiple-context-sdmm` retains its exact MUST sentence, activation and meaning. Existing public entrypoints, no deep imports, acyclic dependencies, data ownership and no backdoor writes retain their original force. The `ddd.shared-code-scoped` MUST and `ddd.no-shared-domain-logic` SHOULD remain; the Shared Kernel example explains a deliberately coordinated, limited exception to the recommendation, without permitting private data writes.

The second recommendation's physical condition changes explicitly from `boundary.no_context_rationale` to `boundary.no_responsibility_rationale`, meaning neither a business nor technical rationale is documented. Missing facts remain unknown. Its conjunction with `activity.repo_or_sdmm_boundary` is unchanged. All other four-ID semantic fields and the unchanged isolation MUST are preserved. This condition is the sole additional catalog field change after Q03 (21 total: 12 strengths, 9 activations); the four textual revisions are retained in this table and current source fragments.

Author locations: SPECIFICATION §12.1; Appendix I.3–I.4; Appendix C §2.3. The existing Master template carries implementation mapping, owner, system of record, public write entry, technical-module rationale and optional shared-model notes. Filled examples in `guides/domain-behavior-and-reuse.md` §1.1 cover same-repo isolation, a multi-module context, a technical library, an agreed small shared model and an invalid private-data write. This does not require a new DDD engine or service decomposition.

### DEC05 reviewed author pins

| Current author | Previous reviewed SHA-256 | DEC05 SHA-256 |
| --- | --- | --- |
| `SPECIFICATION.md` | `f5eecf96dfa262f6cb36a159462012699db4bd3d790bcc110e82623a9d2b4b6a` | `d010337d5f00051695c59cd2424ae8aac7ffe40802b0439f720ed6e49bab2932` |
| `appendices/appendix-i-ddd-playbook.md` | `6e60b06f14f52e054dfb9799185919212f7edb6d870eda66f2342d9b485d6d05` | `249011de85d41f1d45345dbb77063187132bd976689a4f46ac2c0abacaab546d` |
| `appendices/appendix-c-project-master-doc-template.md` | `5026cd0689794a3e07f39c99dce7d4885092ade0e23d37b1c3d1722e4355f727` | `03b4c49209bfbb3231645bbbfd4c8e8c9b3c763258a8b66e2de02c5fde9e090c` |

## 2026-12-15 · Appendix G I4a clarification

The existing `das.governance.verification-release.integration.browser-smoke-or-api-rationale`
still applies to an integration harness with a user-facing UI. Its MUST covers
the choice for each workflow. Browser smoke remains the recommended method.
The documented API alternative requires an advance rationale and leaves
UI-specific obligations in place. No ID, strength, owner or activation changed.
The two sentences resolve the former combined MUST label and SHOULD body.
The Appendix G SHA-256 changed from `04e61594f7d892504db2c0d3c9d4c0541c65fde8c2fa306e71213593f83bd41f` to `33c15cca6238b7001d09339ba87a740b7b928d20abda4aa7bcdd511c1b7b4936`.
See the [worked example](../guides/domain-behavior-and-reuse.md#10-ui-and-headless).

## 2026-12-15 · DEC02 scope in §6.6

§10.1 requires both modes. §6.6 now recommends when to schedule slow
frontend checks. The existing `slow-full-mode` SHOULD applies to scheduling
only. Its surface, applicability and strength stay unchanged. The normalized
SPECIFICATION body moves from `d010337d5f00051695c59cd2424ae8aac7ffe40802b0439f720ed6e49bab2932` to `28c05c7b4fb8b697f6589559032ac73babc3eb31b6771233769f3a8d368b6c62`.

## 2026-12-15 · PRD and Master guidance

Informative prompts now distinguish an approved rule, assumption, change
scope and measured result. Existing field names, controls and governed
placeholders are unchanged. Appendix M uses its reversible version header
normalization. See the [example](../guides/domain-behavior-and-reuse.md#15-prd).

| Author | Previous body SHA-256 | Revised body SHA-256 |
| --- | --- | --- |
| `appendices/appendix-c-project-master-doc-template.md` | `03b4c49209bfbb3231645bbbfd4c8e8c9b3c763258a8b66e2de02c5fde9e090c` | `998784bdbb3e4a89fd7f58026dc6fbd89e0844a6a8bb0248c1e0b3582e104c28` |
| `appendices/appendix-m-doc-family-governance-and-module-doc-templates.md` | `752d1c30dd525f0e592a6d8dee17020ecdf6f8b348dced71803c2c42ee6b06c6` | `738185c1ccf22bbb96b51eff9352bf65e9401a4ef5c1b4e50b7d016375185f53` |

## 2026-12-15 · document status, release snapshots and contract examples

ST13 aligns the reverse-engineering prompt and the deprecation marker with
the existing header vocabulary. ST14 separates the canonical snapshot duty
in §10.8 from the L.9 mirror recommendation and provenance requirement.
ST16 qualifies legacy field handling with S06 and S07, and distinguishes
drafts, deployment, stable publication and activation for each message
direction. ST15 illustrates the existing S17 evaluation boundary. No ID,
owner, strength, activation or historical fixture changes in this revision.

Reviewed normalized source digests for this correction follow.

- `DAS_GOVERNANCE_COLLABORATION.md` — `2b80175929e71586f3a0c46a139a383e7b3bdb93c1f27f1e3a1f3e977b09431b`
- `appendices/appendix-l-tooling-standard.md` — `10ce37fb0c218f992f86fe38627656cf255ac9cb818ecba0fb5d4d647931ec93`
- `SPECIFICATION.md` — `4a3d96581062cbd5e9f277f932ec31e4e0a6dca260d9d1871441a91391a05ebf`
- `appendices/appendix-c-project-master-doc-template.md` — `74856bdc2e5ce44e9eaf95edfc87b939b3103cb84a96ab18d9aec5c04dde9f66`
- `appendices/appendix-e-multi-repo-contract-driven-standard.md` — `569cf301b69273ef75255185e64c97fc28e3d00e3675262b62fea35e72924673`
- `appendices/appendix-g-ai-product-engineering-principles-addendum.md` — `a841c08a983ca5b8aaa121a76745306462b7eff9e424c573da6b1a5d6723e64d`

## 2026-12-15 · DEC06–11 candidate disposition

The Beta2 draft selects informative guidance and optional template prompts. A project can select a concrete claim in its approved plan. Existing obligations and approval boundaries still apply. A prompt alone neither activates a gate nor grants qualification. Any stronger general obligation remains a proposal for maintainer review. No new sections 13.22/13.23, catalog IDs, strength or activation changes are introduced. Older projects need no new fields.

| Decision | Trigger and rationale | Selected scope and evidence in [the guide](../guides/domain-behavior-and-reuse.md) |
| --- | --- | --- |
| DEC06 | A consumer relies on a reuse or replacement claim. An import alone cannot establish runtime safety. | §17 and Appendix M select artifact, environment, phase, in-flight work, failure and cleanup. Measure the declared consumer only. |
| DEC07 | Configuration changes exercised behavior. A legal alternative may differ from the accepted instance. | §18 and Appendix C give a versioned example with dependencies, cardinality, exclusions, unknowns and observed selection. Guidance suffices. |
| DEC08 | A model runs or generates output. A diagram alone says nothing about executable semantics. | §19 owns shared version, supported subset, hand edits and evidence. Use the relevant process, decision or generation branch. |
| DEC09 | An approved plan depends on an AI judgment, including upstream filtering before human confirmation. | §20 explains independent references, preset criteria and fallback under §13.17. An advisory suggestion alone does not trigger a new gate. |
| DEC10 | A transfer may change data meaning. Expand/contract or matching counts alone cannot detect value loss. | §21 owns the migration record referenced by Appendix C. Compare independent expectations and preapproved losses. |
| DEC11 | Write ownership or recovery changes. Reopening an old snapshot may discard new writes. | §22 extends the same record with paused and continuous options, cutover, history and RPO/RTO. No universal CDC or zero-loss requirement. |

Verification uses the existing edition-history checks, generated plans, consumer examples and the delivery repository’s finite model, evaluation and migration tests. The latter illustrate selected contracts only.

Reviewed normalized template bodies (prior → current)

- `appendices/appendix-c-project-master-doc-template.md` — `74856bdc2e5ce44e9eaf95edfc87b939b3103cb84a96ab18d9aec5c04dde9f66` → `6c7439eb8ea197d469b71eeb07464b5ddd6528fc15b88bbdd78ea3212a362893`
- `appendices/appendix-m-doc-family-governance-and-module-doc-templates.md` — `738185c1ccf22bbb96b51eff9352bf65e9401a4ef5c1b4e50b7d016375185f53` → `d8c430b94ed12d77fa384152c7e790f8b5dc5f34d3409e00c600f0884214356e`

## 2026-12-20 · Beta2 report and message clarifications

The report schema enforces §10.3.2 for skipped checks and missing required
results. Appendices C and G preserve cancelled attempts as defined in §4.4.5.
Deployment §7.3 follows the message type under §§4.2.1 and 13.6. The normalized
source digests below apply only to the current text.

- `DAS_DEPLOYMENT_ADDENDUM.md` — `431d5879d11d5a08d2e4e2ca9a786b3574ef0af8fbb5da763d52df97257a0887`
- `appendices/appendix-c-project-master-doc-template.md` — `353cf9b14cc11a38c845a80780d5d47eab0cfbd15a43fb38e560f54f17784368`
- `appendices/appendix-g-ai-product-engineering-principles-addendum.md` — `65014d678cd3583a5324add75128440b178cca0ddbacd8e4a57b214931dc09b1`

## 2026-12-20 · Mixed projects and verification consistency

Four existing applicability conditions now include actual headless surfaces
in mixed projects (§13.2). Under `das.core.profile.headless-`, the requirements
for `operator-surface`, `cli-api-surfaces`, `job-runtime-surfaces` and
`packet-export-surfaces` apply when either `profile.headless` or
`surface.headless` is true. Only describe surfaces the project provides.
The standalone note and the explanation for having no screens still depend
on the headless profile. Compared with Beta1, 25 inherited semantic fields
differ in total (12 strengths and 13 activation conditions).

S10, S16 and S21 distinguish optional choices from the conditions for using
them. Existing IDs and strengths are unchanged. The current templates clarify
conditional references and field naming. Appendix G distinguishes confirmed
cancellation from complete attempt evidence. The report rules also cover
checks executed outside the plan. Normalized source digests follow.

- `SPECIFICATION.md` — `7226b6f76a207b26a19641d23a9b8d5c453eff2b614b8e294ae727a2805bd357`
- `appendices/appendix-c-project-master-doc-template.md` — `179a66a900fb62cec10c79bc9fd9f4c3fd8263542fa45c44bf8e4bf4d3393185`
- `appendices/appendix-d-ui-spec-appendix-template.md` — `e959ee7699787d3d288cdeb7f98c5dd83f97913007b64c041a2ae12fa5e9dd5e`
- `appendices/appendix-g-ai-product-engineering-principles-addendum.md` — `9f899035fe57afb6917cebfe56172ae1e6cf67e3f40170d9316d31977fbde426`
- `appendices/appendix-m-doc-family-governance-and-module-doc-templates.md` — `3c63c9b126f6661d6637f198dcf47f89ce7c6bfe0320a20addb70cbed03134ae`

## 2026-12-20 · Beta2 validation and adoption guidance

A failed executed blocking gate prevents an overall pass. The approved plan
identifies required evidence independently of the forecast count. Tooling
locks check commit pins. The templates clarify job records, UI files,
screenless workflows and documentation waivers. Cross-repository examples
put reader readiness before new writes. S06 and cases A01.2, A04.3 and A16.3
now preserve the existing rules and exceptions. Requirement identities,
strengths and applicability remain unchanged.

- `SPECIFICATION.md` — `b5422037cf5a40a7f236f08504300f4906b7e4df8814d6d8d31ed8f824edc800`
- `appendices/appendix-c-project-master-doc-template.md` — `6ba4c6be74db1a5329e6686e2ad9dc319b366ef783c9b3964adac33355cecf81`
- `appendices/appendix-d-ui-spec-appendix-template.md` — `af904980156133e31d3b49e5833bee1fefc38e5b67028e84fde5d532b023e955`
- `appendices/appendix-e-multi-repo-contract-driven-standard.md` — `69eb7f9c746d22690d1c955babdd0c54b8628d4c9d8370fd03d7235ae4d1666c`
- `modules/edition-1.5.md` (S06, lines 126–148) — `033ea4fd7122ff7fd9bc78a0d32eab4a9e27486a2160fd3497ffd82edcf3a331`

## 2026-12-20 · Beta2 tooling lock and template follow-up

Commit pins have an exact length. Screen maps cover workflows with screens.
Synchronous AI replies use the existing Notes field. Streaming controls,
remote cancellation and rollback have distinct instructions. The contract
inventory records compatibility windows and the project template points to
the SDMM core chapter. Module guidance preserves the product UI exception
and the obligation to document backend surfaces. The verification policy
distinguishes a check that did not run from one that ran without results.
Task and PR templates include behavioral changes. IDs, strengths and
activation facts remain unchanged.

- `SPECIFICATION.md` — `1abdc619a71c19992c7fbf700d1ad904937458b2576510ba4b781138aa631ec3`
- `appendices/appendix-c-project-master-doc-template.md` — `586d0e23cad8d9ef104dc3505836d8083aa80478eeeb0d2cede81097f583a06e`
- `appendices/appendix-d-ui-spec-appendix-template.md` — `af3afed9c0d1391f81ab0f2c5046d2f2c504e78ac66b284771ee52e8b4382c26`
- `appendices/appendix-m-doc-family-governance-and-module-doc-templates.md` — `99adda2559a80c8985af762570a373a8b0ed1f5a16a9c35981df7228bea4d414`

## 2026-12-20 · Beta2 report and template consistency

The master template separates progress, document links, product surfaces and
budget values. Screen modes share one input and action notes have their own
field. Module profiles and conditional fields follow the declared surface.
Five UI review conditions now match compute, streaming, available repair,
confirmation and recovery. Compared with Beta1, 30 inherited semantic fields
differ (12 strengths and 18 activation conditions). This change preserves IDs
and strengths.
Job examples separate attempt numbers from retry policy. The context pack,
deployment checklist and verification guide follow the relevant minimums.

- `DAS_DEPLOYMENT_ADDENDUM.md` — `b36fd1111a25eccbe85a59826bb6431c47c49578f7f190c87e3eecd1bd1fa09c`
- `DAS_STANDARD_CONTEXT_PACK.md` — `4c7cfcf05bb5c682640fe844b3cc9899e8f6c14ff704fc8d65be0f4ebf5191c6`
- `SPECIFICATION.md` — `c009bc4d6f94c71abe0fda2079d810a2c0dc0945c3e25f257149628cd198d5ea`
- `appendices/appendix-c-project-master-doc-template.md` — `69cc22bc30b3eed9543df427379e19c56101a8bc5e7c738952dd86ceb0fc0356`
- `appendices/appendix-d-ui-spec-appendix-template.md` — `f0506820b8ad7d4f8322f6a74ca05a4cddb3d1389fdca9b679e6c78dca5af1c9`
- `appendices/appendix-e-multi-repo-contract-driven-standard.md` — `be9d58dc23386074dc42d7fff6c55cdf7c0fb545cc65dd97961ec559ebea0a33`
- `appendices/appendix-g-ai-product-engineering-principles-addendum.md` — `93f1571329f6b55e471e8924df2cd57c06549854606d645b863c60421436af35`
- `appendices/appendix-h-ui-design-review-checklist.md` — `9395bfd084083d94a3d2e3cc6d9d61741d6bd6711a80a2ffea3eb47b291dea8a`
- `appendices/appendix-m-doc-family-governance-and-module-doc-templates.md` — `075d18351f28c537c9f8267ef0d2a6bcf73c1b5d67b21cc3d2e2a6b243a5a0eb`

## 2026-12-20 · Beta2 document fields and UI evidence

Template fields now distinguish acceptance outcomes and repository commands.
Conditional inputs follow the documented project boundaries. Job examples and
terminal checks use recorded attempts and the referenced configuration.
UI review distinguishes an automatic repair from a suggested fix. Citation
records follow rendering, with a separate condition for interactive references.
S16 includes the required state for a deliberately faulty example in the
existing business state precondition. The advisory error trigger stays separate.
Compared with Beta1, 37 inherited fields differ (12 strengths and 25 activation
conditions). This revision keeps the same IDs and strengths.

- `appendices/appendix-c-project-master-doc-template.md` — `be0a56d4063b65aa370c8646f6e805c008131acd198e440105eaa4226b4d2bc4`
- `appendices/appendix-d-ui-spec-appendix-template.md` — `af7b4ecc234e5dd0ff7beab7ceb0346d09879fa3ff56bb15ef962b0879b8184b`
- `appendices/appendix-g-ai-product-engineering-principles-addendum.md` — `12c83f28e39d7e92250f5c97df8924aff1f24d60596aeb2c6948969bb4efc676`
- `appendices/appendix-h-ui-design-review-checklist.md` — `13e733ed22de9d30ad131b4dd19a9ef241fc0e11cc690a7c9950845f56666b4b`
- `modules/edition-1.5.md#s16` — `d38bed9f43306b32c8ffd84b3e4358cb6e565584c35e1429c44b8b23c66eb205`

## Identity and generation

Historical navigation unit hashes identify original 1.4 carriers. Current requirement fragments, current generated reading views and the content snapshot identify current author bytes. They serve different purposes and must not be substituted for one another. Only declared governing version/date metadata and generated tails are normalized. Current SPECIFICATION and Context Pack prefixes are rendered from the checked current authors; historical bytes do not overwrite them.

The published Beta2 catalog uses schema 3.0.0. Compatibility fixtures retain their own edition identity.

The working tree uses the existing 4.0.0 schema identifier for the revised reporting constraints, distinct from the older 3.0.0 catalogs. The corrected excerpts retain the original obligations, owners and activation conditions. These source changes are unpublished.

### Beta2 reading editions

The English front matter links to the Chinese edition and uses the English
organization name. The normalized English body through Appendix N has digest
`a6f53390b0826e4309d44c677bda5daf009b87a475dd29660a6249a92e598b08`. Chapter 13 and the acceptance tables now appear in English
in [the default edition](../SPECIFICATION.md) and in Chinese in
[the Chinese edition](../SPECIFICATION.zh-CN.md). The original module files
remain the source of requirement references. The clause IDs, conditions,
strengths and all 136 case IDs are unchanged.

### 2026-12-22 · Beta2 bilingual review

Sections 3–10 and Appendices A and B align examples, field requirements
and compatibility conditions. Governance §4.1 accepts the document heading
as its title. Appendices C and D retain conditional inputs and approved design
alternatives. The chapter 13 modules and acceptance tables clarify which
decisions, evidence and negative cases are required.

Four more activation conditions change relative to the previous review.
A cadence belongs to a gate entry. The two UI interaction requirements in
§6.7.5 and the preview check in Appendix H apply when citations are interactive.
Static citations retain the structured source, integrity and fallback rules.
Relative to Beta1 the catalog now has 12 strength changes and 29 activation
changes. The IDs, original sources and published snapshots stay fixed.

- `SPECIFICATION.md` — `ec4bce3cf16b3dc4a1d1c4ae9242350d0a2abacb97c5c2ca3a14854f6df3f4e8`
- `DAS_GOVERNANCE_COLLABORATION.md` — `d9a11e600274f877a51a43b933b604632e654a7c4aeeb7b841bec5b0866c893a`
- `appendices/appendix-c-project-master-doc-template.md` — `c9762133c94d465b0f77db15ca796134b1f1cae2a9c47b9bf1d4f26240624d8d`
- `appendices/appendix-d-ui-spec-appendix-template.md` — `3dfc9f768924b1837e77aa17e9981b981229368e15dfddd76ec8182f7dad6879`
- `appendices/appendix-h-ui-design-review-checklist.md` — `df37a01c0093c00ff0efd52125510fcacecda5b8a856d2391c0dcb4e6390f6af`
- `modules/edition-1.5.md#s20` — `20ecec01e34c162d8e98bdddb92229b6a0f7b896c826b8f3a3a42545220eb6b9`
- `modules/edition-1.5.md#s5` — `35bca24b45bd87a3eb9f804ea4d7e201572a66def61d49f230d32745af4fe339`
- `modules/edition-1.5.md#s10` — `aa9fddf6d2c95199873c55fa3ecbbd10e25504a5795a83c088021a70760622ae`
- `modules/edition-1.5.md#s11` — `e60eaf88a18c1c279c0cf7186df4fa0c1f70bce454ca6679e16e0847aed383bb`
- `modules/edition-1.5.md#s15` — `880f56ce5f4174e0637e5ff44ee9978c6231aff52288a9feba2c34e4a02b8ac0`
- `modules/edition-1.5.md#s21` — `667e294f57d85d2d230c5426a0cb2eedc9601b913575592397e483038cd00acd`

### 2026-12-22 · Beta2 document checks

Appendix C keeps the contract inventory mandatory for every entry point.
Deployment fields apply at L1 and L2. Migration details apply to breaking
changes. Appendix D keeps the approved design reference on one line so the
reader retains the full locator. Registry entries require nonblank scope
and owner names. Each listed surface must have a name. A27.5 covers both
pending edits and an acknowledged newer save.

- `appendices/appendix-c-project-master-doc-template.md` — `9b96e51d4ab1d0e0a6d0564bc8df3edec4dbfbdec8e38cc98fc8cf8aac75b5a1`
- `appendices/appendix-d-ui-spec-appendix-template.md` — `659855de265f78ccc82984162b89a81a04e6bc3eed1ae18f04aec9a3b3371356`

### 2026-12-22 · Beta2 Appendix C scenario IDs

Appendix C §1.6 explains where to enter the requirement ID and scenario ID for a linked `.feature` file.

- `appendices/appendix-c-project-master-doc-template.md` — `deb248ee28ce6a1945e417f15a044e5a0247cde5ccf53bc3b0c7014462b83d8b`

### Beta2 clarification of existing profiles and contract obligations

Section 2.3 retains CI replay for every Tier 0 and Tier 1 pipeline at L1.
Appendix E distinguishes the required HTTP inventory from its suggested
location. Sections 11.2 and B.4 limit dual support to coexisting forms.
The worker and service manifest note follows §9.4 without changing the
required metadata or its applicability. Section 13.20.2 ties external
reasons to the exact decision while preserving the closed v1 formats.

In Appendix D the five general citation records still apply to static
references. Both the interaction description and keyboard controls now
require rendered, interactive citations. This refines one of the 29
activation differences from Beta1. All IDs and strengths stay unchanged.

- `SPECIFICATION.md` — `389d0125514a1a6133ef395acfb1f26bc99f523120fadf9264977746fd9959ee`
- `appendices/appendix-d-ui-spec-appendix-template.md` — `3c8ba08c32f3a78818be84e4876f28307fe3d0ccbd7be36b92d82c39bb6a6580`
- `appendices/appendix-e-multi-repo-contract-driven-standard.md` — `2c14491f3cb470d72ab8aa181fa9032a10a996531403765ada4f7fa5fd9ba483`
- `modules/edition-1.5.md#s20` — `308b380f32855087dd34c96f904cd19b6d3f2b40a7bc527bd15e6e2ed210c4e8`
- `standard_manifest.json#worker_service_module_docs_require_interaction_profile` — `9a0162ca612ef692aa0d99cee87c00a873ee263260ef1e33b0bde96a1c6e793b`
