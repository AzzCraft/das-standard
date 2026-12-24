# Appendix D - UI Spec Appendix Template

<a id="appendix-d-ui-spec-template"></a>

### UI Spec Appendix — Template (v1)

#### Document Control
- **Doc ID**: `{{DOC_ID}}`
- **Owner**: `{{OWNER}}` (canonical machine-check field)
- **Status**: `{{STATUS}}` (`draft | active | frozen | deprecated`)
- **Version**: `{{VERSION}}` (SemVer recommended)
- **Governing standard**: `{{ENGINEERING_STANDARD_PATH_OR_URL}}`
- **Last updated**: `{{LAST_UPDATED_YYYY_MM_DD}}`
- **Scope**: UI/UX behavior, workflow-to-screen mapping, interaction states, contracts, and test hooks for `{{PROJECT_OR_SURFACE}}`.
- **Parent Master Doc**: `{{MASTER_DOC_PATH}}`
- **Interaction profile**: `{{standard_ui|hfvi_canvas_webgl_game}}`
- **Owner details**: PM `{{OWNER_PM}}`, Design `{{OWNER_DESIGN}}`, Eng `{{OWNER_ENG}}`
- **Approved design baseline**: `{{FIGMA_OR_PROTOTYPE_URL}}` (Identify the source, fixed version and location on one line, including approved alternatives to Figma or a prototype.)
- **Design system / tokens**: `[[DESIGN_SYSTEM_LINK_OR_PATH]]`
- **Asset directory (repo)**: `docs/assets/ui/{{YYYYMMDD}}/` (recommended)

---

#### 0. Purpose and scope

This appendix makes **UI/UX behavior implementable and testable** when words alone are ambiguous.

It is the canonical reference for:

