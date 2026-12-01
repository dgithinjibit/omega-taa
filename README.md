# CodeYetu Education Unit

A teacher-supervised AI-literacy co-tutor prototype using OpenCog
Hyperon/MeTTa as its sole active cognitive runtime. It is for synthetic
demonstrations only; it is not approved for real learner data or classroom
deployment.

## MVP behavior

- Imports the pinned Grade 6-12 curriculum JSON into each learner's isolated
  Hyperon AtomSpace as Atomese.
- Runs a deterministic MeTTa policy: turn 1 asks a question, turn 2 gives a
  hint, and turn 3 onward explains. The LLM does not choose the teaching move.
- Calls Groq from Python only to ground that structured intent in learner-facing
  language. The response is linked to the intent as a typed application-level
  `GroundedLink` Atomese expression.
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

4. Start the API and frontend in separate terminals:

   ```sh
   .venv/bin/python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
   ```

   ```sh
   npm run dev
   ```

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
| `POST` | `/api/events` | Apply MeTTa policy, ground the intent, and return a response |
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
