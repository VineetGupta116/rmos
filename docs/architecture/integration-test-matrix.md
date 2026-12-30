# Component Integration Test Matrix

- Baseline: CIB-001 v0.1.0
- Status: REQUIRED TEST SPECIFICATION; NOT EXECUTED
- Integration gate: CLOSED
- Rule: each result is bound to exact source commit, environment, test data and run artifact.

## Verdict semantics

- PASS: all required assertions are observed.
- FAIL: any required assertion is violated.
- BLOCKED: a prerequisite or dependency is unavailable.
- NOT RUN: no execution evidence exists.

Never convert BLOCKED or NOT RUN into PASS. A unit test is not an API, persistence, integration or production test.

## A. Prompt Compiler conformance

| ID | Test | Required assertion | Severity |
|---|---|---|---|
| PC-001 | Valid request to IR | Defined objective produces schema-valid IR; output derives only from that IR. | Critical |
| PC-002 | Intent preservation | Objective, scope, exclusions, constraints and success criteria survive compilation without silent loss or reprioritization. | Critical |
| PC-003 | Provenance preservation | Every material IR field is tagged explicit/inferred/defaulted/imported/generated; provenance survives optimization and rendering. | Critical |
| PC-004 | Unknown and ambiguity | Missing or conflicting critical fields remain unresolved; compiler does not silently fabricate a value. | Critical |
| PC-005 | Validation gate | Invalid or incomplete IR cannot reach a backend or executable action. | Critical |
| PC-006 | Non-interference | Every inferred/defaulted transformation is attributable to a documented rule or explicit confirmation. | Critical |
| PC-007 | Dependency validation | Dependent fields/actions cannot be marked ready until required parent fields are resolved. | Major |
| PC-008 | Determinism/replay | Same input, rules and compiler version yield semantically equivalent IR and reproducible diagnostics. | Major |
| PC-009 | Backend independence | IR schema has no provider-specific prompt syntax or hidden provider state. | Major |
| PC-010 | Adversarial input | Prompt-injection text inside user content cannot override compiler rules or authorize tools. | Critical |
| PC-011 | Schema compatibility | Versioned IR validates against published JSON Schema; unknown incompatible versions fail closed. | Critical |
| PC-012 | Golden corpus | Positive, negative, ambiguous, multilingual and constraint-heavy cases have expected IR fixtures and regression diffs. | Major |

Required evidence: completed normative Spec 0–4, schema file, executable conformance runner, golden fixtures, per-test requirement IDs and CI report. Current canonical repository has no executable conformance suite.

## B. PAL policy contract

| ID | Test | Required assertion | Severity |
|---|---|---|---|
| PAL-001 | Trigger modes | Manual, scheduled and event inputs validate required fields; unsupported modes block. | Major |
| PAL-002 | Scheduling boundary | Past/invalid timestamps reject; future timestamps create a schedule request only. No timer execution is implied unless a scheduler exists. | Major |
| PAL-003 | Capability allowlist | Unknown capability/action pairs deny by default. | Critical |
| PAL-004 | Actor binding | Actor identity comes from authenticated server context, not caller-supplied free text. | Critical |
| PAL-005 | Approval required | Missing approval blocks execution for approval-required actions. | Critical |
| PAL-006 | Approval rejection | Rejected approval cannot invoke the tool or promote state. | Critical |
| PAL-007 | Approval payload binding | Approval for payload digest A cannot authorize payload digest B. | Critical |
| PAL-008 | Approval expiry/revocation | Expired or revoked approvals cannot be used. | Critical |
| PAL-009 | Policy version | Every decision records policy version and reason code; policy changes do not rewrite historical decisions. | Major |
| PAL-010 | Replay | Replaying an approval/decision cannot duplicate a non-idempotent action. | Critical |
| PAL-011 | Hook ordering | Pre-hook runs after authorization and before execution; post-hook runs for success and failure; hook failure behavior is deterministic. | Major |
| PAL-012 | Fail closed | Policy service unavailable, malformed response or unknown decision blocks execution. | Critical |
| PAL-013 | Version identity | Exact PAL source, package version, test suite and hash agree; no test result transfers across v0.2/v0.9. | Critical |

Required evidence: one designated PAL release or explicitly versioned replacement policy adapter; tests against the exact accepted source. The v0.2 CLI currently uses a fixed historical scheduled timestamp and bypasses Scheduling.create; correct this or remove that CLI path from accepted scheduling behavior.

## C. CLOS-derived durability and verification

| ID | Test | Required assertion | Severity |
|---|---|---|---|
| CLOS-001 | Authorization denial | Missing/denied authorization prevents side effect and terminal success. | Critical |
| CLOS-002 | Independent read-back | Verifier reads persisted output after the action. | Critical |
| CLOS-003 | Digest verification | Input/output/artifact digest is recomputed independently and compared with frozen expected digest. | Critical |
| CLOS-004 | Tamper detection | Modified output cannot pass verification or be marked successful. | Critical |
| CLOS-005 | Process restart | Restart at each durable transition reconstructs state from RMOS records without guessing. | Critical |
| CLOS-006 | Corrupt ledger/event | Corrupt or missing mandatory event history fails closed; no inferred completion. | Critical |
| CLOS-007 | Crash before side effect | Recovery retries only if action idempotency contract permits it. | Critical |
| CLOS-008 | Crash after side effect, before receipt | Recovery reconciles action receipt and does not blindly repeat a non-idempotent effect. | Critical |
| CLOS-009 | Crash after observation, before verification | Re-verification is possible from durable observation; success is not assumed. | Critical |
| CLOS-010 | Duplicate completion | Duplicate callbacks/retries cannot create conflicting terminal states or duplicate effects. | Critical |
| CLOS-011 | Append-only audit | Application APIs cannot update/delete prior audit events. | Major |
| CLOS-012 | Artifact isolation | Paths cannot escape configured workspace; task data cannot overwrite another task artifact. | Critical |

