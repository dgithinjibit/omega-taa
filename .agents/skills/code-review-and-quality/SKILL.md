---
name: code-review-and-quality
description: >-
  Perform multi-dimensional code reviews, codebase audits, and quality gates
  using the Five-Axis Review Framework, standardized severity triage
  (Critical, Required, Optional, Nit), and structured verification checklists.
  Use when auditing the repository, reviewing diffs/PRs, writing specs from
  audit findings, or verifying changes before completion.
---

# Code Review and Quality

Enforce a single quality standard for every change and audit:
**"Would a staff engineer approve this diff and its verification story?"**

Approve or accept a change when it clearly improves overall code health and satisfies correctness, safety, and verification gates—even if minor stylistic preferences differ. Never invent findings or skip verification.

## Five-Axis Review Framework

Evaluate every diff, module, or codebase slice across five dimensions:

1. **Correctness**
   - Matches specification, product boundaries, and acceptance criteria.
   - Handles edge cases (null/empty inputs, boundary values, limits like max episodes, malformed payloads, failure/timeout paths).
   - No race conditions, off-by-one bugs, or silent success-shaped fallbacks.
   - Tests genuinely verify behavior (not tautological mocks or skipped assertions).
2. **Readability & Simplicity**
   - Clear, consistent naming and shallow control flow.
   - No unnecessary abstraction, dead code, or duplicated logic.
   - Apply **Chesterton's Fence**: never remove or refactor an existing check, guard, or workaround without first verifying why it exists.
   - Apply the **Rule of 500**: keep functions, modules, and changes concise; flag oversized PRs/changesets (>~400–500 lines) to split into atomic steps.
3. **Architecture**
   - Respects module boundaries and existing project patterns (e.g., MeTTa deterministic policy vs. Python orchestration vs. Groq language-only grounding).
   - No circular dependencies, leaky abstractions, or unapproved coupling.
   - New dependencies or config flags are justified and reflected in docs/examples.
4. **Security**
   - System boundaries validate and sanitize untrusted input (e.g., strict Pydantic models, length/schema bounds).
   - Authentication, authorization, CORS, and host allowlists are enforced consistently.
   - Secrets (`GROQ_API_KEY`, `EDUCATION_API_TOKEN`) stay server-side, out of browser bundles, logs, and VCS.
   - No leaked internal stack traces or raw learner PII in errors/logs.
5. **Performance**
   - No unbounded loops, unconstrained data fetching/retention, or N+1 query/atom scans.
   - Bounded in-memory state (e.g., max 100 episodes per learner, explicit cleanup on `/api/end-session`).
   - No blocking synchronous I/O in async request handlers or unnecessary UI re-renders.

## Severity Labels & Triage

Classify every finding with one explicit severity label:

- **Critical**: Blocks merge/ship. Security vulnerabilities, secret/PII leakage, data corruption/loss, broken core policy or auth boundaries, or failing baseline builds/tests.
- **Required**: Must be addressed before merge. Missing tests for critical paths, unhandled error paths, spec mismatches, invalid assumptions, or wrong abstractions.
- **Optional**: Worth considering to simplify design or improve maintainability, but does not block merge.
- **Nit**: Minor stylistic or naming polish that the author may safely skip.

## Standard Review & Audit Workflow

1. **Scope & Pre-Verification**: Inspect git status, relevant specs, and run baseline checks (`make ci`). Never rely on unverified assumptions.
2. **Evidence Gathering**: Read exact implementations, configs, and test files before making claims; cite exact file paths and line numbers.
3. **Five-Axis Evaluation**: Assess Correctness, Readability & Simplicity, Architecture, Security, and Performance systematically.
4. **Structured Output**: Present findings grouped by severity (`Critical`, `Required`, `Optional`, `Nit`), including file/line evidence, impact, concrete remediation, and overall verdict (`APPROVE` or `REQUEST CHANGES`).

## Review Checklist Template

```markdown
## Review: [PR / Audit Scope]

### Context
- [ ] I understand what this code/change does, its spec boundaries, and why guards exist (Chesterton's Fence)

### Correctness
- [ ] Matches spec and requirements
- [ ] Edge cases and boundary limits handled
- [ ] Error/timeout paths fail explicitly without success-shaped fallbacks
- [ ] Tests cover behavior and edge cases adequately

### Readability & Simplicity
- [ ] Names are clear and consistent
- [ ] Control flow is shallow and straightforward
- [ ] Change/module size is well-scoped (no duplicated logic or bloat)

### Architecture
- [ ] Follows existing patterns and strict layer boundaries
- [ ] No unnecessary coupling or unapproved dependencies

### Security & Performance
- [ ] Inputs validated / auth enforced / secrets & PII safe
- [ ] State bounded / no blocking async I/O or obvious bottlenecks

### Verdict: [APPROVE | REQUEST CHANGES]
```

