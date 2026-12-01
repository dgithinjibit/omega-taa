# Education Unit backend

The active API is a FastAPI service backed by OpenCog Hyperon/MeTTa. Python
validates the classroom boundary and calls Groq only after MeTTa has returned a
structured teaching intent; Python contains no tutoring-policy branches.

## Runtime flow

```text
Pinned curriculum JSON
    → deterministic JSON-to-Atomese import into isolated Hyperon AtomSpace
    → Phase 1 MeTTa teaching-action prototype (not OpenPsi)
    → Python grounding adapter → Groq
    → GroundedLink Atomese expression + learner-facing response
    → bounded session-local InteractionEpisode with STI/LTI links
```

Learners may explicitly request a question, hint, worked example, or
explanation. The `auto` option follows the active session turn: question on
turn 1, hint on turn 2, and explain on turn 3 and later. MeTTa scores the
schematics; Python validates and grounds the selected intent but does not
choose the action. No emotion, engagement, certainty, or mastery is inferred.
Each learner has an isolated Hyperon space. At most 100 episodes per learner
are kept; ending or replacing a lesson clears the session and process feed.

Hyperon 0.2.10 is pinned for CPython 3.11-3.12. It does not expose a native
`GroundedLink` Python class or Classic AtomSpace attention values. The code
uses explicit Atomese link expressions for GroundedLink, STI, and LTI. STI is
session-recency metadata starting at 1000 and decreasing by 100 per turn
(floor 0); LTI remains 0. These are not Classic AtomSpace attention semantics.

## Configuration and start

Configure `.env` at the repository root using `.env.example`:

```dotenv
GROQ_API_KEY=<Groq key>
EDUCATION_API_TOKEN=<long random API token>
EDUCATION_CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
EDUCATION_ALLOWED_HOSTS=localhost,127.0.0.1,host.docker.internal
```

`GROQ_MODEL` and `GROQ_CHAT_COMPLETIONS_URL` have defaults shown in
`.env.example`. The token protects all API routes. The Vite proxy adds it to
requests server-side; never put the token in frontend code.

From the repository root:

```sh
.venv/bin/python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

The frontend is started separately using `npm run dev`. No Omega process,
WebSocket, Docker image, or fallback tutor is required by the active API.

## HTTP API

Every endpoint requires `Authorization: Bearer <EDUCATION_API_TOKEN>`.

Create a lesson with an approved curriculum selection:

```http
POST /api/lesson
Content-Type: application/json

{
  "lesson_id": "lesson_001",
  "student_ids": ["synthetic_learner"],
  "grade_level": 6,
  "curriculum_step_id": "1.1"
}
```

The service validates the grade/step against the pinned curriculum and uses
its canonical lesson and objectives. Curriculum selection is mandatory.

Send a synthetic event:

```http
POST /api/events
Content-Type: application/json

{
  "student_id": "synthetic_learner",
  "timestamp": "2026-11-12T10:00:00Z",
  "text": "What is the difference between a rule and a prediction?",
  "source": "chat",
  "support_request": "worked_example"
}
```

`support_request` is optional and defaults to `auto`; accepted values are
`auto`, `question`, `hint`, `worked_example`, and `explain`. The result includes
the selected schematic, demand score, intent, grounded response, Atomese
GroundedLink, and the full logged episode with explicit STI/LTI links.
`GET /api/feed` returns the bounded episode collection with input/response
text. `POST /api/end-session` clears the lesson; `POST /api/pause` gates
tutoring.

Expected failures are explicit: 401 for a missing or invalid token, 409 for no
active lesson or a paused unit, 422 for an unknown curriculum step or learner,
and 502 for policy or grounding failures.

## Safety and limitations

- Use synthetic, non-identifying messages only. The Python adapter sends the
  lesson intent, approved curriculum context, and submitted text to Groq.
- Episodes and Hyperon spaces are process-memory only and are bounded; this is
  not durable audit or an approved retention design.
- STI/LTI values are implementation metadata, not learner scores or attention
  values supplied by Classic AtomSpace.
- This is a hand-written Phase 1 selector, not OpenPsi.
- The actual OpenCog OpenPsi engine, ECAN, PLN, and MOSES are not integrated.
  Phase 2 targets OpenPsi from
  `https://github.com/opencog/opencog/tree/master/opencog/openpsi` over a
  Classic OpenCog AtomSpace; it is a separate runtime from this Hyperon
  prototype and requires an explicit build and migration.
- There are no continuous demand updaters, modulators, ECAN, MOSES,
  audio/video, sensor, robot control, learner diagnosis, role-aware identity,
  or school/privacy approval.
- A fake grounder in tests verifies request flow, not model quality or a live
  Groq integration.
