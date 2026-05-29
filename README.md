# PitchConnect Slack Bot

A production-ready Slack bot that integrates with a media-relations platform, letting PR professionals search journalist pitch requests, respond to opportunities, and manage their submissions — all from Slack.

Built with **Slack Bolt (Python)**, deployed on **Heroku**, with full **SSO / OAuth 2.0** account linking.

## Features

- **SSO authentication** — users link their platform account once via OAuth; every subsequent request is authenticated automatically
- **Slash commands** with subcommand routing (`/pitch`, `/pitch search`, `/pitch status`)
- **Interactive Block Kit UI** — rich cards, inline buttons, and multi-field modal forms
- **REST API integration** — authenticated per-user calls to the platform API
- **Thread-aware** — bot responses stay in context within Slack threads
- **Heroku-ready** — `Procfile` + `runtime.txt` included, respects `$PORT`

## Quick Start

1. **Install dependencies**
   ```sh
   pip install -r requirements.txt
   ```

2. **Configure environment variables**
   ```sh
   cp .env.example .env
   # Fill in SLACK_BOT_TOKEN, SLACK_SIGNING_SECRET, and platform OAuth credentials
   ```

3. **Run locally**
   ```sh
   python -m src.app
   ```

4. **Set your Slack app's Event Subscription URL**
   ```
   https://your-domain.com/slack/events
   ```

## Project Structure

```
src/
    app.py          # Flask entry point + OAuth callback routes
    bot.py          # SlackBot class — commands, actions, events
    api_client.py   # Platform REST API client
    auth.py         # OAuth / SSO URL generation and token exchange
    store.py        # In-memory session store (swap for Redis in production)
    blocks.py       # Block Kit UI builders
    config.py       # Environment config
    utils.py        # Logging and text helpers
Procfile            # Heroku process definition
runtime.txt         # Python version for Heroku
.env.example        # Environment variable template
requirements.txt
```

## Environment Variables

| Variable | Description |
|---|---|
| `SLACK_BOT_TOKEN` | Bot OAuth token (`xoxb-…`) |
| `SLACK_SIGNING_SECRET` | Slack app signing secret |
| `PLATFORM_CLIENT_ID` | Your platform's OAuth client ID |
| `PLATFORM_CLIENT_SECRET` | Your platform's OAuth client secret |
| `PLATFORM_BASE_URL` | Platform REST API base URL |
| `APP_BASE_URL` | Public URL of this app (used for OAuth redirects) |
| `PLATFORM_REDIRECT_URI` | `APP_BASE_URL/auth/callback` |
| `PORT` | Server port (Heroku sets this automatically) |
| `LOG_LEVEL` | `DEBUG` / `INFO` / `WARNING` / `ERROR` (default: `INFO`) |

## Slash Command Reference

| Command | Description |
|---|---|
| `/pitch` | Browse all open media pitches |
| `/pitch search <keyword>` | Filter by topic, journalist, or outlet |
| `/pitch status` | View your account info and submission history |
| `/pitch connect` | Link your platform account via SSO |
| `/pitch disconnect` | Unlink your account |
| `/pitch help` | Show command reference |

## SSO / Authentication Flow

1. User runs `/pitch` (or any authenticated command) for the first time
2. Bot sends an ephemeral message with a **Connect Account** button
3. User clicks → redirected to the platform's OAuth authorization page
4. After login, platform redirects to `/auth/callback` with an auth code
5. Bot exchanges the code for an access token and stores the session
6. Bot sends the user a DM confirming the link — all future commands work automatically

## Slack App Setup

1. Create a Slack app at [api.slack.com/apps](https://api.slack.com/apps)
2. Add OAuth scopes: `app_mentions:read`, `chat:write`, `commands`, `im:history`, `im:write`
3. Enable Event Subscriptions → add `app_mention` and `message.im`
4. Add slash command `/pitch` pointing to `https://your-domain.com/slack/events`
5. Enable Interactivity → set Request URL to `https://your-domain.com/slack/events`
6. Install the app to your workspace

## Deploying to Heroku

```sh
heroku create your-app-name
heroku config:set SLACK_BOT_TOKEN=xoxb-...
heroku config:set SLACK_SIGNING_SECRET=...
heroku config:set APP_BASE_URL=https://your-app-name.herokuapp.com
git push heroku main
```

## API Endpoints

| Endpoint | Description |
|---|---|
| `POST /slack/events` | Slack event webhook + slash commands |
| `GET /auth/login` | OAuth entry point (redirects to platform) |
| `GET /auth/callback` | OAuth callback — exchanges code, links account |
| `GET /health` | Health check |

## Security

- All Slack requests verified via signing secrets (handled by Slack Bolt)
- OAuth state tokens are single-use and expire after 10 minutes
- Access tokens stored server-side only — never sent to the client
- HTTPS required in production

## License

MIT
