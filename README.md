# SchemeFinder

A polished, mobile-first hackathon prototype for discovering support programmes. Its central rule is **AI explains. Rules decide.** The FastAPI backend makes every eligibility decision deterministically; Groq can only turn those verified facts into a short explanation or answer questions from supplied eligible-scheme context.

> **Prototype notice:** Every seeded scheme is explicitly marked as `prototype_demo`. It is not official government information and must be verified at the source website before applying.

## What is included

- Mock phone OTP registration, 4-digit PIN login, JWT sessions and lockout after repeated failed login attempts.
- Profile collection for age, gender, state, occupation, income and profile tags.
- Deterministic, evidence-producing eligibility engine.
- Discovery dashboard, dedicated verified-eligibility dashboard, AI explanation labels, scheme detail/document checklist, saved-to-applied tracker and scoped chat.
- English, Hindi and Tamil UI translations through i18next.
- MongoDB support with a seamless in-memory fallback for a no-database local demo.

## Structure

```text
SchemeFinder/
├── backend/
│   ├── app/                  # API, auth, database, eligibility and Groq layer
│   ├── tests/                # eligibility and API-flow tests
│   ├── seed_schemes.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/ pages/ context/ services/ i18n/
│   │   └── App.jsx
│   └── package.json
└── README.md
```

## Local setup

### Prerequisites

- Python 3.11+
- Node.js 20+ and pnpm (or adapt the frontend commands for npm)
- Optional: MongoDB Community Server or MongoDB Atlas
- Optional: Groq API key for live AI wording and chat

### Backend

From `backend/`:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```

The API starts at `http://localhost:8000`; OpenAPI docs are at `http://localhost:8000/docs`.

`MONGODB_URI` is optional for the demo. If it is blank or MongoDB cannot be reached, the API uses an in-memory store, seeds demo schemes on startup and remains fully demonstrable. Configure `MONGODB_URI` and `MONGODB_DATABASE` in `.env` to persist real demo data. Set a long random `JWT_SECRET` before anything beyond a local prototype.

### Frontend

From `frontend/` in a second terminal:

```powershell
pnpm install
pnpm dev
```

Open `http://localhost:5173`. The frontend defaults to `http://localhost:8000/api`; set `VITE_API_URL` before starting it if the API is elsewhere.

For a production bundle:

```powershell
pnpm build
pnpm preview
```

The scripts use Vite's runner config loader, which is compatible with restrictive local Windows environments as well as standard Vite installs.

## Database and seed data

Run this only when you want to overwrite the current prototype records:

```powershell
python seed_schemes.py
```

The record list lives in `backend/app/seed.py`. Each record has a description, deadline, source URL, preparation documents and an `eligibility` object. Keep `data_status: "prototype_demo"` for invented demo records. Do not present unverified eligibility rules as official; for verified records, record the official source URL and preserve the source's exact requirements.

## Eligibility engine

`backend/app/eligibility.py` is the authority. It evaluates a profile against every scheme before any AI call:

- `min_age` and `max_age` are inclusive boundaries.
- `max_income` is inclusive; a missing value means no income restriction.
- `allowed_states` and `allowed_genders` use OR logic; an empty list means unrestricted.
- `required_tags` uses AND logic; every listed tag must be present.
- A missing or null criterion does not apply.

The result contains `eligible`, per-rule booleans and trusted facts. `/api/schemes/eligible` includes only `eligible: true` results. The basic matching section on Home is intentionally labelled as discovery, not final eligibility.

## Groq configuration

Set `GROQ_API_KEY` and optionally `GROQ_MODEL` in `backend/.env`. The backend sends Groq only the deterministic result plus fact context. It enforces a short timeout and a two-sentence explanation cap. The system instructions forbid the model from calculating eligibility, overriding rules, or inventing deadlines, documents, links or requirements.

If Groq is unavailable or no key is configured, the app stays functional and clearly identifies a local fact-based fallback. Adjust the prompts in `backend/app/groq_service.py` if the team changes the assistant's tone; do not broaden its authoritative scope.

## Localization

Translations are in `frontend/src/i18n/en.json`, `hi.json`, and `ta.json`. To add a language:

1. Copy `en.json` to a new language code file and translate every key.
2. Import it and add it to `resources` in `frontend/src/i18n/index.js`.
3. Add a language option in `SettingsPage.jsx`.

UI labels use i18next; prototype scheme records remain in their single seed language.

## Tests

From `backend/`, with the virtual environment activated:

```powershell
pytest -q
```

The suite covers all critical eligibility cases: complete match, every individual failing criterion, multiple required tags, unrestricted arrays, and age/income boundaries. It also tests mock registration, login, profile update, eligible-schemes retrieval, saving and manual applied status.

## API summary

- `POST /api/auth/register`, `POST /api/auth/verify-otp`, `POST /api/auth/login`
- `GET|PUT /api/user/profile`
- `GET /api/schemes/all`, `GET /api/schemes/eligible`, `GET /api/schemes/{scheme_id}`
- `POST|GET /api/user/saved-schemes`, `PUT /api/user/saved-schemes/{scheme_id}`
- `POST /api/chat`

## Prototype limitations

- OTP is deliberately mocked and printed only to the backend terminal; it is never returned in the API response.
- Seed data and all eligibility rules are demonstration data.
- Application status is a user-controlled tracker; the app never submits or verifies a government application.
- AI never determines eligibility and can fall back to local trusted wording.
- SchemeFinder is independent and is not an official government portal.
