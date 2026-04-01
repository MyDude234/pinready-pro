from datetime import datetime, timedelta, timezone

import httpx
from sqlalchemy.orm import Session

from app.models.pinterest_account import PinterestAccount
from app.services import pinterest_oauth

BASE = "https://api.pinterest.com/v5"


def _headers(access_token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {access_token}"}


def ensure_fresh_token(db: Session, account: PinterestAccount) -> PinterestAccount:
    if not account.refresh_token:
        return account
    exp = account.token_expires_at
    if exp is None:
        return account
    if exp > datetime.now(timezone.utc) + timedelta(minutes=2):
        return account
    try:
        payload = pinterest_oauth.refresh_access_token(account.refresh_token)
    except Exception:
        return account
    account.access_token = payload.get("access_token", account.access_token)
    if payload.get("refresh_token"):
        account.refresh_token = payload["refresh_token"]
    account.token_expires_at = pinterest_oauth.token_expires_at_from_response(payload)
    db.commit()
    db.refresh(account)
    return account


def get_me(access_token: str) -> dict:
    with httpx.Client(timeout=30.0) as client:
        r = client.get(f"{BASE}/user_account", headers=_headers(access_token))
        r.raise_for_status()
        return r.json()


def list_boards(access_token: str, page_size: int = 50) -> list[dict]:
    with httpx.Client(timeout=30.0) as client:
        r = client.get(
            f"{BASE}/boards",
            headers=_headers(access_token),
            params={"page_size": page_size},
        )
        r.raise_for_status()
        data = r.json()
        return data.get("items") or data.get("data") or []


def create_pin(
    access_token: str,
    *,
    board_id: str,
    image_url: str,
    title: str,
    description: str,
    link: str | None,
) -> dict:
    body: dict = {
        "board_id": board_id,
        "title": (title or "Pin")[:100],
        "description": (description or "")[:800],
        "media_source": {"source_type": "image_url", "url": image_url},
    }
    if link:
        body["link"] = link[:2048]
    with httpx.Client(timeout=60.0) as client:
        r = client.post(f"{BASE}/pins", headers=_headers(access_token), json=body)
        r.raise_for_status()
        return r.json()
