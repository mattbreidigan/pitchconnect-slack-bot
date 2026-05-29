"""
Platform REST API client.

The mock data below simulates a media-relations platform where PR professionals
respond to journalist pitch requests. Replace the mock methods with real
requests.get / requests.post calls against your platform's API.
"""
import requests
from typing import Optional
from .config import Config

_MOCK_PITCHES = [
    {
        "id": "p001",
        "title": "Fintech startup founders for 2024 funding landscape story",
        "journalist": "Sarah Chen",
        "outlet": "TechCrunch",
        "deadline": "2026-06-10",
        "category": "Fintech",
        "status": "open",
        "description": (
            "Seeking founders who raised Series A or higher in 2024 to share "
            "candid perspectives on the tightening VC market and how they adapted "
            "their fundraising strategy."
        ),
    },
    {
        "id": "p002",
        "title": "AI in healthcare — clinical experts and operators needed",
        "journalist": "Mike Johnson",
        "outlet": "Forbes",
        "deadline": "2026-06-15",
        "category": "Healthcare AI",
        "status": "open",
        "description": (
            "Feature on health systems deploying AI for diagnostics and patient "
            "triage. Looking for physicians, CMOs, or health tech executives with "
            "real deployment experience and measurable outcomes."
        ),
    },
    {
        "id": "p003",
        "title": "Hybrid work policies — HR leaders and people ops",
        "journalist": "Priya Patel",
        "outlet": "Harvard Business Review",
        "deadline": "2026-06-20",
        "category": "Future of Work",
        "status": "open",
        "description": (
            "Seeking CHROs or VP-level HR leaders who can speak to measurable "
            "results from their hybrid-work rollouts — both wins and failures welcome."
        ),
    },
    {
        "id": "p004",
        "title": "Post-breach lessons: CISO perspectives on recovery",
        "journalist": "Tom Williams",
        "outlet": "Wired",
        "deadline": "2026-06-12",
        "category": "Cybersecurity",
        "status": "open",
        "description": (
            "Investigative piece on how organizations rebuild trust and operations "
            "after a significant breach. Looking for CISOs willing to speak on the "
            "record about incident response, communication strategy, and tech gaps."
        ),
    },
    {
        "id": "p005",
        "title": "Supply chain resilience — ops leaders post-pandemic",
        "journalist": "Lisa Park",
        "outlet": "Wall Street Journal",
        "deadline": "2026-06-25",
        "category": "Operations",
        "status": "open",
        "description": (
            "Examining how manufacturers and retailers rebuilt supply chain "
            "redundancy. Seeking VP of Operations or Chief Supply Chain Officers "
            "at mid-to-large companies."
        ),
    },
]

_MOCK_RESPONSES = [
    {"pitch_id": "p003", "pitch_title": "Hybrid work policies", "status": "accepted", "submitted_at": "2026-05-18"},
    {"pitch_id": "p001", "pitch_title": "Fintech startup founders", "status": "pending", "submitted_at": "2026-05-22"},
]


class PlatformAPIClient:
    """Authenticated client for all platform API calls."""

    def __init__(self, token: str):
        self.token = token
        self.base_url = Config.PLATFORM_BASE_URL
        self._session = requests.Session()
        self._session.headers.update({
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        })

    # ── Pitches ───────────────────────────────────────────────────────────────

    def list_pitches(self, query: str = "", category: str = "") -> list[dict]:
        """Return open pitches, optionally filtered by keyword or category."""
        # In production: GET /pitches?q=query&category=category&status=open
        results = _MOCK_PITCHES
        if query:
            q = query.lower()
            results = [
                p for p in results
                if q in p["title"].lower()
                or q in p["description"].lower()
                or q in p["category"].lower()
                or q in p["journalist"].lower()
                or q in p["outlet"].lower()
            ]
        if category:
            results = [p for p in results if category.lower() in p["category"].lower()]
        return results

    def get_pitch(self, pitch_id: str) -> Optional[dict]:
        """Fetch a single pitch by ID."""
        # In production: GET /pitches/{pitch_id}
        return next((p for p in _MOCK_PITCHES if p["id"] == pitch_id), None)

    # ── Responses ─────────────────────────────────────────────────────────────

    def submit_response(self, pitch_id: str, message: str, contact_email: str) -> dict:
        """Submit a response to a journalist pitch."""
        # In production: POST /pitches/{pitch_id}/responses
        return {
            "id": f"resp_{pitch_id}_{len(message) % 100:03d}",
            "pitch_id": pitch_id,
            "status": "submitted",
        }

    def list_my_responses(self) -> list[dict]:
        """Return the authenticated user's submitted responses."""
        # In production: GET /me/responses
        return _MOCK_RESPONSES