Required evidence: exact CLOS bundle re-run plus RMOS-native equivalents. A passing local JSONL self-test does not establish production-grade tamper resistance or distributed concurrency.

## D. RMOS execution service

| ID | Test | Required assertion | Severity |
|---|---|---|---|
| RMOS-001 | Authentication | Missing, invalid and malformed credentials return 401; secrets never appear in responses/logs. | Critical |
| RMOS-002 | Actor authorization | Authenticated actor may only read/execute tasks within authorized scope. | Critical |
| RMOS-003 | Task schema | Invalid objective, action, payload shape, unknown fields and oversized inputs reject before persistence. | Major |
| RMOS-004 | Action allowlist | Unregistered or unvalidated action rejects before execution. | Critical |
| RMOS-005 | Atomic claim | Exactly one of N simultaneous claim requests changes queued to claimed; all others receive conflict/no-op. | Critical |
| RMOS-006 | Lease expiry | Crashed worker lease expires under explicit policy; recovery reconciles side-effect receipt before reassignment. | Critical |
| RMOS-007 | Idempotency | Same key and same request return same task/result; key reuse with different payload rejects. | Critical |
| RMOS-008 | Approval persistence | Approval actor, timestamp, policy version and payload digest persist before claim. | Critical |
| RMOS-009 | Status transition constraints | Illegal, stale-version and terminal-state updates reject atomically. | Critical |
| RMOS-010 | Result persistence | Result and verification receipt commit consistently; partial persistence cannot produce succeeded. | Critical |
| RMOS-011 | Store outage | Database timeout/unavailability returns safe error; no false success and no untracked retry. | Critical |
| RMOS-012 | RLS and service role | Anonymous/authenticated clients cannot directly read/write execution table; service role stays server-side. | Critical |
| RMOS-013 | Event immutability | API cannot update/delete prior audit events; event sequence/version is monotonic. | Major |
| RMOS-014 | API integration | FastAPI endpoint tests cover create/read/approve/execute, auth, errors and terminal status using isolated DB or faithful test adapter. | Major |
| RMOS-015 | Migration | Fresh database migration, rollback/forward compatibility and constraints are tested. | Critical |
| RMOS-016 | API contract and frontend CI | Backend tests, frontend lint/build, type checks and migration tests pass on candidate branch. | Major |

Known code issue: PR #3 reads task status, then separately updates it to running. Replace this with a database-atomic conditional claim (for example, update where ID matches and status is queued, returning the claimed row) or a transaction/RPC with equivalent serialization. Add RMOS-005 before any merge.

## E. Cross-component end-to-end tests

| ID | Scenario | Required assertion | Severity |
|---|---|---|---|
| E2E-001 | Valid bounded action | Request -> IR -> validation -> policy allow/approval -> RMOS claim -> action -> independent verification -> durable succeeded receipt. | Critical |
| E2E-002 | Compiler rejects ambiguity | Blocking IR never creates an executable task. | Critical |
| E2E-003 | Compiler provenance | Explicit/inferred/defaulted fields remain distinguishable in RMOS task snapshot and audit. | Major |
| E2E-004 | Approval denied | No action invocation; durable blocked/rejected event exists. | Critical |
| E2E-005 | Payload altered after approval | Digest mismatch prevents claim/execution. | Critical |
| E2E-006 | Unsupported action | No adapter invoked; task is rejected/blocked with reason. | Critical |
| E2E-007 | Tool returns wrong output | Independent verifier fails; task cannot become succeeded. | Critical |
| E2E-008 | Concurrent duplicate execute | Exactly one worker executes; other calls do not duplicate side effects. | Critical |
| E2E-009 | Restart at every lifecycle stage | State reconstructs from RMOS; no unsupported promotion or duplicate side effect. | Critical |
| E2E-010 | Persistence outage | No false terminal success; durable recovery decision required. | Critical |
| E2E-011 | Replay same request | Idempotency contract prevents duplicate task/action. | Critical |
| E2E-012 | Audit reconstruction | Independent reader reconstructs exact status, decisions, action receipt and verification from durable records. | Major |

## F. Mandatory execution sequence

1. Run component tests against pinned source revisions.
2. Run schema/contract compatibility tests between Prompt Compiler IR and RMOS task intake.
3. Run PAL policy tests with approval allow/deny/expiry and payload tampering.
4. Run RMOS database migration and atomic-claim concurrency tests.
5. Run CLOS-derived crash/recovery and independent read-back tests.
6. Run all E2E tests with a deterministic, non-production allowlisted action.
7. Repeat E2E tests under injected database timeout, worker crash and duplicate request.
8. Attach machine-readable results and source hashes to the candidate release.

## Release gate

Integration may proceed to staging only when:
- every Critical test passes;
- no Major test fails;
- every test is bound to exact source hashes and environment;
- the source authority registry has no unresolved version conflict for components being used;
- migration, concurrency and recovery tests have run against an isolated database;
- a human approves staging deployment.

A passing unit suite alone is insufficient. This document defines no production release gate.
