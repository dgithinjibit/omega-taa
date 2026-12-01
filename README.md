# OMEGA TAA — Omega Classroom Co-Tutor

OMEGA TAA is a CodeYetu AI-literacy co-tutor built around the actual
Omega/PeTTa agent runtime. **Omega owns the agent loop, LLM interaction, and
MeTTa co-tutor skills. Python is only the classroom HTTP/WebSocket boundary:
there are no Python tutoring rules, Python inference engine, or offline
reasoning fallback.**

This is an integration prototype for synthetic lessons, not a production or
school-approved system. The rebuilt classroom image has been started and the
live Omega/Groq response and NAL/PLN evidence paths have been verified with
synthetic requests.

## What runs where

```text
Teacher demo / classroom caller
  → FastAPI: lesson roster, event validation, pause state, HTTP response
  → authenticated, request-correlated WebSocket
  → Omega agent loop (PeTTa / MeTTa)
  → Omega OpenAI-compatible provider → Groq Cloud
  → restricted MeTTa AI-literacy co-tutor skills
  → Omega response returned through the API
```

The Python API never interprets learner text, extracts atoms, fires a
pedagogical rule, or decides what answer to give. If Omega is not connected,
tutoring requests fail with HTTP 503. They do not switch to a Python or demo
agent.

The classroom profile exposes fixed AI-literacy explanations and hints,
canonical practice checks, bounded curriculum checks, fixed NAL/PLN proof
skills for two approved lesson examples, a follow-up question, and a response
tool. When an engine runs, Omega reports its actual premises and result to the
API; a turn without that report is explicitly shown as having no formal
inference trace. The proof skills do not infer facts about individual learners.
The profile removes Omega's general-purpose shell, file, web, arbitrary-MeTTa,
workflow, and external-delegation skills from the model-callable catalogue.
The classroom image also clears Omega's upstream static skill catalogue and
built-in command registry; image-build checks verify that general-purpose
commands are rejected while registered co-tutor skills remain available.

## Current status

| Area | State |
| --- | --- |
| Python classroom adapter | Implemented; roster/pause checks, authenticated Omega WebSocket, correlated request/reply, explicit disconnected/timeout errors |
| Omega skills | Restricted MeTTa co-tutor plugin is implemented and its functions pass isolated MeTTa tests |
| Grade 6-12 curriculum | Source-pinned curriculum snapshot with ordered grade/step selection, canonical API context, and teacher-observed outcome checklist |
| Formal inference | Bounded Omega MeTTa skills invoke NAL/PLN on fixed curriculum examples; per-turn evidence is transported separately from the LLM reply |
| OpenPsi / leak tanks | Deferred; Omega v0.1.24 does not include this integration, and the tutor does not infer attention or motivation |
| Live-class connection | Deferred; the current demo accepts synthetic HTTP events and is not connected to Jitsi |
| Omega profile/image | Classroom plugin list, Groq provider profile, Dockerfile, and launcher are in this repository |
| Active Python reasoning | Removed; there is no Python rule base or atomizer |
| Omega image build | Built locally from the published `singularitynet/omega:v0.1.24` image |
| Actual Omega startup | Rebuilt restricted image connects; synthetic live checks returned NAL and PLN evidence |
| Groq tool-call contract | The live Omega/Groq path returned a response; a separate direct Groq smoke check previously received HTTP 403 (Cloudflare code 1010) |
| Real classroom use | Not approved; use synthetic, non-identifying messages only |

The MeTTa test harness stubs Omega's plugin-registration and channel functions.
Passing it verifies the skill logic, not the real Omega plugin loader. Likewise,
the HTTP tests use a fake WebSocket peer and do not claim a live LLM result.

## Groq key, not an OpenAI key

Omega's `OpenAIAPI` provider uses the OpenAI client library against a
configurable compatible endpoint. The classroom profile and launcher point it
to `https://api.groq.com/openai/v1/`. The launcher maps the Groq secret into
Omega's generic `OPENAIAPI_API_KEY` slot; the request goes to Groq. An OpenAI
API key is not needed or used.

## Run locally

For a step-by-step operator guide covering Omega, the API, the frontend,
verification, shutdown, and troubleshooting, see
[docs/LOCAL-STARTUP-MANUAL.md](./docs/LOCAL-STARTUP-MANUAL.md).

### Prerequisites

- Python 3.11+
- Node.js and npm
- Docker
- The Omega source checkout used by the launcher (default `../Omega`)
- A Groq API key and two separate long random tokens

Install the API and frontend dependencies:

```sh
python -m venv .venv
.venv/bin/python -m pip install -e ".[dev]"
npm ci
```

Set these variables in the API and Omega-launcher environments. The same
`OMEGA_CHANNEL_TOKEN` must be used for the API-to-Omega WebSocket; keep the
separate `OMEGA_API_TOKEN` for HTTP callers:

```sh
openssl rand -hex 32
openssl rand -hex 32
export GROQ_API_KEY='<Groq key>'
export OMEGA_CHANNEL_TOKEN='<long random shared token>'
export OMEGA_API_TOKEN='<different long random API token>'
export OMEGA_ROOT='../Omega'
```

Copy the generated values to the root `.env` as well if you want the API and
smoke scripts to load them automatically; never commit that file.

The local Vite proxy adds `OMEGA_API_TOKEN` server-side; the browser never
receives it. This is a local-development convenience, not production
authentication. Do not use the shared token as production user identity or
authorization.

