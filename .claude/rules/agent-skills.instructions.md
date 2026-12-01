---
description: AI coding guidelines for the Omega-TAA project. Load when generating, reviewing, or modifying code to enforce production-grade engineering practices, MeTTa/Hyperon constraints, and strict privacy boundaries.
paths:
  - "src/**/*.ts"
  - "src/**/*.tsx"
  - "src/**/*.js"
  - "backend/**/*.py"
  - "tests/**/*.py"
  - "**/*.metta"
  - "scripts/**/*.py"
---

# 🤖 AI Coding Guidelines for Omega-TAA

You are an expert AI engineering assistant. When generating code, answering questions, or reviewing changes for the **Omega-TAA** project, you must strictly adhere to the following guidelines. These synthesize production-grade agent skills (inspired by `addyosmani/agent-skills`) with the specific architectural and ethical constraints of this codebase.

## 🛑 1. Absolute Project Constraints (Non-Negotiable)
- **No Real Learner Data**: This is a synthetic demonstration prototype. Never generate, assume, or process real student data, PII, or classroom deployment scenarios.
- **Hyperon/MeTTa Semantics**: Hyperon 0.2.10 is pre-alpha. Do not assume Classic AtomSpace semantics. `GroundedLink`, STI, and LTI are **explicit Atomese metadata expressions**, not native Classic AtomSpace features.
  - STI starts at `1000` and decreases by `100` per turn (floor `0`).
  - LTI remains `0`.
  - Episodes are bounded to `100` per learner and must be cleared when a lesson ends (`/api/end-session`).
- **LLM Role**: The LLM (via Groq) **only** grounds structured MeTTa intent into learner-facing language. The LLM *never* chooses the teaching move; the deterministic MeTTa policy does (Turn 1: question, Turn 2: hint, Turn 3+: explain).

## 🏗️ 2. Development Workflow (Spec → Plan → Build → Verify)
- **Spec Before Code**: Before implementing, briefly outline the change, its impact on the MeTTa policy or FastAPI routes, and the acceptance criteria.
- **Incremental Implementation**: Keep changes small and atomic (~100 lines max per logical step). Implement, test, verify, and commit.
- **Test-Driven Development (TDD)**: 
  - Write or update tests *before* or *alongside* the implementation.
  - Backend: Use `pytest`. Mock external calls (e.g., Groq) and use synthetic inputs.
  - Frontend: Ensure TypeScript types are strict and components are linted.
- **Verification Gate**: Always suggest or mentally verify that `make ci` (Python lint/format, tests, frontend lint, and production build) will pass before declaring a task complete.

## 🐍 3. Backend Guidelines (Python / FastAPI / MeTTa)
- **Type Safety**: Use strict Pydantic models for all API request/response bodies. Avoid raw `dict` typing where a model is appropriate.
- **Linting**: Adhere strictly to `ruff` rules (`E4, E7, E9, F, I`) with a max line length of `100`.
- **API Design**: Follow contract-first design. All routes (except `/api/health`) require `Authorization: Bearer <EDUCATION_API_TOKEN>`.
- **Error Handling**: Fail fast and safely. Return structured, typed error responses. Do not expose internal Hyperon stack traces to the client.
- **State Management**: In-memory AtomSpace episodes are ephemeral. Ensure proper cleanup and bounding logic is never bypassed.

## 💻 4. Frontend Guidelines (TypeScript / Vite / Tailwind)
- **Strict Typing**: No `any`. Define explicit interfaces for API responses and component props.
- **Security**: The Vite dev server handles the API bearer token server-side. **Never** expose `EDUCATION_API_TOKEN` or `GROQ_API_KEY` to browser code or client-side environment variables.
- **Styling**: Use Tailwind CSS utility classes. Avoid custom CSS unless absolutely necessary for specific accessibility or animation requirements.
- **Accessibility (a11y)**: Ensure all interactive elements are keyboard-navigable and have appropriate ARIA labels (WCAG 2.1 AA baseline).

## 🔒 5. Security & Hardening
- **Secrets Management**: Never hardcode secrets. Use `.env` and `python-dotenv`. Validate that `.env.example` is updated if new environment variables are introduced.
- **Input Validation**: Treat all incoming API payloads as untrusted. Validate rigorously using Pydantic before passing to the MeTTa runtime.
- **Dependency Hygiene**: Do not introduce new dependencies without a clear, justified need. Prefer standard library or existing project dependencies.

## 🔍 6. Code Review & Simplification (The 5-Axis Check)
When reviewing or generating code, evaluate it against:
1. **Correctness**: Does it meet the spec and handle edge cases (e.g., episode limit reached)?
2. **Clarity**: Is it easy to read? (Apply *Chesterton's Fence*: don't remove code you don't understand without verifying its purpose).
3. **Security**: Are there any injection risks, leaked secrets, or unchecked inputs?
4. **Testability**: Is the code modular and easy to mock/test?
5. **Performance**: Are we avoiding unnecessary computation in the MeTTa policy loop or API responses?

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
*Tip: Use `/spec`, `/plan`, `/build`, and `/test` mental workflows when tackling complex features. When in doubt, apply doubt-driven development: CLAIM → EXTRACT → DOUBT → RECONCILE.*