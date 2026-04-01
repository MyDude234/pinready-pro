from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.api import api_router
from app.config import get_settings
from app.database import get_db, init_db
from app.models.pinterest_account import PinterestAccount
from app.services import pinterest_oauth
from app.services.pinterest_api import get_me
from app.services.redis_store import delete_oauth_state, get_oauth_state, set_oauth_state


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(title="PinReady Pro API", lifespan=lifespan)

s = get_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=[s.frontend_url, s.base_url, "http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api")


def _home_html() -> str:
    return """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>PinReady Pro (Personal Edition)</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 720px; margin: 48px auto; padding: 0 16px; line-height: 1.6; color: #222; }
    h1 { font-size: 1.75rem; }
    a { color: #0a66c2; }
  </style>
</head>
<body>
  <h1>PinReady Pro (Personal Edition)</h1>
  <p>
    PinReady Pro is a personal Pinterest content creation and scheduling tool. It helps you pick a niche,
    discover products, generate SEO-focused pins with AI, and schedule or post them to Pinterest using your own account.
  </p>
  <p>This site is used for Pinterest app review and OAuth redirect validation. It is intended for single-user, personal use only.</p>
  <p><a href="/privacy-policy">Privacy policy</a></p>
</body>
</html>"""


def _privacy_html() -> str:
    return """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>Privacy Policy — PinReady Pro</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 720px; margin: 48px auto; padding: 0 16px; line-height: 1.6; color: #222; }
    h1 { font-size: 1.75rem; }
    a { color: #0a66c2; }
  </style>
</head>
<body>
  <h1>Privacy Policy</h1>
  <p><strong>Last updated:</strong> April 1, 2026</p>
  <h2>Who we are</h2>
  <p>PinReady Pro (Personal Edition) is a self-hosted application for a single user. There is no multi-tenant service,
  public user registration, or advertising network operated through this app.</p>
  <h2>Data we process</h2>
  <p>The application may store niche preferences, discovered product metadata, generated pin text, scheduling settings,
  and Pinterest OAuth tokens that you authorize. Data is kept in databases you control (for example PostgreSQL on Render or Docker).</p>
  <h2>Third parties</h2>
  <p>When you connect Pinterest or use AI features, your requests are sent to Pinterest and your chosen AI provider
  according to their terms. Amazon affiliate links may include your associate tag.</p>
  <h2>Contact</h2>
  <p>For questions about this policy, contact the owner of this deployment.</p>
  <p><a href="/">Home</a></p>
</body>
</html>"""


@app.get("/", response_class=HTMLResponse)
def homepage() -> str:
    return _home_html()


@app.get("/privacy-policy", response_class=HTMLResponse)
def privacy_policy() -> str:
    return _privacy_html()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/auth/pinterest/login")
def pinterest_login_start(request: Request) -> RedirectResponse:
    cfg = get_settings()
    if not cfg.pinterest_client_id:
        raise HTTPException(500, "PINTEREST_CLIENT_ID is not configured")
    state = pinterest_oauth.new_oauth_state()
    next_url = request.query_params.get("next") or cfg.frontend_url
    set_oauth_state(state, {"next": next_url})
    url = pinterest_oauth.build_authorization_url(state)
    return RedirectResponse(url, status_code=302)


@app.get("/auth/pinterest/callback")
def pinterest_callback(
    code: str | None = None,
    state: str | None = None,
    error: str | None = None,
    error_description: str | None = None,
    db: Session = Depends(get_db),
) -> RedirectResponse:
    cfg = get_settings()
    if error:
        msg = error_description or error
        return RedirectResponse(f"{cfg.frontend_url}/pinterest-accounts?error={msg[:200]}", status_code=302)
    if not code or not state:
        raise HTTPException(400, "Missing code or state")
    payload = get_oauth_state(state)
    if not payload:
        raise HTTPException(400, "Invalid or expired OAuth state")
    delete_oauth_state(state)
    try:
        tokens = pinterest_oauth.exchange_code_for_tokens(code)
    except Exception as e:  # noqa: BLE001
        return RedirectResponse(f"{cfg.frontend_url}/pinterest-accounts?error=token_exchange_failed", status_code=302)
    access = tokens.get("access_token", "")
    refresh = tokens.get("refresh_token", "")
    exp = pinterest_oauth.token_expires_at_from_response(tokens)
    display = "Pinterest"
    pinterest_user_id = None
    if access:
        try:
            me = get_me(access)
            display = (
                me.get("username")
                or me.get("business_name")
                or me.get("profile_image")
                or "Pinterest"
            )
            pinterest_user_id = str(me.get("id") or me.get("user_account_id") or "") or None
        except Exception:
            pass
    existing = db.query(PinterestAccount).filter(PinterestAccount.is_active.is_(True)).first()
    acc = PinterestAccount(
        display_name=display[:250],
        pinterest_user_id=pinterest_user_id,
        access_token=access,
        refresh_token=refresh,
        token_expires_at=exp,
        is_active=existing is None,
    )
    db.add(acc)
    db.commit()
    db.refresh(acc)
    next_base = (payload.get("next") or cfg.frontend_url).rstrip("/")
    return RedirectResponse(f"{next_base}/pinterest-accounts?connected=1", status_code=302)


def run() -> None:
    import uvicorn

    cfg = get_settings()
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=cfg.port,
        reload=False,
    )


if __name__ == "__main__":
    run()
