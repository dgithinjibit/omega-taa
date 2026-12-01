# Syncsenta Education Unit

A teacher-supervised AI-literacy co-tutor prototype. The current Phase 1
service uses OpenCog Hyperon/MeTTa; the Phase 2 target is the actual OpenCog
OpenPsi engine with ECAN and PLN over a Classic OpenCog AtomSpace, plus MOSES
for offline policy evolution. The Phase 2 engines are not yet integrated.
This project is for synthetic demonstrations only; it is not approved for
real learner data or classroom deployment.

## MVP behavior

- Imports the pinned Grade 6-12 curriculum JSON into each learner's isolated
  Hyperon AtomSpace as Atomese.
- Runs a hand-written MeTTa action-selection prototype over five hard-coded
  pedagogical schematics. Learners can explicitly request a question, hint,
  worked example, or explanation; `auto` retains the turn-based
  question/hint/explain scaffold. This selector is not OpenPsi and does not
  infer emotions, engagement, or mastery from text.
- Calls Groq from Python only to ground that selected intent in learner-facing
  language. The LLM does not choose the teaching move.
- Links the response to the intent as a typed application-level `GroundedLink`
  Atomese expression.
- Logs each interaction as an episodic Atomese expression with explicit STI
  and LTI metadata links. Episodes are in memory, bounded to 100 per learner,
  and cleared when a lesson ends.

Hyperon 0.2.10 is pre-alpha and supports this project on CPython 3.11-3.12.
Hyperon does not provide a native `GroundedLink` class or Classic AtomSpace
attention values; the named GroundedLink/STI/LTI expressions are explicit
Atomese metadata, not claims about Classic AtomSpace semantics. STI starts at
1000 and decreases by 100 per turn (floor 0); LTI remains 0.

## Run locally

1. Use Python 3.11 or 3.12 and Node.js 20.19+ or 22.12+.
2. Create and configure `.env` from `.env.example`. Set a new random
   `EDUCATION_API_TOKEN` and a valid `GROQ_API_KEY`.
3. Install dependencies:

   ```sh
   python3.12 -m venv .venv
   .venv/bin/python -m pip install -e ".[dev]"
   npm install
   ```

4. From the repository root, start both services and install their dependencies:

   ```sh
   ./scripts/dev.sh
   ```

   The script creates `.venv` when needed, installs `backend/requirements.txt`
   (including Hyperon), installs frontend packages when missing or outdated,
   then starts the API and Vite frontend together. Stop both with Ctrl+C. In
   VS Code, run **Terminal: Run Task** → **Start frontend and backend**.
   If the default ports are occupied, set `BACKEND_PORT` and/or
   `FRONTEND_PORT` before running the script.

   Open the Vite URL printed in the frontend terminal. Vite adds the API bearer
   token server-side; it is not exposed to browser code.

See [the local startup manual](docs/LOCAL-STARTUP-MANUAL.md) for the full
configuration and API flow.

## Verify

```sh
make ci
```

This runs Python lint/format checks and tests, frontend lint, and a production
frontend build. Tests use synthetic inputs and fake grounders; they do not
verify live Groq quality or educator approval.

## API outline

All routes require `Authorization: Bearer <EDUCATION_API_TOKEN>`.

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/api/health` | Hyperon/MeTTa and lesson status |
| `POST` | `/api/lesson` | Start a lesson with an approved grade and curriculum step |
| `POST` | `/api/events` | Select a MeTTa schematic, ground the intent, and return a response |
| `GET` | `/api/feed` | Read bounded session-local episodes |
| `POST` | `/api/pause` | Pause or resume tutoring |
| `POST` | `/api/end-session` | Clear the current lesson and its in-memory episodes |

Real learner text is not approved. Submitted text is sent to Groq and is
temporarily held in bounded in-memory AtomSpace episodes. The service has no
durable learner profile, audio/video integration, sensor or robot control,
formal learner diagnosis, or production identity/role system.

The older Omega integration files and historical documents are not used by the
active FastAPI application. See [the Education Unit specification](docs/CODEY-EDUCATION-UNIT-SPEC.md)
for product boundaries and remaining release gates.

## Phase 1 selector and Phase 2 OpenPsi target

The current MVP implements a small, deterministic MeTTa teaching-action
selector. Five named schematics choose a question, hint, worked example, or
explanation from an explicit support preference, or use the existing turn
scaffold when `support_request` is `auto`. MeTTa scores candidates as
`max(demand_level - target, 0) x schematic_strength` and records the selected
schematic and score in the intent and episode. It is a Phase 1 prototype, not
OpenPsi.

The support preference is a request for response style, not evidence about
ability or emotional state. The system does not infer frustration, engagement,
certainty, or mastery from learner text.

Phase 2 targets the actual
[OpenCog OpenPsi implementation](https://github.com/opencog/opencog/tree/master/opencog/openpsi),
which operates on a Classic OpenCog AtomSpace using OpenCog goals, components,
rules, and action selection. ECAN and PLN are intended to provide attention
allocation and symbolic evidence in that same AtomSpace. MOSES is reserved for
offline policy search, with educator review before activation. These engines
are not installed or active in this prototype; the OpenCog runtime build,
component compatibility, and migration from the current Hyperon runtime are
gates, not completed features. See the [Phase 2 architecture and integration
gates](docs/CODEY-EDUCATION-UNIT-SPEC.md).
