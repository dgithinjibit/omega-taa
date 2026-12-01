# OMEGA TAA local startup manual

This manual starts the full local demo in the right order:

1. Prepare the Omega runtime and credentials.
2. Build the classroom Omega image.
3. Start the FastAPI bridge.
4. Start Omega and confirm its WebSocket connection.
5. Start the frontend and ask the co-tutor a synthetic question.

Use this as a teacher/developer preview only. **Do not enter real student
names, messages, or other personal information.** Messages go through Omega to
Groq, and Omega stores conversation history in its persistent Docker volume.
The prototype is not approved for classroom deployment.

The commands below assume a terminal at the repository root and a
Linux/macOS/WSL shell. In Codespaces, use the same commands in its terminal.

## 1. Check prerequisites

You need:

- Python 3.11 or newer
- Node.js 20.19+ or 22.12+, and npm
- Docker Desktop or a running Docker Engine
- Git and OpenSSL
- A Groq API key
- Network access to GitHub, Docker Hub, and Groq

From the repository root, confirm the tools are available:

```sh
python3 --version
node --version
npm --version
docker --version
docker info
```

`docker info` should complete successfully. If it reports that it cannot
connect to the daemon, start Docker Desktop or the Docker service before
continuing.

## 2. Get the matching Omega checkout

This project uses Omega image `singularitynet/omega:v0.1.24` and the matching
Omega `v0.1.24` launcher. The launcher checkout should sit beside this
repository in a directory named `Omega`.

If `../Omega/scripts/omega` is already present, check its version:

```sh
git -C ../Omega describe --tags --exact-match
test -x ../Omega/scripts/omega && echo "Omega launcher found"
```

The version command should print `v0.1.24`. If the checkout is missing, clone
it once:

```sh
git clone --depth 1 --branch v0.1.24 https://github.com/singnet/Omega.git ../Omega
```

If you already have another Omega version there, do not overwrite that
checkout. Use a separate matching `v0.1.24` checkout and point `OMEGA_ROOT` to
it when launching Omega.

## 3. Create local credentials

The API reads configuration from the root `.env` file. The Omega launcher also
needs the Groq key and channel token exported into its environment.

Create your private local file:

```sh
cp .env.example .env
```

Open `.env` in your editor. Replace the three placeholder values with:

- `GROQ_API_KEY`: your Groq API key.
- `OMEGA_CHANNEL_TOKEN`: a newly generated random token shared by the API and
  Omega.
- `OMEGA_API_TOKEN`: a different newly generated random token used by the
  local Vite proxy to authenticate with the HTTP API.

Generate two tokens independently; run this twice and use a different result
for each variable:

```sh
openssl rand -hex 32
```

Do not paste either token into source code, a public issue, or a screenshot.
The `.env` file is git-ignored; confirm that before adding credentials:

```sh
git check-ignore .env
```

It should print `.env`. If it does not, stop and resolve that before saving
secrets in the file. The channel token and API token are not interchangeable.

In Codespaces, prefer configuring these values as Codespaces secrets so they
are injected into the terminal environment; you can skip creating/loading
`.env` when all required variables are already present in each terminal.

## 4. Install project dependencies

Run these commands from the repository root:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -e ".[dev]"
npm ci
```

If `.venv` already exists, you can skip its creation and install commands
unless dependencies have changed.

## 5. Build the Omega classroom image

Build the customized image once, or again after changing the Omega profile,
MeTTa skills, or channel code:

```sh
make omega-image
```

The default image tag is `omega-taa-classroom:local`, based on Omega
`v0.1.24`. Confirm Docker has it:

```sh
docker image inspect omega-taa-classroom:local --format '{{.Id}}'
```

Docker should print an image ID. If the build fails, resolve that error before
starting the services.

## 6. Start the API bridge (Terminal 1)

Open a terminal at the repository root. Load the local settings into this
terminal so the API and any later commands can read them:

```sh
set -a
. ./.env
set +a
```

If you are using Codespaces secrets instead of `.env`, skip this block; the
values should already be available in the terminal environment.

Then start the API:

```sh
.venv/bin/python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

Leave this terminal running. `0.0.0.0` lets the Omega Docker container reach
the API through `host.docker.internal`. Do not expose port 8000 to the public
internet; use a trusted development network and keep any forwarded Codespaces
port private.

The API loads `.env` itself as well. If you use Codespaces, add the hostname
of the forwarded frontend URL (without `https://` or a port) to
`OMEGA_ALLOWED_HOSTS` in `.env` or the Codespaces environment, then restart
the API. Do not make the API port public.

## 7. Start Omega (Terminal 2)

Open a second terminal at the repository root and load the same settings:

```sh
set -a
. ./.env
set +a
export OMEGA_ROOT="$PWD/../Omega"
```

If you are using Codespaces secrets instead of `.env`, skip the sourcing
lines; confirm the secrets are available in this terminal.

If your matching Omega checkout is somewhere else, replace that path with its
absolute path. Then start the runtime:

```sh
sh ./scripts/run-omega-classroom.sh
```