- **screens** and their **states** (loading/empty/error/permission/degraded),
- **user interactions** (click/keyboard/gesture), validation, and side effects,
- mapping workflows that use screens to **Screens (UI-###)** and the applicable **Contracts (API/JOB/EVT/ID)**,
- visual/interaction **fixtures** for testing and for AI agents (exported images, short recordings).

Non-goals:
- It is **not** a pixel-perfect design spec replacing the design tool.
- It does **not** document internal UI component implementation details.

---

#### 1. Principles and conventions

##### 1.1 Stability and identifiers

- **MUST:** Use stable **Screen IDs**: `UI-001`, `UI-002`, …
- **MUST:** If the app has routing, each screen MUST map to a stable **Route ID** (recommended to store in `contracts`).
- **MUST:** Critical interactive elements MUST have stable test selectors (e.g., `data-testid`) for E2E tests.  
  Treat these selectors as **identifier contracts**: do not change without updating tests + this appendix.
- **SHOULD:** Telemetry event names and properties SHOULD be treated as contracts (stable naming; versioned when breaking).

##### 1.2 How to include visuals and interactions

When behavior is hard to describe in words:

- **MUST:** For an approved interactive-prototype baseline, link the interactive prototype and embed enough exported images to disambiguate behavior. For an approved alternative baseline under S16, link its fixed version/digest and stable locator and provide the state/interaction descriptions needed to disambiguate behavior; an unavailable prototype or frame ID is not fabricated.
- **SHOULD:** Prefer **annotated PNGs** for key states.  
- **MAY:** Include a short **GIF/MP4** (5–20s) for interactions/animations that require motion to understand.
- **MUST:** All embedded visuals MUST use **scrubbed / synthetic data**. No production PII.
- **MUST:** Every embedded image/video MUST include:
  - caption describing the intended behavior in words,
  - owner + last-updated date,
  - what decision/requirement it supports (link to `W# / F-### / FR-###`).

Recommended file naming:
- `UI-001__create-course__empty.png`
- `UI-001__create-course__error_invalid-title.png`
- `UI-001__create-course__interaction_drag-drop.mp4`

##### 1.3 Traceability rule

- **MUST:** For CLI-only and background workflows without screens, record the actual entrypoint and applicable contracts. Each workflow in the Master Doc that uses a screen MUST map to
  - at least one Screen ID `UI-###`,
  - at least one Contract ID (`API-### / JOB-### / EVT-### / ID-###`) if the step crosses a boundary.

---

#### 2. Screen inventory (required)

| Screen ID | Name | Surface | AI interaction mode | Route ID | Primary workflow(s) | Feature ID(s) | Design link | Notes |
|---|---|---|---|---|---|---|---|---|
| `UI-001` | `{{SCREEN_NAME}}` | `web\|h5\|admin\|mobile` | `{{AI_INTERACTION_MODE}}` | `[[ROUTE_ID]]` | `W1, W3` | `F-001` | `[[APPROVED_DESIGN_LOCATION]]` | `{{SCREEN_NOTES}}` |

Notes:
- **MUST:** Every Screen ID (`UI-###`) MUST correspond to a named Frame or a stable location in an approved, version-pinned alternative design baseline. Record its version/digest and locator; for example an approved UI Spec revision plus `#screen-orders`, rather than a fabricated frame ID (S16).
- Use `static` for screens without AI or with a synchronous AI response. For the latter, name the AI action in Notes (for example, “Synchronous AI summary”) and specify its applicable AI states in §4. Use `streaming` for incremental output and `async_job` for a background job.
- **SHOULD (advanced):** Automate this via the design-to-code traceability check described in §6.6 (detect orphaned specs and rotting links).

---

#### 3. Workflow-to-screen maps (required for workflows that use screens)

> Provide a map for each workflow that uses a screen. For a workflow without screens, record the entrypoint and contracts under §1.3 and omit this map.

##### W1 — `{{WORKFLOW_NAME}}`

| Step | User intent | Screen ID | UI action | System effect | Contracts | Success UI | Failure UI |
|---:|---|---|---|---|---|---|---|
| 1 | `{{INTENT}}` | `UI-001` | `{{CLICK/TYPE/...}}` | `{{API call / job create}}` | `API-001, ID-003` | `{{SUCCESS_UI}}` | `{{FAILURE_UI}}` |

Optional diagram (Mermaid flowchart):

```mermaid
flowchart TD
  A[UI-001: {{SCREEN_NAME}}] -->|submit| B[API-001: {{ENDPOINT}}]
  B --> C{JOB-001 created?}
  C -->|yes| D[UI-002: {{STATUS_SCREEN}}]
  C -->|no| E[UI-001: show error state]
```

---

#### 4. Per-screen specification (repeat for each Screen ID)

##### UI-001 — `{{SCREEN_NAME}}`

**Purpose / user value** `{{WHAT_USER_IS_DOING_HERE}}`

For a screen with an HFVI surface, reference the relevant VIS Scene IDs from Appendix K (§6.8.2).
**AI interaction mode**  
`{{AI_INTERACTION_MODE}}`
- Streaming contract (if applicable): `STREAM-###`
- Citation contract (if applicable): `CIT-###` / `AnnotatedContent`

**Entry points**
- From: `{{PREV_SCREEN_OR_DEEP_LINK}}`
- Preconditions: `{{AUTH/PERMISSIONS/STATE}}`

**Primary states (required)**

| State ID | Name | When shown | Visual reference | Acceptance notes |
|---|---|---|---|---|
| `S0` | Loading | `{{LOADING_WHEN}}` | ``assets/ui/{{YYYYMMDD}}/UI-001__loading.png` (example asset path)` | `{{LOADING_NOTES}}` |
| `S1` | Empty | `{{EMPTY_WHEN}}` | ``assets/ui/{{YYYYMMDD}}/UI-001__empty.png` (example asset path)` | `{{EMPTY_NOTES}}` |
| `S2` | Ready | `{{READY_WHEN}}` | ``assets/ui/{{YYYYMMDD}}/UI-001__ready.png` (example asset path)` | `{{READY_NOTES}}` |
| `S3` | Error | `{{ERROR_WHEN}}` | ``assets/ui/{{YYYYMMDD}}/UI-001__error.png` (example asset path)` | `{{ERROR_CODE/MSG_RULES}}` |
| `S4` | Permission denied | `{{PERMISSION_DENIED_WHEN}}` | `[[PERMISSION_IMAGE]]` | `{{POLICY}}` |


**AI-native states (required if this screen includes AI interaction)**

> Document the states that apply to the AI action, including synchronous replies. A local UI update alone does not require AI states.

| State ID | Name | When shown | Visual reference | Acceptance notes |
|---|---|---|---|---|
| `A0` | Thinking / Working | backend is compute-bound (RAG/tool calls/composition) | ``assets/ui/{{YYYYMMDD}}/UI-001__thinking.png` (example asset path)` | MUST be distinct from simple network loading |
| `A1` | Streaming | partial output is arriving | ``assets/ui/{{YYYYMMDD}}/UI-001__streaming.png` (example asset path)` | Define append vs replace behavior + scroll anchoring |
| `A2` | Repairing | system is attempting an automated fix after a recoverable failure | `[[REPAIR_IMAGE]]` | Must be cancellable; show what is being fixed |
| `A3` | Needs confirmation | AI proposes an action that requires user confirmation | `[[CONFIRMATION_IMAGE]]` | Must show object identity + impact; safe default is “Cancel” |
| `A4` | Cancelled | user/system cancelled generation | `[[CANCELLED_IMAGE]]` | Provide retry/regenerate affordance |

**Controls and interactions (required)** For an optimistic update, use the action’s Notes to describe how to roll back on failure and show a safe error (§6.7.4).

| Element | Stable test selector | Interaction | Validation | System effect | Contracts | Notes |
|---|---|---|---|---|---|---|
| `{{BUTTON_NAME}}` | `{{STABLE_SELECTOR}}` | click | `{{CONTROL_VALIDATION}}` | `{{API/JOB/EVT}}` | `API-001` | `{{ACTION_NOTES}}` |

**Client-side validation rules**
- V1: `{{RULE}}` → user message: `{{COPY}}`
- V2: `[[SECOND_RULE]]`

**Error mapping (user-visible)**
- `code: {{ERROR_CODE}}` → `{{UI_BEHAVIOR}}`
- `code: [[SECOND_ERROR_CODE]]` → `[[SECOND_ERROR_BEHAVIOR]]`

**Loading / progress / cancellation**
- Loading (network latency) indicator rules: `{{LOADING_RULES}}`
- Thinking/AI processing indicator rules: `[[THINKING_RULES]]` (use progress/stage summaries; distinguish from Loading)
- If the AI interaction mode is `streaming`, specify the `STREAM-###` contract, `append` or `replace`, scroll anchoring and how the user can stop generation (§6.7.2).
- Cancellation of a remote operation: `{{ALLOW|DISALLOW}}` (and why). Stopping generation is required for streams even if the remote operation cannot be cancelled. Do not assume it was undone.


**Citations / references (required if the screen renders citations)**

- Citation contract: `CIT-###` (or `AnnotatedContent` per §4.4.9)
- Rendering: `inline markers | footnotes | side panel`. Keep static footnotes readable.
- Marker syntax / span rules: if marker-based, specify `markers.syntax` (default `[[ref:{refId}]]`); if offset-based, specify `offsetUnit` and rendering behavior for spans.
- Integrity handling: UI behavior for `integrity.status = ok|partial|invalid`.
- Interaction (if supported): `hover preview | click open panel | click open source`
- Fallback: behavior when references are missing/malformed
- Interactive citations only: keyboard navigation and screen-reader labels for each control (§6.7.5).

**Telemetry (recommended)**
- Events emitted: `EVT-###` / `{{eventName}}`
- Properties: `{{PROPERTY_SCHEMA_OR_LINK}}`

**Accessibility (required)**
- Keyboard navigation: `{{KEYBOARD_REQUIREMENTS}}`
- Screen reader / ARIA: `{{SCREEN_READER_REQUIREMENTS}}`
- Focus management: `{{FOCUS_REQUIREMENTS}}`
- Contrast / motion reduction: `{{CONTRAST_AND_MOTION_REQUIREMENTS}}`

**Responsiveness (required if multi-device)**
- Breakpoints: `[[BREAKPOINTS]]`
- Layout changes: `[[LAYOUT_CHANGES]]`

**Copywriting / i18n (if applicable)**
- String keys: `[[STRING_KEYS]]`
- Localization notes: `[[LOCALIZATION_NOTES]]`

---

#### 5. Design system and component contracts (recommended)

- Design tokens source: `[[DESIGN_SYSTEM_LINK_OR_PATH]]`
- Shared components used/introduced:
  - `COMP-001 {{ComponentName}}` — props/events contract link: `[[STORYBOOK_OR_DOC_LINK]]`

---

#### 6. UX non-functional requirements (recommended)

- Perceived performance targets: `{{P95_INTERACTIVE_TIME_BUDGET}}`
- Skeleton/loading guidance: `{{SKELETON_GUIDANCE}}`
- Offline / poor network handling: `{{OFFLINE_BEHAVIOR}}`

---

#### 7. Test plan mapping (required for critical flows)

- **E2E smoke scenarios** (Playwright/Cypress/etc.):  
  - `smoke-ui-01`: covers `W1` (`UI-001 → UI-002`)  
- **Visual regression**: `{{YES/NO}}` (tool + baseline location)  
- **Contract fixtures referenced**: `{{FIXTURE_IDS}}`

On failure, tests SHOULD capture:
- screenshot(s)
- DOM snapshot / trace
- correlation IDs / request IDs
- pins manifest / environment versions

---

#### 8. Change log (append-only)

| Date | Version | Author | Summary | Links |
|---|---:|---|---|---|
| `{{YYYY_MM_DD}}` | `{{VERSION}}` | `{{AUTHOR}}` | `{{SUMMARY}}` | `[[PR/ADR]]` |

---

#### 9. Open questions (must be tracked)

| ID | Question | Owner | Blocker? | Target date | Notes |
|---|---|---|:---:|---|---|
| `UIQ-001` | `{{QUESTION}}` | `{{QUESTION_OWNER}}` | Y/N | `{{DATE}}` | `{{QUESTION_NOTES}}` |
