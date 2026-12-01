# CodeYetu Education Unit agent instructions

## Repository purpose

- This repository is a synthetic, teacher-supervised AI-literacy co-tutor prototype.
- The active application is a FastAPI backend using pinned Hyperon/MeTTa plus a Vite frontend.
- Groq is used only to ground an already selected teaching intent in learner-facing language.
- Treat the project specification in `docs/CODEY-EDUCATION-UNIT-SPEC.md` as the product and runtime boundary. Read `README.md` and `backend/README.md` for the active implementation.

## Non-negotiable safety and architecture boundaries

- Keep real learner data, diagnosis, emotion, engagement, attention, motivation, mastery, and long-term learner profiles out of the implementation.
- Do not add persistent transcripts or cross-learner memory. Episodes remain lesson-scoped and bounded.
- Do not infer learner state from free text, voice, video, or behavior. Missing evidence is unknown.
- Keep the LLM outside action selection and symbolic reasoning. It may render a selected action using approved curriculum context; it must not choose the move or create PLN/OpenPsi premises.
- Do not describe the current hand-written MeTTa scorer as OpenCog OpenPsi.
- Do not silently introduce Classic OpenCog OpenPsi, ECAN, PLN, or MOSES. They are Phase 2 targets and require explicit build, compatibility, provenance, and migration work.
- Do not add learner control of shell, web, external agents, arbitrary code execution, robot movement, sensors, microphone, or camera.
- Preserve teacher pause/end controls, curriculum scoping, bearer authentication, host/CORS validation, and explicit failure responses.
- Never commit secrets or put `GROQ_API_KEY` or `EDUCATION_API_TOKEN` in frontend code. Keep `.env` local.

## Project layout

- `backend/main.py`: FastAPI app factory, authentication, CORS/host middleware, and HTTP routes.
- `backend/open_cog_education.py`: Pydantic API models, education-session state, Hyperon/MeTTa policy execution, episode tracing, and Groq grounding.
- `backend/metta/`: active MeTTa and curriculum rule files.
- `backend/ai_curriculum.py`: pinned curriculum JSON loading and step validation.
- `data/`: source curriculum and other data used by the application.
- `src/`: Vite frontend modules and components.
- `tests/`: Python pytest coverage and legacy Omega integration checks.
- `scripts/`: local development launchers.
- `docs/`: product, architecture, setup, and migration documentation.

## Implementation conventions

- Use Python 3.11 or 3.12 and keep Hyperon pinned to `hyperon==0.2.10`.
- Use existing Pydantic `StrictModel` patterns and forbid unrecognized input fields.
- Keep policy decisions in the current MeTTa policy path. Python should validate and ground the returned intent, not recreate policy scoring in a parallel branch.
- Preserve explicit teaching moves and schematic identifiers. The selected support request is only a preference, not evidence about ability or emotional state.
- Keep STI/LTI labels application metadata only. STI starts at 1000 and decays by 100 per turn to a floor of 0; LTI remains 0. Do not represent these values as Classic AtomSpace attention values or learner scores.
- Keep curriculum imports deterministic and preserve stable grade/step IDs and source provenance.
- Keep episode data bounded to 100 entries per learner and clear it when the lesson ends or is replaced.
- Preserve JSON and API response shapes unless the task explicitly requires a compatible change.
- Use existing HTTP status/error classes: 401 authentication, 409 inactive/paused unit, 422 invalid curriculum/student, 502 policy or grounding failure, and 503 missing service configuration.
- Use fake grounders and synthetic, non-identifying text in tests.

## Frontend conventions

- Keep the frontend framework-light: ES modules and DOM rendering in `src/components/`.
- Reuse existing component and data patterns instead of adding a framework.
- Never expose the API bearer token or Groq credentials to browser code.
- Through Vite, requests use the server-side proxy and bearer-token behavior documented in `docs/LOCAL-STARTUP-MANUAL.md`.
- Preserve responsive behavior and existing Tailwind utility conventions.

## Change workflow

1. Read the relevant specification and active implementation before changing behavior.
2. Reuse existing models, errors, routes, curriculum loaders, and test helpers.
3. Make the smallest complete change; update directly related documentation when commands or behavior change.
4. Add or update focused tests for API contracts, policy selection, curriculum validation, episode bounds, or frontend behavior.
5. Run the smallest relevant test first, then `make ci` for repository-wide validation.
6. Report any live external integration that was not executed; tests use fake grounders and do not verify Groq quality or educator approval.

## Verification

- Python lint and formatting: `.venv/bin/python -m ruff check backend tests scripts` and `.venv/bin/python -m ruff format --check backend tests scripts`
- Python tests: `.venv/bin/python -m pytest -q`
- Frontend lint: `npm run lint`
- Frontend production build: `npm run build`
- Full CI equivalent: `make ci`

## Documentation references

- Product and technical boundaries: `docs/CODEY-EDUCATION-UNIT-SPEC.md`
- Local setup and API flow: `docs/LOCAL-STARTUP-MANUAL.md`
- Backend behavior: `backend/README.md`
- Public usage summary: `README.md`