The script launches the `omega` Docker container and connects it to the API
WebSocket. Keep the API terminal and this terminal available.

In a third terminal, check the API and Omega connection. Load `.env` there
first using the same `set -a` commands above (or use injected Codespaces
secrets), then run:

```sh
curl -fsS \
  -H "Authorization: Bearer $OMEGA_API_TOKEN" \
  http://127.0.0.1:8000/api/health
```

The returned JSON should contain:

```json
{
  "status": "ok",
  "runtime": "Omega/PeTTa",
  "omega_connected": true
}
```

Other fields may also appear. If `omega_connected` is `false`, see
[Troubleshooting](#troubleshooting) before opening the demo.

For Omega's logs, run:

```sh
docker logs -f omega
```

## 8. Start the frontend (Terminal 3)

From the repository root, start Vite:

```sh
npm run dev
```

Open the **Local** URL printed by Vite, usually `http://localhost:5173`. In
Codespaces, use its forwarded frontend URL and keep that port private. If
Vite's URL is not reachable outside the terminal environment, start it with:

```sh
npm run dev -- --host 0.0.0.0
```

The frontend sends `/api` requests through Vite's proxy to the API on port
8000. You need all three services running: API, Omega container, and Vite.

## 9. See a real Omega response

On the page, scroll to **“Talk to the AI-literacy co-tutor”**:

1. Use the API health check in step 7 as the definitive connection check. The
   page's status label initially says the runtime is unavailable; it changes
   after a successful demo request.
2. No token entry is needed in the page; the local Vite proxy reads
   `OMEGA_API_TOKEN` from the server environment and adds the bearer header.
3. Keep the pre-filled synthetic question, or enter another
   non-identifying test question.
4. Click **Ask Omega**.
5. Wait for the response. The trace shows any NAL/PLN evidence actually
   reported by Omega, including its premises and result. If no engine ran, the
   page says so; the text response alone is not a formal proof. The two
   available engine skills use fixed curriculum examples, not evidence about
   an individual learner. The UI can take up to the configured
   `OMEGA_REPLY_TIMEOUT_SECONDS` to return an answer.

The browser demo creates a sample lesson automatically. It uses synthetic
IDs and a fixed AI-literacy lesson; it is not connected to a student roster.

You can also verify the complete API → Omega → Groq path from a terminal:

```sh
.venv/bin/python scripts/verify_omega_live.py
```

It sends two synthetic questions, one targeting NAL and one PLN, and requires
the corresponding engine evidence as well as a non-empty response. This is a
live provider request and may be subject to your Groq account limits.
The separate `make groq-tool-check` command tests Groq directly and does not
verify Omega's integration.

## 10. Stop the services

Stop Vite and the API with `Ctrl+C` in their terminals. Stop the Omega
container from the repository root:

```sh
../Omega/scripts/omega stop
```

This stops the container but keeps it available for a later restart. Do not
run Omega's `clean` command unless you intentionally want to remove its
container and persistent memory volume.

## Troubleshooting

| What you see | Check this |
| --- | --- |
| `docker info` cannot connect | Start Docker Desktop/Engine and retry. |
| `Omega launcher not found` | Set `OMEGA_ROOT` to the matching Omega `v0.1.24` checkout; confirm its `scripts/omega` file is executable. |
| `omega_connected: false` | Check `docker ps`, then `docker logs -f omega`. Confirm Terminal 1 is running on port 8000 and both processes loaded the same `OMEGA_CHANNEL_TOKEN`. |
| HTTP 401 in the page or `curl` | For page requests, confirm the Vite process loaded the `OMEGA_API_TOKEN` from `.env` and restart Vite after edits. For `curl`, use the exact API token, not `OMEGA_CHANNEL_TOKEN`. Restart the API if `.env` changed. |
| HTTP 503 or “not connected” | The API token may be unset, or Omega has not connected. Recheck `.env`, the API terminal, and Omega logs. |
| HTTP 504 or the page keeps waiting | Check Omega and Groq logs/connectivity. The model may be slow; the API timeout is controlled by `OMEGA_REPLY_TIMEOUT_SECONDS`. |
| HTTP 400 in Codespaces | Add the forwarded frontend hostname (without scheme or port) to `OMEGA_ALLOWED_HOSTS` and restart the API. |
| Browser cannot reach the page | Confirm Vite is running and open its Local/forwarded port 5173 URL. In Codespaces, keep the frontend port private and use `--host 0.0.0.0` if needed. |
| Groq returns an authentication or access error | Check that `GROQ_API_KEY` is valid, available to the account, and loaded in the Omega launch terminal. Never paste the key into logs or screenshots. |

After changing `.env`, restart the API and Omega from terminals that have
reloaded the file. A running process does not automatically pick up edits.

## Before any student-facing use

This local demo is a technical preview, not approval to deploy to students.
Before any real learner data is considered, obtain the required school and
privacy approvals; establish an approved retention and deletion plan for
Omega's persistent conversation history; assess the external model provider's
data terms; add identity-aware access control, TLS, rate/body limits, and
network restrictions; and have educators evaluate output quality and safety.
Until then, use synthetic, non-identifying text only.
