# PinReady Pro (Personal Edition)

Personal Pinterest content creation and scheduling: pick a niche, discover Amazon products (scraped for your own use), generate SEO-focused pins with OpenAI, connect Pinterest via OAuth, and run semi-auto (approval) or full-auto flows with Celery scheduling.

**Single user.** There is no registration or multi-tenant auth—this is a self-hosted personal app.

> **Project location:** The full source was generated under `C:\Users\coetz\pinready-pro-build` because writing under `C:\Windows\System32\pinready-pro` is blocked on your machine. Copy or clone this folder to a normal development path (for example `C:\dev\pinready-pro`) before using Git or Docker.

## Prerequisites

- Docker and Docker Compose
- API keys you must supply:
  - **OPENAI_API_KEY** — [OpenAI API keys](https://platform.openai.com/api-keys)
  - **Pinterest app** — [Pinterest Developers](https://developers.pinterest.com/): create an app, note **Client ID** and **Client secret**
  - **AMAZON_ASSOCIATE_TAG** — your Amazon Associates tracking ID (optional but required for tagged affiliate URLs)
- Pinterest redirect URLs (after deployment, use your Render URL):
  - `https://<your-service>.onrender.com/auth/pinterest/callback`
  - Same for local: `http://localhost:8000/auth/pinterest/callback`

Public routes for Pinterest review (served by the backend):

- `GET /` — homepage HTML  
- `GET /privacy-policy` — privacy policy HTML  
- `GET /health` — `{ "status": "ok" }`  
- `GET /auth/pinterest/login` — starts OAuth  
- `GET /auth/pinterest/callback` — OAuth callback  

## Local run (Docker)

1. Copy `.env.example` to `.env` in the **repository root** and set at least:

   - `OPENAI_API_KEY`
   - `PINTEREST_CLIENT_ID`, `PINTEREST_CLIENT_SECRET`
   - `PINTEREST_REDIRECT_URI=http://localhost:8000/auth/pinterest/callback`
   - `AMAZON_ASSOCIATE_TAG` (your associate tag)

2. From the repo root:

   ```bash
   docker-compose up --build
   ```

3. Open **Frontend:** [http://localhost:3000](http://localhost:3000)  
   **Backend API:** [http://localhost:8000](http://localhost:8000)  
   **Health:** [http://localhost:8000/health](http://localhost:8000/health)

4. In the UI: set niche → discover products → generate pins → connect Pinterest → pick default board ID → enable scheduler as needed.

### Frontend only (local dev without Docker frontend)

```bash
cd frontend
npm install
set NEXT_PUBLIC_API_URL=http://localhost:8000
npm run dev
```

Ensure the backend is running (Docker `backend` service or `uvicorn`).

### Backend only (without Docker)

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
set DATABASE_URL=postgresql://pinready:pinready@localhost:5432/pinready
set REDIS_URL=redis://localhost:6379/0
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Run Postgres and Redis (e.g. via Docker) first.

## Deploy backend to Render

1. Push the repository to GitHub (from a **non–System32** folder).
2. In Render: **New → Blueprint** (or **Web Service**) and point at this repo.
3. Create **PostgreSQL** and **Redis** on Render; copy internal URLs.
4. Set environment variables on the **web** service (and the **Celery worker** services if you use the included `render.yaml`):

   | Variable | Notes |
   |----------|--------|
   | `DATABASE_URL` | Render Postgres connection string |
   | `REDIS_URL` | Render Redis URL |
   | `SECRET_KEY` | Long random string |
   | `BASE_URL` | `https://<your-service>.onrender.com` |
   | `FRONTEND_URL` | Where you run the Next.js app (e.g. `http://localhost:3000` during testing) |
   | `OPENAI_API_KEY` | OpenAI key |
   | `PINTEREST_CLIENT_ID` / `PINTEREST_CLIENT_SECRET` | Pinterest app |
   | `PINTEREST_REDIRECT_URI` | Must be exactly `https://<your-service>.onrender.com/auth/pinterest/callback` |
   | `AMAZON_ASSOCIATE_TAG` | Your Amazon Associates tag |

5. Deploy. Pinterest’s developer settings should list:

   - `https://<your-service>.onrender.com/`
   - `https://<your-service>.onrender.com/privacy-policy`
   - `https://<your-service>.onrender.com/auth/pinterest/callback`

6. Run the **frontend on your machine** (or host it separately). Point `NEXT_PUBLIC_API_URL` to your Render backend URL, for example:

   ```bash
   set NEXT_PUBLIC_API_URL=https://<your-service>.onrender.com
   npm run dev
   ```

## Architecture

- **Backend:** FastAPI, SQLAlchemy, PostgreSQL  
- **Queue:** Redis + Celery (worker + beat for scheduled ticks)  
- **AI:** OpenAI (`gpt-4o-mini`, JSON mode)  
- **Discovery:** Playwright + BeautifulSoup (Amazon search; respect Amazon and site terms for your jurisdiction)  
- **Frontend:** Next.js (dashboard pages under `/dashboard`, `/niche`, `/products`, etc.)

## Compliance

Amazon scraping and affiliate linking are subject to Amazon Associates Program policies and Amazon’s terms of use. Use this tool only in ways you are allowed to. Pinterest posting is subject to Pinterest’s API and content policies.
