"""
Slack bot: event handlers, slash commands, block actions, and modal submissions.
"""
from typing import Optional
from slack_bolt import App
from slack_bolt.adapter.flask import SlackRequestHandler
from flask import Flask

from .config import Config
from . import store, auth
from .api_client import PlatformAPIClient
from . import blocks
from .utils import logger, extract_text_from_event


class SlackBot:
    def __init__(self, flask_app: Flask):
        self.app = App(
            token=Config.SLACK_BOT_TOKEN,
            signing_secret=Config.SLACK_SIGNING_SECRET,
        )
        self.handler = SlackRequestHandler(self.app)
        self.flask_app = flask_app
        self.bot_user_id = self._get_bot_user_id()

        self._register_commands()
        self._register_actions()
        self._register_events()
        self._register_routes(flask_app)

        logger.info("SlackBot initialized")

    # ── Internal helpers ──────────────────────────────────────────────────────

    def _get_bot_user_id(self) -> str:
        try:
            return self.app.client.auth_test().get("user_id", "")
        except Exception as e:
            logger.error(f"Could not fetch bot user ID: {e}")
            return ""

    def _get_api(self, slack_user_id: str) -> Optional[PlatformAPIClient]:
        session = store.get_session(slack_user_id)
        if not session:
            return None
        return PlatformAPIClient(session["token"])

    def _send_auth_prompt(self, respond, slack_user_id: str):
        oauth_url = auth.get_oauth_url(slack_user_id)
        respond(
            blocks=blocks.auth_required_block(oauth_url),
            response_type="ephemeral",
        )

    # ── Slash commands ────────────────────────────────────────────────────────

    def _register_commands(self):

        @self.app.command("/pitch")
        def handle_pitch(ack, command, respond):
            ack()
            user_id = command["user_id"]
            text = command.get("text", "").strip()
            parts = text.split(None, 1)
            sub = parts[0].lower() if parts else ""
            arg = parts[1].strip() if len(parts) > 1 else ""

            # ── unauthenticated subcommands ───────────────────────────────────
            if sub == "connect":
                oauth_url = auth.get_oauth_url(user_id)
                respond(
                    blocks=blocks.auth_required_block(oauth_url),
                    response_type="ephemeral",
                )
                return

            if sub == "disconnect":
                store.clear_session(user_id)
                respond(text=":wave: Your account has been disconnected.", response_type="ephemeral")
                return

            if sub == "help" or (not sub and not store.is_authenticated(user_id)):
                if not store.is_authenticated(user_id):
                    self._send_auth_prompt(respond, user_id)
                else:
                    respond(blocks=blocks.help_block(), response_type="ephemeral")
                return

            # ── authenticated subcommands ─────────────────────────────────────
            api = self._get_api(user_id)
            if not api:
                self._send_auth_prompt(respond, user_id)
                return

            session = store.get_session(user_id)

            if sub == "search" and arg:
                pitches = api.list_pitches(query=arg)
                respond(blocks=blocks.pitch_list_block(pitches, query=arg), response_type="ephemeral")

            elif sub == "status":
                responses = api.list_my_responses()
                respond(
                    blocks=blocks.status_block(session["platform_user"], responses),
                    response_type="ephemeral",
                )

            elif sub == "help":
                respond(blocks=blocks.help_block(), response_type="ephemeral")

            else:
                # Default: show open pitches
                pitches = api.list_pitches(query=sub if sub else "")
                respond(blocks=blocks.pitch_list_block(pitches), response_type="ephemeral")

    # ── Block actions ─────────────────────────────────────────────────────────

    def _register_actions(self):

        @self.app.action("open_auth_url")
        def noop_auth_url(ack, body):
            # URL buttons handle navigation in the browser; just ack
            ack()

        @self.app.action("view_pitch")
        def handle_view_pitch(ack, body, client):
            ack()
            user_id = body["user"]["id"]
            pitch_id = body["actions"][0]["value"]

            api = self._get_api(user_id)
            if not api:
                return

            pitch = api.get_pitch(pitch_id)
            if not pitch:
                logger.warning(f"Pitch {pitch_id} not found")
                return

            client.views_open(
                trigger_id=body["trigger_id"],
                view=blocks.pitch_detail_modal(pitch),
            )

        @self.app.view("submit_pitch_response")
        def handle_response_submission(ack, body, view, client):
            ack()
            user_id = body["user"]["id"]
            pitch_id = view["private_metadata"]
            values = view["state"]["values"]
            message = values["response_message"]["message_input"]["value"]
            email = values["contact_email"]["email_input"]["value"]

            api = self._get_api(user_id)
            if not api:
                return

            try:
                api.submit_response(pitch_id, message, email)
                client.chat_postMessage(
                    channel=user_id,
                    blocks=blocks.success_block(
                        "Response submitted! The journalist will review your pitch "
                        "and reach out if it's a match."
                    ),
                )
                logger.info(f"User {user_id} submitted response to pitch {pitch_id}")
            except Exception as e:
                logger.error(f"Error submitting response: {e}")
                client.chat_postMessage(
                    channel=user_id,
                    blocks=blocks.error_block("Failed to submit your response. Please try again."),
                )

    # ── Events ────────────────────────────────────────────────────────────────

    def _register_events(self):

        @self.app.event("app_mention")
        def handle_mention(event, say):
            user_id = event["user"]
            thread_ts = event.get("thread_ts") or event.get("ts")
            text = extract_text_from_event(event)

            if not store.is_authenticated(user_id):
                oauth_url = auth.get_oauth_url(user_id)
                say(
                    blocks=blocks.auth_required_block(oauth_url),
                    thread_ts=thread_ts,
                )
                return

            api = self._get_api(user_id)
            if not api:
                return

            pitches = api.list_pitches(query=text)
            say(
                blocks=blocks.pitch_list_block(pitches, query=text),
                thread_ts=thread_ts,
            )

        @self.app.event("message")
        def handle_dm(event, say):
            # Only respond to direct messages, not channel messages
            if event.get("channel_type") != "im":
                return
            if event.get("bot_id") or event.get("subtype"):
                return

            user_id = event.get("user")
            text = extract_text_from_event(event)

            if not store.is_authenticated(user_id):
                oauth_url = auth.get_oauth_url(user_id)
                say(blocks=blocks.auth_required_block(oauth_url))
                return

            api = self._get_api(user_id)
            if api:
                pitches = api.list_pitches(query=text)
                say(blocks=blocks.pitch_list_block(pitches, query=text))

    # ── Flask routes ──────────────────────────────────────────────────────────

    def _register_routes(self, flask_app: Flask):
        from flask import request, jsonify

        @flask_app.route("/slack/events", methods=["POST"])
        def slack_events():
            if request.json and request.json.get("type") == "url_verification":
                return jsonify({"challenge": request.json["challenge"]})
            return self.handler.handle(request)

        @flask_app.route("/health")
        def health():
            try:
                ok = self.app.client.auth_test().get("ok", False)
                return jsonify({
                    "status": "healthy" if ok else "unhealthy",
                    "slack": "connected" if ok else "error",
                    "sessions": len(store._sessions),
                })
            except Exception as e:
                return jsonify({"status": "unhealthy", "error": str(e)}), 500

        @flask_app.route("/")
        def index():
            return jsonify({"name": "pitchconnect-slack-bot", "version": "1.0.0", "status": "running"})
