# Component Integration Baseline

- Baseline ID: CIB-001
- Version: 0.1.0
- Status: DRAFT; integration gate CLOSED
- Created: 2026-12-30
- Runtime target: RMOS
- Scope: Prompt Compiler, PAL, CLOS, RMOS
- Supersedes: none

## 1. Purpose

Establish an evidence-backed authority map, component boundaries, proposed interfaces, state ownership and mandatory tests before integration. This is an implementation baseline, not a claim that the four components are integrated or production-ready.

## 2. Competing hypotheses and confidence

| Hypothesis | Confidence after inspection | Assessment |
|---|---:|---|
| H1: the four components are already coherent and mainly need wiring | 5% | No shared executable contract or end-to-end test was found. |
| H2: the components are complementary but need a formal integration contract | 55% | Responsibilities can be separated and each component has at least a design or implementation artifact. |
| H3: substantial implementation remains before integration | 40% | Compiler normative specifications are stubs; PAL release authority is unresolved; CLOS is a local reference; RMOS execution is an unmerged feature branch. |

These are structured expert judgments, not statistical probabilities. They are not additive evidence scores and should be updated only when new source or test evidence warrants it.

### Evidence inspected

1. Prompt Compiler README and architecture baseline in the private GitHub repository.
2. Prompt Compiler Spec 0–4 files and the conformance directory placeholder.
3. PAL v0.2 pal.mjs source and v0.2/v0.9 README and validation records in the Project Library. Current-turn syntax and CLI paths were executed against the retrieved v0.2 file.
4. CLOS v0.1 README and historical source-level test record. The historical record reports 3/3 bundled self-tests; this result was not rerun in this turn.
5. RMOS main README, application entry point and API router.
6. RMOS PR #3 changed-file inventory, execution router, service, schemas, tests, SQL migration and CI workflow.

### Evidence limits

- No complete PAL v0.9 source repository or bundle was established.
- CLOS v0.1 source bundle was not re-materialized in this turn. Its prior test result is historical evidence, not a fresh result.
- RMOS PR #3 is open and unmerged. A successful CI run was recorded in earlier project context; no new CI run is claimed here.
- No database migration was applied, no production deployment was made, and no external integration was exercised.
- Static inspection identifies a plausible concurrency defect; a deterministic concurrent test is required to establish runtime behavior.

## 3. Component authority and maturity

The machine-readable authority register is in component-authority-registry.yaml.

### 3.1 Prompt Compiler

Authoritative architecture source: VineetGupta116/prompt-compiler, reference/architecture-baseline.md on main.

The document defines Prompt Compiler v3.0 / Intent Compiler as a compiler of ambiguous natural-language requests into validated, explainable, model-agnostic execution specifications. It requires a validated intermediate representation (IR), generated output derived from that IR, provenance and intent preservation.

The repository README describes the architecture as frozen but says implementation has not started. Specs 0–4 are stubs. The conformance directory contains only .gitkeep.

Decision: the architecture baseline is authoritative for design principles only. The repository is not an implemented compiler and has no passing conformance suite. Complete the normative IR and pass contracts before writing an integration adapter.

### 3.2 PAL

Only directly retrievable executable source established: Project Library pal.mjs, source header PAL v0.2, SHA-256 5b06cd15e9b9d64e62307872941a8b9a152cc4841f9e5b0c8e87a18dd339e506.

A separate README describes PAL v0.9. The inspected v0.2 source and v0.9 README are not interchangeable evidence. The independent validation record explicitly identifies the mismatch.

The v0.2 source contains a deterministic trigger, permission allowlist, explicit approval decision, pre/post hooks, one capability, one tool, a hard-coded demo integration, verification and in-memory state transitions. It does not provide persistent state, a real identity or approval service, a scheduler, a queue or external MCP transport.

Current-turn observations: node --check passed. Manual, scheduled and event CLI paths returned PROMOTED; missing record and unsupported trigger returned BLOCKED. The scheduled CLI uses a fixed historical timestamp and does not call Scheduling.create. The demo integration and state store are in-memory. Approval consumes an explicit decision; there is no approval UI or identity provider.

