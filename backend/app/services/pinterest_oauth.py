import base64
import secrets
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode

import httpx

from app.config import get_settings

PINTEREST_AUTH = "https://www.pinterest.com/oauth/"
PINTEREST_TOKEN = "https://api.pinterest.com/v5/oauth/token"
PINTEREST_SCOPES = (
    "pins:read pins:write boards:read boards:write user_accounts:read analytics:read"
)


def build_authorization_url(state: str) -> str:
    s = get_settings()
    params = {
        "client_id": s.pinterest_client_id,
        "redirect_uri": s.pinterest_redirect_uri,
        "response_type": "code",
        "scope": PINTEREST_SCOPES,
        "state": state,
    }
    return f"{PINTEREST_AUTH}?{urlencode(params)}"


def exchange_code_for_tokens(code: str) -> dict:
    s = get_settings()
    if not s.pinterest_client_id or not s.pinterest_client_secret:
        raise ValueError("Pinterest client id/secret not configured")
    basic = base64.b64encode(
        f"{s.pinterest_client_id}:{s.pinterest_client_secret}".encode()
    ).decode()
    data = {
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": s.pinterest_redirect_uri,
    }
    headers = {
        "Authorization": f"Basic {basic}",
        "Content-Type": "application/x-www-form-urlencoded",
    }
    with httpx.Client(timeout=60.0) as client:
        r = client.post(PINTEREST_TOKEN, data=data, headers=headers)
        r.raise_for_status()
        return r.json()


def refresh_access_token(refresh_token: str) -> dict:
    s = get_settings()
    basic = base64.b64encode(
        f"{s.pinterest_client_id}:{s.pinterest_client_secret}".encode()
    ).decode()
    data = {"grant_type": "refresh_token", "refresh_token": refresh_token}
    headers = {
        "Authorization": f"Basic {basic}",
        "Content-Type": "application/x-www-form-urlencoded",
    }
    with httpx.Client(timeout=60.0) as client:
        r = client.post(PINTEREST_TOKEN, data=data, headers=headers)
        r.raise_for_status()
        return r.json()


def token_expires_at_from_response(payload: dict) -> datetime | None:
    sec = payload.get("expires_in") or payload.get("expires_in_seconds")
    if sec is None:
        return None
    try:
        return datetime.now(timezone.utc) + timedelta(seconds=int(sec))
    except (TypeError, ValueError):
        return None


def new_oauth_state() -> str:
    return secrets.token_urlsafe(32)
