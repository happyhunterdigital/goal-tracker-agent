# Goal Tracker Agent (2027 Goal Strategy)

A personal Google ADK chat agent that tracks your goals in **Google Sheets** using the
10 protocols from the **"Goal Strategy - Field Guide for Builders 2027"** field guide
(@KonWrites, cards in `C:\Users\CORE i5\Pictures\2027 Goal`).

Run it locally as a chat agent (ADK Web UI or CLI). It reads/writes a Google Sheet
(Goals / Milestones / Checkins tabs) and falls back to a local `data/goals.json` until
Sheets credentials are supplied.

## What it does

| Tool | Purpose |
|---|---|
| `add_goal` | Add a hard goal: outcome, why, identity, stretch note, due date, priority, first step, next step, focus block |
| `list_goals` / `get_goal` | Browse goals (with milestones and check-ins) |
| `update_goal` | Edit any field, progress, status (`active/paused/blocked/done/archived`) |
| `complete_goal` / `archive_goal` | Finish or soft-delete (history kept) |
| `add_milestone` / `complete_milestone` / `delete_milestone` | Break goals into weekly steps (protocol 6) |
| `log_checkin` | Record what moved, blockers, next step, new progress, identity evidence, recovery, energy |
| `daily_plan` | Pick the top active goal and build today's protocol: 2 focus blocks, hardest task first, protected focus, recovery cutoff |
| `weekly_review` | Progress per goal, check-ins, milestones done, stalled goals, overdue, due soon, protocol prompts |
| `protocol_guide` | Return the 10 protocols (or one) |

### The 10 protocols encoded in the agent
1. Choosing the hard goal - name the real outcome, drop the easy substitute
2. The early wall - expect slow, messy starts and stay with it
3. The value of difficulty - mark the strain, treat effort as proof
4. The stretch zone - slightly beyond current ability; raise it as you grow
5. The first step - smallest useful step today; lower the stakes
6. Clear next steps - milestones, visible progress, weekly review
7. Protected focus - hard goal first, phone out of reach, one goal per block
8. Identity shift - "I am someone who goes after difficult goals"; keep evidence
9. Recovery - daily cutoff, step away, protect sleep
10. The daily protocol - two deep blocks, hardest task first, review, return tomorrow

## Project layout

```
goal-tracker-agent/
  goal_tracker/
    __init__.py      loads .env, exposes root_agent
    agent.py         ADK Agent (model from MODEL_NAME, default gemini-3.7-flash)
    tools.py         13 ADK tool functions
    tracker.py       domain logic (goals, milestones, check-ins, daily plan, weekly review)
    storage.py       JsonStore + SheetsStore (auto-selected)
    protocols.py     the 10 protocols
  scripts/demo.py    offline JSON-backend demo
  tests/             unittest suite (16 tests, JSON + fake Sheets round-trip)
  .env.example
  requirements.txt
```

## Setup

Dependencies are already installed in `.venv` (google-adk 2.17.1, gspread 6.2.1,
python-dotenv). To recreate: `python -m venv .venv` then
`.venv\Scripts\python.exe -m pip install -r requirements.txt`.

### 1. LLM key (needed to chat with the agent)
Already configured in `.env` (gitignored):
```
GOOGLE_API_KEY=<Gemini API key from https://aistudio.google.com/apikey>
MODEL_NAME=gemini-3.1-flash-lite
```
`gemini-3.1-flash-lite` is the default because the 3.5/3.6/3.7/3.8-flash models returned 503
(high demand) on the free tier during setup. Change `MODEL_NAME` in `.env` any time
(`gemini-2.5-flash` and `gemini-3.5-flash` also exist; try them when capacity is back).

### 2. Google Sheet (storage) - already provisioned
The service account and its JSON key were created with `gcloud` in the existing
`happy-hunter-systems` project:

- Service account: `goal-tracker@happy-hunter-systems.iam.gserviceaccount.com`
- Key file: `goal-tracker-agent\service-account.json` (gitignored)
- APIs enabled: `sheets.googleapis.com`, `drive.googleapis.com`
- Sheet: **HHD 2027 Goals** (`1UfgOmsfCLyeJc6TL1vlCsdK0erNCU3t-VrsXJIQRzKE`)

**One manual step remains:** open the Sheet -> **Share** -> add
`goal-tracker@happy-hunter-systems.iam.gserviceaccount.com` as **Editor** (Google only
lets a human grant Drive access; the gcloud token cannot do it).

Then verify (and create the `Goals`, `Milestones`, `Checkins` tabs on first run):
```powershell
.\.venv\Scripts\python.exe scripts\check_sheets.py
```
`.env` already has:
```
GOAL_TRACKER_BACKEND=sheets
GOAL_TRACKER_SHEET_ID=1UfgOmsfCLyeJc6TL1vlCsdK0erNCU3t-VrsXJIQRzKE
GOOGLE_SERVICE_ACCOUNT_FILE=service-account.json
```
Until the Sheet is shared, set `GOAL_TRACKER_BACKEND=json` (or leave the Sheet ID
blank) and the agent stores data in `data/goals.json`.

