"""
Slack Block Kit UI builders.
Each function returns a list of block dicts (or a full modal dict).
"""


def auth_required_block(oauth_url: str) -> list:
    return [
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": (
                    ":wave: *Connect your platform account to get started.*\n\n"
                    "Link your account once and the bot will authenticate every "
                    "request automatically."
                ),
            },
        },
        {
            "type": "actions",
            "elements": [
                {
                    "type": "button",
                    "text": {"type": "plain_text", "text": "Connect Account", "emoji": True},
                    "style": "primary",
                    "url": oauth_url,
                    "action_id": "open_auth_url",
                }
            ],
        },
    ]


def welcome_block(platform_user: dict) -> list:
    return [
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": (
                    f":white_check_mark: *Account connected!*\n\n"
                    f"Welcome, *{platform_user['name']}* "
                    f"({platform_user['email']})\n"
                    f":office: {platform_user['company']}  ·  "
                    f"Plan: `{platform_user['plan']}`"
                ),
            },
        },
        {"type": "divider"},
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": (
                    "*Here's what you can do:*\n"
                    "• `/pitch` — browse open media pitches\n"
                    "• `/pitch search <keyword>` — filter by topic, outlet, or journalist\n"
                    "• `/pitch status` — view your account and submission history\n"
                    "• `/pitch disconnect` — unlink your account"
                ),
            },
        },
    ]


def pitch_list_block(pitches: list, query: str = "") -> list:
    if query:
        header = f':mag: *Results for "{query}"* — {len(pitches)} found'
    else:
        header = f":newspaper: *Open Pitches* — {len(pitches)} available"

    blocks: list = [
        {"type": "section", "text": {"type": "mrkdwn", "text": header}},
        {"type": "divider"},
    ]

    for pitch in pitches[:5]:  # Slack caps visible blocks in a message
        blocks.append(
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": (
                        f"*{pitch['title']}*\n"
                        f":pencil: {pitch['journalist']}  ·  "
                        f":newspaper: {pitch['outlet']}\n"
                        f":label: `{pitch['category']}`  ·  "
                        f":calendar: Deadline: *{pitch['deadline']}*"
                    ),
                },
                "accessory": {
                    "type": "button",
                    "text": {"type": "plain_text", "text": "View & Respond"},
                    "style": "primary",
                    "action_id": "view_pitch",
                    "value": pitch["id"],
                },
            }
        )
        blocks.append({"type": "divider"})

    if not pitches:
        blocks.append(
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": ":mag: No pitches matched your search. Try a broader term.",
                },
            }
        )

    return blocks


def pitch_detail_modal(pitch: dict) -> dict:
    return {
        "type": "modal",
        "callback_id": "submit_pitch_response",
        "private_metadata": pitch["id"],
        "title": {"type": "plain_text", "text": "Pitch Details"},
        "submit": {"type": "plain_text", "text": "Submit Response"},
        "close": {"type": "plain_text", "text": "Cancel"},
        "blocks": [
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*{pitch['title']}*\n\n{pitch['description']}",
                },
            },
            {"type": "divider"},
            {
                "type": "section",
                "fields": [
                    {"type": "mrkdwn", "text": f"*Journalist:*\n{pitch['journalist']}"},
                    {"type": "mrkdwn", "text": f"*Outlet:*\n{pitch['outlet']}"},
                    {"type": "mrkdwn", "text": f"*Category:*\n{pitch['category']}"},
                    {"type": "mrkdwn", "text": f"*Deadline:*\n{pitch['deadline']}"},
                ],
            },
            {"type": "divider"},
            {
                "type": "input",
                "block_id": "response_message",
                "label": {"type": "plain_text", "text": "Your Response"},
                "hint": {
                    "type": "plain_text",
                    "text": "Explain your expertise and why you're the right source for this story.",
                },
                "element": {
                    "type": "plain_text_input",
                    "action_id": "message_input",
                    "multiline": True,
                    "min_length": 30,
                    "placeholder": {
                        "type": "plain_text",
                        "text": "I'm a great fit because…",
                    },
                },
            },
            {
                "type": "input",
                "block_id": "contact_email",
                "label": {"type": "plain_text", "text": "Contact Email"},
                "element": {
                    "type": "plain_text_input",
                    "action_id": "email_input",
                    "placeholder": {"type": "plain_text", "text": "you@yourcompany.com"},
                },
            },
        ],
    }


def status_block(platform_user: dict, responses: list) -> list:
    accepted = sum(1 for r in responses if r["status"] == "accepted")
    pending = sum(1 for r in responses if r["status"] == "pending")

    blocks: list = [
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": (
                    f":bust_in_silhouette: *{platform_user['name']}*\n"
                    f"{platform_user['email']}  ·  {platform_user['company']}\n"
                    f"Plan: `{platform_user['plan']}`"
                ),
            },
        },
        {"type": "divider"},
        {
            "type": "section",
            "fields": [
                {"type": "mrkdwn", "text": f"*Total Responses:*\n{len(responses)}"},
                {"type": "mrkdwn", "text": f"*Accepted:*\n:white_check_mark: {accepted}"},
                {"type": "mrkdwn", "text": f"*Pending Review:*\n:hourglass: {pending}"},
            ],
        },
    ]

    if responses:
        blocks.append({"type": "divider"})
        blocks.append(
            {
                "type": "section",
                "text": {"type": "mrkdwn", "text": "*Recent Activity:*"},
            }
        )
        for r in responses[-3:]:
            status_icon = ":white_check_mark:" if r["status"] == "accepted" else ":hourglass:"
            blocks.append(
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": (
                            f"{status_icon} *{r['pitch_title']}*\n"
                            f"Submitted: {r['submitted_at']}  ·  Status: `{r['status']}`"
                        ),
                    },
                }
            )

    return blocks


def success_block(message: str) -> list:
    return [
        {
            "type": "section",
            "text": {"type": "mrkdwn", "text": f":white_check_mark: {message}"},
        }
    ]


def error_block(message: str) -> list:
    return [
        {
            "type": "section",
            "text": {"type": "mrkdwn", "text": f":x: {message}"},
        }
    ]


def help_block() -> list:
    return [
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": (
                    ":robot_face: *PitchConnect Slack Bot — Help*\n\n"
                    "*Commands:*\n"
                    "• `/pitch` — list all open media pitches\n"
                    "• `/pitch search <keyword>` — filter pitches by topic, outlet, or journalist\n"
                    "• `/pitch status` — view your profile and submission history\n"
                    "• `/pitch connect` — link your platform account via SSO\n"
                    "• `/pitch disconnect` — unlink your account\n\n"
                    "*Tip:* You can also @mention me in any channel to search pitches."
                ),
            },
        }
    ]
