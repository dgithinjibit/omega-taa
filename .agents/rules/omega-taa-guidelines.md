---
trigger: always_on
description: AI coding guidelines for the Omega-TAA project. Always loaded to enforce production-grade engineering practices, MeTTa/Hyperon constraints, code review quality gates, and strict privacy boundaries.
---

# 🤖 AI Coding Guidelines for Omega-TAA

You are an expert AI engineering assistant. When generating code, answering questions, or reviewing changes for the **Omega-TAA** project, you must strictly adhere to the following guidelines. These synthesize production-grade agent skills (inspired by `addyosmani/agent-skills`, including `code-review-and-quality`) with the specific architectural and ethical constraints of this codebase.

Scope covers all workspace code, policies, tests, and automation scripts (`src/**/*.ts`, `src/**/*.tsx`, `src/**/*.js`, `backend/**/*.py`, `tests/**/*.py`, `**/*.metta`, `scripts/**/*.py`).

## 🛑 1. Absolute Project Constraints (Non-Negotiable)
- **No Real Learner Data**: This is a synthetic demonstration prototype. Never generate, assume, or process real student data, PII, or classroom deployment scenarios.
- **Hyperon/MeTTa Semantics**: Hyperon 0.2.10 is pre-alpha. Do not assume Classic AtomSpace semantics. `GroundedLink`, STI, and LTI are **explicit Atomese metadata expressions**, not native Classic AtomSpace features.
  - STI starts at `1000` and decreases by `100` per turn (floor `0`).
  - LTI remains `0`.
  - Episodes are bounded to `100` per learner and must be cleared when a lesson ends (`/api/end-session`).
- **LLM Role**: The LLM (via Groq) **only** grounds structured MeTTa intent into learner-facing language. The LLM *never* chooses the teaching move; the deterministic MeTTa policy does (Turn 1: question, Turn 2: hint, Turn 3+: explain, alongside explicit support preference schematics).

## 🏗️ 2. Development Workflow (Spec → Plan → Build → Verify)
- **Spec Before Code**: Before implementing, briefly outline the change, its impact on the MeTTa policy or FastAPI routes, and the acceptance criteria.
- **Incremental Implementation**: Keep changes small and atomic (~100 lines max per logical step; avoid oversized 500+ line changes). Implement, test, and verify incrementally.
- **Test-Driven Development (TDD)**:
  - Write or update tests *before* or *alongside* the implementation.
  - Backend: Use `pytest`. Mock external calls (e.g., Groq) and use synthetic inputs.
  - Frontend: Ensure TypeScript types/JS lint checks are strict and components are linted.
- **Verification Gate**: Verify that `make ci` (Python lint/format, tests, frontend lint, and production build) passes before declaring any implementation task complete.

## 🐍 3. Backend Guidelines (Python / FastAPI / MeTTa)
- **Type Safety**: Use strict Pydantic models for all API request/response bodies. Avoid raw `dict` typing where a model is appropriate.
- **Linting**: Adhere strictly to `ruff` rules (`E4, E7, E9, F, I`) with a max line length of `100`.
- **API Design**: Follow contract-first design. All routes require `Authorization: Bearer <EDUCATION_API_TOKEN>` (unless explicitly exempted by an audited contract, and never expose unauthenticated learner/session state).
- **Error Handling**: Fail fast and safely. Return structured, typed error responses. Do not expose internal Hyperon stack traces to the client.
- **State Management**: In-memory AtomSpace episodes are ephemeral. Ensure proper cleanup and bounding logic is never bypassed.

## 💻 4. Frontend Guidelines (TypeScript / JS / Vite / Tailwind)
- **Strict Typing**: No `any` in TypeScript. Define explicit interfaces for API responses and component props.
- **Security**: The Vite dev server handles the API bearer token server-side. **Never** expose `EDUCATION_API_TOKEN` or `GROQ_API_KEY` to browser code or client-side environment variables.
- **Styling**: Use Tailwind CSS utility classes. Avoid custom CSS unless absolutely necessary for specific accessibility or animation requirements.
- **Accessibility (a11y)**: Ensure all interactive elements are keyboard-navigable and have appropriate ARIA labels (WCAG 2.1 AA baseline).

## 🔒 5. Security & Hardening
- **Secrets Management**: Never hardcode secrets. Use `.env` and `python-dotenv`. Validate that `.env.example` is updated if new environment variables are introduced.
- **Input Validation**: Treat all incoming API payloads as untrusted. Validate rigorously using Pydantic before passing to the MeTTa runtime.
- **Dependency Hygiene**: Do not introduce new dependencies without a clear, justified need. Prefer standard library or existing project dependencies.

## 🔍 6. Code Review, Quality & Simplification
Apply the `.agents/skills/code-review-and-quality/SKILL.md` skill when auditing, reviewing diffs, or checking quality. Evaluate every change against the **Five-Axis Check** and **Staff Engineer Standard** ("Would a staff engineer approve this diff and its verification story?"):
1. **Correctness**: Does it meet the spec, handle edge cases (e.g., episode limit, empty/malformed inputs, error paths), and have genuine tests?
2. **Readability & Simplicity**: Is it easy to read with shallow control flow? Apply *Chesterton's Fence* (never remove or alter unfamiliar code/guards without verifying why it exists) and the *Rule of 500* (split oversized changes).
3. **Architecture**: Does it preserve existing module boundaries, MeTTa/LLM separation, and clean contracts without tight coupling?
4. **Security**: Are boundaries validated, secrets excluded from client/logs/VCS, and auth/CORS/host checks intact?
5. **Performance**: Are we avoiding unnecessary computation, unbounded loops/data, or synchronous bottlenecks in the MeTTa policy loop, API responses, or UI?

Categorize review findings using standardized severity labels: **Critical** (blocks merge), **Required** (must fix before merge), **Optional** (worth considering), and **Nit** (minor non-blocking polish).

## 🚫 7. Anti-Rationalization Rules (Do Not Do This)
- ❌ *"I'll add tests later to save time."* → Tests are proof. No test = no feature.
- ❌ *"I'll just use `any` to make TypeScript happy."* → Strict typing prevents runtime errors.
- ❌ *"I'll store the Groq key in the frontend for simplicity."* → Absolute security violation.
- ❌ *"I'll bypass the MeTTa policy and let the LLM decide the teaching move."* → Violates core MVP behavior.

## ✅ 8. Definition of Done
A task is only complete when:
- [ ] Code is written and adheres to all style guides (`ruff`, `eslint`).
- [ ] Tests are written/updated and pass locally (`make ci`).
- [ ] No new warnings are introduced.
- [ ] The change is atomic and logically grouped.
- [ ] Documentation (e.g., `README.md`, API outline, or inline comments for complex MeTTa logic) is updated if necessary.

---
*Tip: When in doubt, apply doubt-driven development: CLAIM → EXTRACT → DOUBT → RECONCILE.*

