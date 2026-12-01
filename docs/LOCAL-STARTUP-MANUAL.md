# Local Education Unit startup

This guide starts the synthetic Hyperon/MeTTa co-tutor demo. Do not enter real
student names, personal information, or live learner records. Submitted text
is sent to Groq and kept temporarily in bounded in-memory episodes. The
prototype is not approved for classroom deployment.

## Prerequisites

- CPython 3.11 or 3.12 (Hyperon 0.2.10 has no supported wheel above 3.12)
- Node.js 20.19+ or 22.12+, with npm
- A Groq API key

## Configure

From the repository root, copy `.env.example` to `.env`. Set:

- `GROQ_API_KEY` to a valid Groq key.
- `EDUCATION_API_TOKEN` to a newly generated random token. For example:
  `openssl rand -hex 32`.
- `EDUCATION_CORS_ORIGINS` and `EDUCATION_ALLOWED_HOSTS` to the exact local
  origins and hosts you use.

Keep `.env` local and never paste credentials into source, logs, or screenshots.

## Start

From the repository root, run the launcher. It creates `.venv` if needed,
installs the backend dependencies from `backend/requirements.txt` (including
the pinned Hyperon version), installs frontend packages when missing or
outdated, and starts both development servers:

```sh
./scripts/dev.sh
```

In VS Code, use **Terminal: Run Task** → **Start frontend and backend**.
Press Ctrl+C in the task terminal to stop both servers.
If the default ports are occupied, set `BACKEND_PORT` and/or `FRONTEND_PORT`
before running the script.

Open the Vite URL printed in the terminal. The Vite proxy adds
`EDUCATION_API_TOKEN` to API requests server-side; the browser does not receive
the token. No Omega runtime, Docker container, or WebSocket is involved.

## Try the Phase 1 teaching-action prototype

1. Select an approved curriculum grade and step.
2. Enter synthetic text and choose a support request, or leave the selector on
   `auto`. The selected preference is sent explicitly; the system does not
   infer it from the text.
3. Submit the event. Explicit requests select a matching Phase 1 schematic; `auto`
   selects question on turn 1, hint on turn 2, and explanation on turn 3 and
   later.
4. Inspect the trace for the selected schematic, demand score, structured
   intent, GroundedLink Atomese expression, and episode STI/LTI metadata.
5. Use **End session & clear** to end the lesson and clear its in-memory episodes.

This MeTTa selector is not OpenPsi. Phase 2 targets the actual
[OpenCog OpenPsi implementation](https://github.com/opencog/opencog/tree/master/opencog/openpsi),
which requires a separate OpenCog runtime build and migration from the current
Hyperon service.

Changing the curriculum step also ends the active session. Episode records are
bounded to 100 per learner and are not written to durable storage.

## Verify the service

The health endpoint requires the API token:

```sh
set -a
. ./.env
set +a
curl http://127.0.0.1:8000/api/health \
  -H "Authorization: Bearer $EDUCATION_API_TOKEN"
```

Run the local checks from the repository root:

```sh
make ci
```

The tests use fake grounders and synthetic inputs. They do not prove Groq
availability, response quality, or educator approval.