Decision: PAL v0.2 is an archived reference implementation only. PAL v0.9 is an unverified design description until matching source and tests are located. Neither version is approved as an RMOS runtime dependency. Reimplement only the required policy contract behind a stable interface after version reconciliation.

### 3.3 CLOS

Reference authority: CLOS v0.1 local reference implementation and its README. The README specifies a bounded local action, explicit authorization, append-only JSONL events, restart recovery, artifact read-back and SHA-256 verification.

The historical audit identifies bundle SHA-256 51d802ad2da0f8e7d8c6b8a219a76a8d1a590b2e09f800365ea47910d29d82d1 and reports 3/3 self-tests passed.

Decision: CLOS is the reference for verification and recovery invariants, not a second runtime task manager. Its local filesystem ledger must not become a parallel authority alongside RMOS persistence. Port its invariants into RMOS-owned durable records and tests.

### 3.4 RMOS

Target runtime repository: VineetGupta116/rmos.

Main is a FastAPI/Next.js scaffold. PR #3, branch feat/verified-execution-slice, adds an allowlisted uppercase_text action, API token check, PostgREST adapter, task table migration and three pure-function tests.

The PR is open and unmerged. The execution module is not present on main as inspected. Its current lifecycle is queued, running, succeeded, failed.

The execute endpoint reads task status and later patches status to running in separate operations. Two concurrent callers can both observe queued and execute. The update is not a conditional compare-and-set. The migration does not yet add an event ledger, idempotency key, approval record, execution lease, attempt counter or payload hash.

Decision: RMOS is the sole intended runtime and durable state owner, but PR #3 is a prototype vertical slice, not an integration-ready execution service. Fix concurrency and persistence semantics before accepting it as the integration host.

## 4. Target architecture

User request -> Prompt Compiler -> validated Intent IR -> RMOS validation and registration -> PAL policy decision -> RMOS atomic claim -> allowlisted action adapter -> independent verification -> RMOS durable terminal state and audit events.

### Responsibility boundaries

| Concern | Owner | Must not be owned by |
|---|---|---|
| Meaning, intent, constraints, provenance, compiler diagnostics | Prompt Compiler | PAL, CLOS, RMOS |
| Trigger validation, capability/action permission, approval policy decision | PAL policy interface | Prompt Compiler, CLOS |
| Task record, lifecycle, concurrency, retries, durable audit trail | RMOS | PAL in-memory state, CLOS local ledger |
| Verification rules/patterns and recovery invariants | CLOS-derived contract, implemented by RMOS | Separate CLOS production state store |
| Actual side effect | RMOS allowlisted action adapter | Prompt Compiler |

### Single-state-owner invariant

RMOS persistence is the sole authority for task status. Every other component may return a decision, event, observation or verification result, but cannot independently mark a task complete. A task is successful only after RMOS persists the verified result and corresponding audit event.

### Proposed lifecycle

RECEIVED -> COMPILED -> VALIDATED -> AWAITING_APPROVAL -> QUEUED -> CLAIMED -> RUNNING -> OBSERVED -> VERIFIED -> SUCCEEDED

Terminal alternatives: REJECTED, BLOCKED, FAILED, CANCELLED.

Rules:
- Invalid or incomplete IR cannot be queued.
- Approval must be explicit, attributable and bound to the immutable action specification, including payload digest.
- Denied, missing, expired or mismatched approval cannot reach CLAIMED or RUNNING.
- Only one worker can atomically claim a queued task.
- A retry requires an explicit attempt and idempotency policy; it cannot silently repeat a non-idempotent side effect.
- SUCCEEDED requires persisted verification evidence, not merely a successful tool return.
- Terminal states cannot be promoted by a stale worker or later unverified response.
- State changes and side-effect receipts are durable and queryable.

## 5. Proposed integration contracts

These are proposed v0.1 contracts, not existing implemented schemas.

### 5.1 Prompt Compiler output: Intent IR

Minimum fields:
- schema_version
- request_id
- objective
- constraints[]
- scope: included, excluded, unknown
- action: logical action identifier, not executable code
- input: typed payload
- success_criteria[]
- authorization_required
- provenance per material field: explicit, inferred, defaulted, imported or generated
- confidence per material field
- unresolved[]
- validation: errors, warnings, blocking status
- source_refs[]