Build the classroom image. Use the same Omega release as the local
`$OMEGA_ROOT/scripts/omega` launcher:

```sh
docker build \
  --build-arg OMEGA_IMAGE=singularitynet/omega:v0.1.24 \
  -f Dockerfile.omega \
  -t omega-taa-classroom:local .
```

The Omega source checkout must match the image tag. Fetch the matching
launcher beside this repository:

```sh
git clone --depth 1 --branch v0.1.24 https://github.com/singnet/Omega.git ../Omega
```

Start the API:

```sh
.venv/bin/python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

The bridge container needs host access, so the API binds to all interfaces.
Restrict port 8000 to the trusted development network with the host firewall;
do not expose it publicly.

Start the Omega container in another terminal:

```sh
sh ./scripts/run-omega-classroom.sh
```

Then start the teacher-facing demo. No token needs to be pasted into the page:
the local Vite proxy reads `OMEGA_API_TOKEN` server-side.

```sh
npm run dev
```

Before Omega connects, `/api/health` reports `status: "degraded"` and
`omega_connected: false`; event requests explicitly fail rather than using a
stand-in implementation.

## API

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

For curriculum-selected lessons, send both `grade_level` (6-12) and
`curriculum_step_id`. The API validates the selection and uses canonical
objectives from the shared curriculum snapshot. The browser presents the
selected step's inquiry question, learning outcomes, lesson allocation, and
suggested experiences. The data source and pinned commit are recorded in
`data/ai-curriculum.json`; the source is a Kenyan CBE-aligned design, so verify
local adoption with the school/KICD. The browser's teacher-observation checks
stay in page memory only and are not learner scores or saved records.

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

`POST /api/events` returns Omega's response and an `inference_evidence` list.
That list contains only evidence reported by the runtime's bounded NAL/PLN
skills; it is empty when no formal engine ran. Other routes:

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/api/health` | Lesson and Omega connection status |
| `POST` | `/api/lesson` | Start/reset lesson and roster |
| `POST` | `/api/events` | Send a classroom event to Omega |
| `GET` | `/api/feed` | Read response and any reported inference evidence held in process memory |
| `POST` | `/api/pause` | Block/unblock event forwarding |
| `WS` | `/api/omega` | Internal authenticated Omega channel |

## Data and safety limits

- Event text and lesson objectives are sent through Omega to the configured
  model provider (Groq in the supplied profile); use synthetic text only.
- Student roster references are validated by the API but are omitted, along
  with event timestamps, from the model context.
- The grade-step outcome checklist is teacher-observed evidence, not automated
  grading or a claim that a learner has mastered an outcome.
- The API does not retain event text, but Omega's stock loop persists
  conversation history in its memory directory. The supplied launcher also
  uses Omega's persistent memory volume. That behavior needs an explicit
  approved retention design before using any learner data.
- All HTTP API routes require a bearer token in `OMEGA_API_TOKEN`; the
  internal Omega WebSocket has a different `OMEGA_CHANNEL_TOKEN`. The local
  Vite proxy attaches the HTTP token server-side so it is not exposed to the
  browser.
- The API token is a shared development credential, not per-user identity or
  role-based authorization. Use a trusted TLS reverse proxy, identity-aware
  authorization, rate limits, and request-size limits before any wider
  deployment. Set `OMEGA_CORS_ORIGINS` and `OMEGA_ALLOWED_HOSTS` to the exact
  deployed origins and hostnames.
- No Jitsi, speech transcription, robot/sensor connection, student messaging,
  production teacher dashboard, or school/privacy approval is included.
- A restricted tool list does not guarantee correct or age-appropriate model
  output. Teacher evaluation, security review, privacy review, and operational
  controls are still required.

## Tests

```sh
make ci
make test-metta
```

`make ci` runs Python lint and formatting checks, frontend lint, the Python
tests, and the frontend production build. Run `make lint` separately when you
only need the static checks. `make test-metta` uses the local MeTTa CLI with
stubs; install the MeTTa CLI separately to run it. `make omega-live-check`
requires credentials and a running API/Omega stack, and checks for actual NAL
and PLN evidence as well as a non-empty response.

With the required credentials configured, use `make omega-image`, start the API and
`scripts/run-omega-classroom.sh` in separate terminals, then run
`make omega-live-check`. `make groq-tool-check` separately sends a synthetic
strict-schema tool-call request directly to Groq; it does not test Omega's
provider integration. In this environment that direct request received HTTP
403 (Cloudflare code 1010). That direct check is separate from the successful
end-to-end Omega request.

See [backend/README.md](./backend/README.md) for channel details and
[docs/OMEGA-TAA-NORTH-STAR.md](./docs/OMEGA-TAA-NORTH-STAR.md) for product
scope, source references, safety boundaries, and release gates.

## GitHub Actions and Codespaces

The GitHub Actions workflow runs the Python tests and frontend build on pushes
and pull requests, and builds the Omega classroom image on those events to
validate its profile and command allowlist. It does not publish an image or
deploy a persistent server.

A Codespaces port-forwarded preview is temporary and stops when the Codespace
stops. Add `GROQ_API_KEY`, `OMEGA_CHANNEL_TOKEN`, and `OMEGA_API_TOKEN` as
Codespaces secrets (never as repository files or Actions logs), then use the
local run steps above. The Omega container and API must both be running for the
agent to answer. Use synthetic messages only; this prototype is not approved
for real learner data or public production traffic.