To recreate the service account from scratch in another project:
```powershell
gcloud services enable sheets.googleapis.com drive.googleapis.com --project <PROJECT_ID>
gcloud iam service-accounts create goal-tracker --display-name="Goal Tracker Agent" --project <PROJECT_ID>
gcloud iam service-accounts keys create service-account.json --iam-account=goal-tracker@<PROJECT_ID>.iam.gserviceaccount.com --project <PROJECT_ID>
```

## Run the branded app (recommended)

From `C:\Users\CORE i5\Documents\Default Project\goal-tracker-agent`:

```powershell
# Serves the HHD-branded UI + REST API + ADK Coach at http://127.0.0.1:8000
.\.venv\Scripts\python.exe -m uvicorn web.server:app --host 127.0.0.1 --port 8000
```

`web/` is a React + Vite app with a FastAPI backend (`web/server.py`) that calls the same
`goal_tracker.tools` used by the ADK agent, plus `/api/chat` running the ADK `Runner`.
The built bundle is committed in `web/dist`, so no npm step is needed to run it.

### Design research and source of truth
- `graphic-designer` skill: brand truth first. Read
  `content-engine/assets/brand/design-system.md` and `design-tokens.json` (HHD's canonical
  design system), plus `content-engine/brands/registry.json` and `smart-marketing.json`.
- Tokens applied verbatim: ink `#0B0B0F`, panels `#18181B` / `#121215`, hairline `#27272A`,
  amber accent `#EAB308` (<10% of each view), text `#FAFAFA` / `#A1A1AA`,
  Sora / Inter / JetBrains Mono, 4px spacing scale, contrast >= 4.5:1.
- Real logo self-hosted from `content-engine/assets/brand/happyhunterdigital_logo.jpg`
  (never a placeholder or typed monogram). Fonts self-hosted in `web/public/fonts/`.
  Zero external requests, zero third-party scripts, so consent gating is clean by design.
- `astryx` skill: ran `astryx build "<goal dashboard>"`; closest template is
  `dashboard-progress` (completion, dated bars, progress table, at-risk list). HHD's own
  design system wins over the generic Astryx theme, so the layout uses that structure with
  HHD tokens and the 2027 field-guide voice (observe, state, move; no emojis).
- Views: Today (daily protocol, protected focus, recovery, check-in), Goals (CRUD,
  milestones, detail), Weekly review (scorecard, stalled/overdue, identity evidence,
  protocol prompts), The 10 protocols, and a Coach chat drawer wired to the ADK agent.

To rebuild the frontend after editing `web/src`:
```powershell
cd web
npm install   # once
npm run build
```

## ADK developer UI / CLI (optional)

```powershell
# Google's stock ADK Dev UI (unbranded) - open http://127.0.0.1:8765 and pick "goal_tracker"
.\.venv\Scripts\python.exe -m google.adk.cli web --port 8765

# CLI one-shot
.\.venv\Scripts\python.exe -m google.adk.cli run goal_tracker "What should I do today?"

# Interactive CLI
.\.venv\Scripts\python.exe -m google.adk.cli run goal_tracker
```

Example prompts:
- "Add a goal: launch the 2027 content engine. Outcome: ... My identity: ..."
- "Add a milestone to G001: first 3 paying clients, due 2027-03-31"
- "What should I do today?"
- "Check in for G001: listed 6 targets, progress 10%, next step send 3 offers, cutoff 20:00"
- "Weekly review"
- "Show my active goals"

## Test / offline check

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
.\.venv\Scripts\python.exe scripts\demo.py
.\.venv\Scripts\python.exe scripts\check_sheets.py
```

A live one-shot run against the JSON backend verified the full LLM + tool path:
`python -m google.adk.cli run goal_tracker "Add a goal ... Then list my active goals."`
returned G001 and wrote it to the store.

## Hosting / "live on GitHub"

GitHub hosts the **code** (this private repo), not a long-running Python agent.

- **GitHub repo (done):** versioned, backed up, reviewable. `.env`, `service-account.json`,
  `.venv/`, `data/` and `.adk/` are gitignored and never pushed.
- **GitHub Pages cannot run this:** Pages only serves static HTML/JS. The ADK agent needs a
  Python web server and must keep the Gemini key + service-account key server-side.
- **Always-on web UI (later):** deploy the same agent to **Google Cloud Run** with
  `adk deploy cloud_run` (or any container host), store `GOOGLE_API_KEY` and the service
  account in Secret Manager, and put **authentication** in front of it (Cloud Run IAM /
  IAP or Firebase Auth) because this agent can read and write your personal goals. Do not
  expose the ADK Web UI publicly without auth.
- **Scheduled reminders on GitHub (later):** a GitHub Actions cron job can run the Python
  tools headlessly (daily plan / overdue check) and open an issue or send an email; that
  needs the Sheets key as an Actions secret. This is the phase-2 reminder path.

## Not included yet (phase 2)
- Proactive push reminders (scheduled messages) - needs a scheduler (Cloud Scheduler /
  GitHub Actions cron) and a channel (email/WhatsApp). The due dates and check-in fields
  are already stored so reminders can be added without changing the data model.
- Deployment (Cloud Run / Agent Engine) - the agent is local-first and can be containerized
  later.
