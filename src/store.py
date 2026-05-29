"""
In-memory session store for OAuth states and authenticated user sessions.
Replace with Redis or a database in production.
"""
import secrets
import time
from typing import Optional

# slack_user_id -> {token, platform_user, linked_at}
_sessions: dict = {}

# state_token -> {slack_user_id, created_at}
_pending_states: dict = {}

_STATE_TTL = 600  # 10 minutes


def create_oauth_state(slack_user_id: str) -> str:
    state = secrets.token_urlsafe(32)
    _pending_states[state] = {
        "slack_user_id": slack_user_id,
        "created_at": time.time(),
    }
    return state


def consume_oauth_state(state: str) -> Optional[str]:
    """Pop and validate a state token. Returns Slack user ID on success."""
    entry = _pending_states.pop(state, None)
    if entry and (time.time() - entry["created_at"]) < _STATE_TTL:
        return entry["slack_user_id"]
    return None


def save_session(slack_user_id: str, token: str, platform_user: dict):
    _sessions[slack_user_id] = {
        "token": token,
        "platform_user": platform_user,
        "linked_at": time.time(),
    }


def get_session(slack_user_id: str) -> Optional[dict]:
    return _sessions.get(slack_user_id)


def is_authenticated(slack_user_id: str) -> bool:
    return slack_user_id in _sessions


def clear_session(slack_user_id: str):
    _sessions.pop(slack_user_id, None)
