"""
OAuth / SSO manager.

In production: replace exchange_code() with a real POST to your platform's
token endpoint, and get_oauth_url() with your platform's authorization URL.
"""
import urllib.parse
from . import config, store


def get_oauth_url(slack_user_id: str) -> str:
    """Build the authorization URL the user visits to log in via SSO."""
    state = store.create_oauth_state(slack_user_id)
    params = urllib.parse.urlencode({
        "client_id": config.Config.PLATFORM_CLIENT_ID,
        "redirect_uri": config.Config.PLATFORM_REDIRECT_URI,
        "response_type": "code",
        "state": state,
        "scope": "read write",
    })
    # In production, swap this base URL for your platform's /oauth/authorize endpoint
    return f"{config.Config.APP_BASE_URL}/auth/login?{params}"


def exchange_code(code: str) -> dict:
    """
    Exchange an authorization code for an access token + platform user profile.

    In production: POST to your platform's /oauth/token endpoint and return
    the real access_token and user object.
    """
    return {
        "access_token": f"ptk_{code[:8]}_live",
        "token_type": "Bearer",
        "user": {
            "id": "usr_demo_001",
            "name": "Alex Rivera",
            "email": "alex.rivera@example.com",
            "company": "Rivera PR Agency",
            "plan": "Professional",
            "avatar": ":bust_in_silhouette:",
        },
    }
