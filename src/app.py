"""
Application entry point.
Boots Flask, registers the SlackBot, and adds OAuth callback routes.
"""
import sys
import signal
import threading
import time
from flask import Flask, request, redirect, jsonify
from slack_sdk import WebClient

from .bot import SlackBot
from .config import Config
from .utils import logger
from . import store, auth
from . import blocks


def create_app() -> Flask:
    Config.validate()

    app = Flask(__name__)
    app.config["DEBUG"] = Config.DEBUG

    bot = SlackBot(app)

    # ── OAuth / SSO routes ────────────────────────────────────────────────────

    @app.route("/auth/login")
    def auth_login():
        """
        Entry point for the SSO flow.

        In production: redirect to your platform's real OAuth authorization URL.
        For demo purposes, we auto-redirect to /auth/callback with a mock code
        so the full flow can be exercised without a live platform backend.
        """
        state = request.args.get("state", "")
        # Build the callback URL preserving state + mock code
        callback_url = (
            f"{Config.APP_BASE_URL}/auth/callback"
            f"?state={state}&code=demo_{state[:8]}"
        )
        return redirect(callback_url)

    @app.route("/auth/callback")
    def auth_callback():
        """Handle the OAuth redirect after the user authenticates on the platform."""
        state = request.args.get("state", "")
        code = request.args.get("code", "")
        error = request.args.get("error", "")

        if error:
            logger.warning(f"OAuth error: {error}")
            return _html_page("Authentication Failed", f"Error: {error}"), 400

        slack_user_id = store.consume_oauth_state(state)
        if not slack_user_id:
            return _html_page(
                "Link Expired",
                "This login link has expired or is invalid. "
                "Run <code>/pitch connect</code> in Slack to try again.",
            ), 400

        token_data = auth.exchange_code(code)
        store.save_session(slack_user_id, token_data["access_token"], token_data["user"])

        # DM the user in Slack to confirm the link
        try:
            slack_client = WebClient(token=Config.SLACK_BOT_TOKEN)
            slack_client.chat_postMessage(
                channel=slack_user_id,
                blocks=blocks.welcome_block(token_data["user"]),
            )
        except Exception as e:
            logger.error(f"Could not DM user {slack_user_id} after auth: {e}")

        logger.info(f"User {slack_user_id} authenticated as {token_data['user']['email']}")
        return _html_page(
            "Account Connected!",
            "You can close this tab and return to Slack.",
            success=True,
        )

    logger.info(f"App ready — listening on port {Config.PORT}")
    logger.info(f"APP_BASE_URL: {Config.APP_BASE_URL}")
    return app


def _html_page(title: str, body: str, success: bool = False) -> str:
    icon = "✅" if success else "⚠️"
    return f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <title>{title}</title>
  <style>
    body {{ font-family: -apple-system, sans-serif; text-align: center; padding: 80px 20px; color: #1d1c1d; }}
    h2 {{ font-size: 2rem; margin-bottom: 12px; }}
    p  {{ font-size: 1.1rem; color: #616061; }}
  </style>
</head>
<body>
  <h2>{icon} {title}</h2>
  <p>{body}</p>
</body>
</html>"""


def _cleanup_loop():
    while True:
        time.sleep(300)
        try:
            # Purge stale pending OAuth states (already expired by TTL in store)
            store._pending_states.clear()
            logger.debug("Cleared stale OAuth states")
        except Exception as e:
            logger.error(f"Cleanup error: {e}")


def main():
    signal.signal(signal.SIGINT, lambda s, f: sys.exit(0))
    signal.signal(signal.SIGTERM, lambda s, f: sys.exit(0))

    threading.Thread(target=_cleanup_loop, daemon=True).start()

    app = create_app()
    app.run(
        host="0.0.0.0",
        port=Config.PORT,
        debug=Config.DEBUG,
        use_reloader=False,
    )


if __name__ == "__main__":
    main()
