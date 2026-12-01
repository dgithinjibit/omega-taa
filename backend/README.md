# Omega Classroom Co-Tutor

The backend is a transport adapter, not an agent or reasoner. It validates the
lesson roster and pause state, forwards each event to the live Omega/PeTTa
runtime over an authenticated WebSocket, and returns Omega's response. There
is no Python atomizer, tutoring rule, inference engine, or offline fallback.
Two bounded MeTTa skills can invoke Omega's NAL and PLN engines on fixed,
teacher-approved lesson examples; their actual premises and outputs are
transported separately from the model-written reply.

## Architecture

```text
Teacher demo / classroom caller
    → FastAPI lesson, roster, and pause boundary
    → request-correlated, token-authenticated WebSocket
    → Omega agent loop (PeTTa / MeTTa)
    → OpenAI-compatible Omega provider pointed at Groq
    → restricted CodeYetu co-tutor MeTTa skills
    → optional NAL/PLN evidence frame + learner response
    → response and evidence through the HTTP request
```

The classroom Omega image uses only the WebSocket channel plugin, Omega's
`OpenAIAPI` provider, and `backend/metta/skills.metta`. The co-tutor plugin
removes the default general-purpose tool skills and exposes lesson explanations,
hints, bounded answer checks, curriculum checks, two fixed NAL/PLN proof cases,
a follow-up question, and one learner-response tool. It does not expose
arbitrary MeTTa evaluation. The classroom image clears Omega's upstream static
skill catalogue and built-in command registry; its build checks that general
commands are rejected and registered classroom skills remain accepted. The
proof cases use fixed curriculum premises and do not make claims about an
individual learner.

## Configuration and run

The API loads the root `.env` file. Set:

```dotenv
GROQ_API_KEY=<Groq key>
OMEGA_CHANNEL_TOKEN=<long random shared token>
OMEGA_API_TOKEN=<different long random API token>
OMEGA_REPLY_TIMEOUT_SECONDS=120
OMEGA_CORS_ORIGINS=http://localhost:5173
OMEGA_ALLOWED_HOSTS=localhost,127.0.0.1,host.docker.internal
```

Generate the two tokens independently (for example with `openssl rand -hex
32`). The local Vite proxy attaches `OMEGA_API_TOKEN` server-side; the browser
demo does not need to receive or store the token.
The API rejects HTTP requests if this token is unset and returns 401 for a
missing or invalid bearer token. The channel token is not accepted for HTTP.

Use the same `OMEGA_CHANNEL_TOKEN` when launching Omega. The Omega launcher
maps `GROQ_API_KEY` to the generic `OPENAIAPI_API_KEY` environment slot because
its OpenAI-compatible provider reads that slot by default; requests still go
to Groq's endpoint, and an OpenAI API key is neither required nor used.

Build the classroom image from an Omega release that matches the `scripts/omega`
launcher in the local Omega checkout:

```sh
docker build \
  --build-arg OMEGA_IMAGE=singularitynet/omega:v0.1.24 \
  -f Dockerfile.omega \
  -t omega-taa-classroom:local .
```

Use the matching Omega source checkout for the launcher:

```sh
git clone --depth 1 --branch v0.1.24 https://github.com/singnet/Omega.git ../Omega
```

Start the API on the local interface for browser-only access:

```sh
.venv/bin/python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

In another terminal, with `GROQ_API_KEY` and `OMEGA_CHANNEL_TOKEN` exported,
launch the runtime:

```sh
OMEGA_ROOT=/path/to/AGI/Omega sh ./scripts/run-omega-classroom.sh
```

The launcher defaults to `../Omega` and `ws://host.docker.internal:8000/api/omega`.
It starts the custom image through Omega's own `scripts/omega` launcher. Start
the frontend separately with `npm run dev`. The API remains degraded and
rejects tutoring requests until the authenticated Omega channel connects.
Binding to `0.0.0.0` is required for a bridge container to reach the host;
restrict access with the host firewall and do not expose the port publicly.

To run only the HTTP service without an Omega runtime, set up the Python
environment and start Uvicorn as above. `/api/health` reports the disconnected
runtime; `/api/events` returns HTTP 503 rather than using a fallback.

## Grade 6-12 AI curriculum

The shared curriculum snapshot lives in `data/ai-curriculum.json` and is
pinned to the source repository commit recorded in that file. It includes the
Grade 6-12 strands and sub-strands, per-step lesson allocations, key inquiry
questions, three learning outcomes, and suggested experiences. The source
describes a Kenyan CBE-aligned design; schools should verify local adoption
with the school/KICD.

