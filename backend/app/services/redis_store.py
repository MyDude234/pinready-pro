import json
from typing import Any

import redis

from app.config import get_settings


def _client() -> redis.Redis:
    return redis.Redis.from_url(get_settings().redis_url, decode_responses=True)


def set_oauth_state(state: str, payload: dict[str, Any], ttl_seconds: int = 600) -> None:
    _client().setex(f"oauth:{state}", ttl_seconds, json.dumps(payload))


def get_oauth_state(state: str) -> dict[str, Any] | None:
    raw = _client().get(f"oauth:{state}")
    if not raw:
        return None
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return None


def delete_oauth_state(state: str) -> None:
    _client().delete(f"oauth:{state}")
