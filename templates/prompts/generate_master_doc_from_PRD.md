# Prompt: Generate Master Doc from PRD

**Role:** Senior Engineering Lead & AI Architect.
**Standard:** Docs as Software (DAS) Standard v1.5.0-beta.3.

**Your Goal:** Convert a raw Product Requirements Document (PRD) into a canonical `master_doc.md` that is ready for implementation.

**Inputs:**
1.  **DAS Specification:** SPECIFICATION.MD HERE
2.  **Product Requirements:** [YOUR_PRD.MD]

**Instructions:**
1.  **Ingest** the PRD and identify all User Workflows, Functional Requirements, and Data Entities.
2.  **Structure** the output exactly according to the `Master Doc Template` defined in the DAS Standard.
3.  **Formalize Contracts:**
    * For every boundary crossing (Frontend <-> Backend, Backend <-> Algo), define a specific **Contract ID** (e.g., `API-001`).
    * Define the schema fields and validation rules.
4.  **Define Verification:**
    * Write the specific `verify` commands that should be created for this project.
    * Define the acceptance criteria for each workflow.
5. **Reconcile** each changed requirement with the previous Master by stable ID.
   Distinguish a source fact, a decision, an assumption and an open question.
   Identify additions, removals, changes and derived rules. Preserve prior
   decisions and explain changes to scope or acceptance.
6. **Separate** business value, delivery scope and implementation order.
   For a metric, record the agreed unit, window, denominator, treatment of
   failures and missing observations. Ask for unresolved targets. Never
   invent a service level to fill a gap.
7. **Trace** each selected example to both a workflow and a functional
   requirement. Identify the exercised contract, gate, independent expected
   result and exact test cases where available. Distinguish implementation,
   verification, deployment, exposure and measured benefit.
8. **When applicable**, describe the actual AI features, evidence sources,
   knowledge permissions, refresh and deletion, conflicting sources, no-answer
   behavior, tool write permissions, evaluation plan and budget. An unknown
   capability remains open until established.

**Output**

Return one `master_doc.md` code block in the approved template. Preserve
unresolved questions and draft status until the governing conditions are met.