The browser lets a teacher choose a grade and move through its ordered
sub-strands. Selecting a curriculum step on `POST /api/lesson` requires both
`grade_level` (6-12) and `curriculum_step_id` (the sub-strand ID, such as
`1.1`). The API validates the pair against the snapshot, replaces client
course/lesson/objective text with the canonical source values, and sends the
selected step's outcomes, inquiry question, and suggested experiences to
Omega. Omitting both fields preserves the legacy free-form lesson request.
Unknown steps return HTTP 422.

The browser's outcome checkboxes are for teacher-observed evidence, not
automatic assessment. They are held only in page memory, are not sent to the
API, and are not saved as learner records or treated as mastery scores. Use
synthetic, non-identifying messages only.

## HTTP API

Create a lesson:

```http
POST /api/lesson
Authorization: Bearer <OMEGA_API_TOKEN>
Content-Type: application/json

{
  "lesson_id": "lesson_001",
  "student_ids": ["stu_001"],
  "grade_level": 6,
  "curriculum_step_id": "1.1"
}
```

For curriculum-selected lessons, the server supplies canonical objectives
from the selected step. Do not rely on client-provided lesson names or
objectives for that mode.

Send a synthetic event:

```http
POST /api/events
Authorization: Bearer <OMEGA_API_TOKEN>
Content-Type: application/json

{
  "student_id": "stu_001",
  "timestamp": "2026-11-12T10:00:00Z",
  "text": "What is the difference between a rule and a prediction?",
  "source": "chat"
}
```

The response contains the `event_id`, `lesson_id`, Omega response, optional
`inference_evidence`, and `runtime: "Omega/PeTTa"`. Evidence is empty if the
runtime did not report an engine invocation. The event text is forwarded to Omega and its
configured model provider. The roster is checked at the API boundary, but
`student_id` and `timestamp` are omitted from the model context. The API feed
retains response text in process memory, but does not store the submitted event
text.

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/api/health` | Report lesson and live Omega channel status |
| `POST` | `/api/lesson` | Start/reset a lesson roster and curriculum context |
| `POST` | `/api/events` | Forward one event to Omega and return its reply |
| `GET` | `/api/feed` | Read response turns and reported inference evidence for the active process |
| `POST` | `/api/pause` | Block/unblock event forwarding |
| `WS` | `/api/omega` | Authenticated internal channel for the Omega runtime |

Expected failures are explicit: HTTP 409 for no active lesson or a paused
agent, 401 for missing/invalid HTTP bearer credentials, 422 for a student
outside the roster, 503 when Omega is disconnected or `OMEGA_API_TOKEN` is
unset, 504 on an Omega response timeout, and 502 for a malformed Omega reply or
inference-evidence frame.

## Verification

```sh
make ci
make test-metta
```

`make ci` runs Python lint and formatting checks, frontend lint, the Python
tests, and the frontend production build. Run `make lint` separately when you
only need the static checks. The Python tests exercise the HTTP boundary,
request correlation, evidence validation, and a fake channel. The MeTTa tests
exercise skill registration and curriculum behavior with stubs; they do not
prove the real NAL/PLN engines.

After building and starting the image and API with the required credentials,
run `make omega-live-check` to send two synthetic lesson questions through the
authenticated API and require a NAL and PLN result from Omega. `make groq-tool-check`
tests only Groq's strict-schema function-call endpoint and is not an Omega
integration test. A successful live check verifies both the response path and
the reported engine evidence for the fixed examples.

## Safety and current limitations

- Use synthetic text only. Groq receives the learner message through Omega.
- Omega's stock loop writes conversation history to its memory directory, and
  the standard launcher mounts a persistent memory volume. That behavior must
  be disabled or given an explicitly approved retention design before using
  real learner data.
- Every HTTP endpoint requires the `OMEGA_API_TOKEN` bearer credential. This is
  shared-token authentication only, not user identity or role-based access.
- CORS and trusted-host allowlists are configurable; keep them exact. For
  deployment, add TLS, identity-aware authorization, proxy-level rate and body
  limits, and network restrictions. Do not expose the development API directly
  to the internet.
- The browser demo is not a production teacher dashboard. There is no
  authentication, Jitsi/audio integration, durable classroom audit, student
  messaging adapter, or school/privacy approval.
- OpenPsi and its motivational/leak model are not integrated. This prototype
  does not infer attention or motivation and does not send student-facing
  check-ins; those require a separately reviewed policy and teacher workflow.
- NAL/PLN evidence currently demonstrates fixed curriculum examples, not
  atomization of free-form learner statements or a learner-level misconception
  diagnosis. The LLM may answer without invoking either engine; the UI marks
  that case explicitly.
- The profile restricts model-callable skills but does not establish that
  model responses are pedagogically correct. Evaluate lesson outcomes and
  failure cases with teachers before any pilot.