No component may silently convert an inferred/defaulted value into an explicit user instruction. The compiler must not grant permission or initiate a side effect.

### 5.2 PAL policy decision

Input: immutable task_id; authenticated actor context; action identifier and capability; payload digest; trigger mode; risk/approval class; policy version.

Output: decision_id; allow, deny or require_approval; approval_id and approver identity when applicable; bound_payload_digest; policy version; reason codes; timestamp and expiry.

A policy decision is not execution state. Approval must be persisted and validated by RMOS before a task can be claimed.

### 5.3 RMOS task record

Minimum fields: stable task ID and idempotency key; immutable validated IR snapshot and digest; action identifier and schema version; lifecycle status and version number; policy decision and approval reference; attempt number and lease/claim metadata; result, verification evidence and artifact digest; created/updated timestamps; append-only event references.

The service-role credential remains server-side. Client callers must not receive unrestricted database access.

### 5.4 CLOS-derived verification receipt

Minimum fields: task ID and attempt ID; action input digest; output/artifact digest; independent read-back result; named success criteria and per-criterion verdict; verifier identity/version; timestamp; terminal decision.

Verification must read persisted output independently. Comparing two in-memory values from the same function is insufficient for persistence claims.

## 6. Exact integration gates

Integration is prohibited until all mandatory gates pass:

1. Prompt Compiler normative IR and compiler-pass contracts are complete, versioned and covered by conformance tests.
2. PAL v0.2/v0.9 source conflict is resolved. The accepted policy interface has executable allow, deny, approval, replay and actor-binding tests.
3. CLOS-derived recovery and verification invariants are translated into RMOS-owned durable storage tests.
4. RMOS claim is atomic; a concurrent duplicate-execution test proves exactly one claim succeeds.
5. Approval is immutable and bound to the exact action/payload digest.
6. Idempotency and crash-recovery behavior are defined for each action class.
7. API, database, RLS/service-role, secrets and failure-path tests pass.
8. Cross-component end-to-end positive and negative tests pass from raw request through durable terminal state.
9. CI is green on the proposed integration branch and all migration tests run against an isolated database.
10. No component can report success without a durable RMOS verification receipt.

## 7. Implementation order

- B0 — Source authority: resolve PAL source/version; preserve hashes and exact references; confirm CLOS bundle/source identity.
- B1 — Prompt Compiler conformance: complete Spec 0–4 and build the IR schema plus golden/negative test suite.
- B2 — RMOS execution hardening: atomic claim, idempotency, leases, append-only events, immutable task payload, durable approvals and receipts.
- B3 — PAL policy adapter: implement the agreed policy contract behind an interface; do not import the v0.2 demo runtime as production code.
- B4 — CLOS-derived verifier: implement independent read-back, digest validation, restart recovery and fail-closed corruption handling in RMOS.
- B5 — Vertical integration: connect the four boundaries and run the complete matrix in integration-test-matrix.md.
- B6 — Staging only: apply migrations and deploy only after explicit operational approval and a green integration gate.

## 8. Self-critique and residual uncertainty

This baseline privileges executable source and inspected contracts over architecture language or historical success reports. It may understate useful behavior in unretrieved PAL versions or CLOS bundles. Treating a README as evidence of a complete capability would overstate readiness.

Largest unresolved issue: PAL authority. Second: whether RMOS feature branch has evolved since the inspected snapshot. Largest known technical risk: non-atomic task claiming. Largest architectural risk: allowing PAL, CLOS and RMOS to each own their own notion of task completion.

Do not expand scope to multi-agent autonomy, arbitrary MCP discovery, background scheduling or production deployment until the bounded single-action path passes all gates.

## 9. Change control

- Version this baseline independently of component releases.
- Update the authority registry whenever a source version is promoted or superseded.
- Every architecture change requires an ADR, affected contracts and regression tests.
- Never overwrite a source artifact whose authority or provenance is unresolved.
- A test result applies only to the exact source revision and environment recorded.
- Change integration-gate status only when evidence links and test outputs are attached.
