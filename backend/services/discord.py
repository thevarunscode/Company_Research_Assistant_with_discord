"""Discord bot integration: posts the research report + PDF to a channel."""

import json
import re

import httpx

from models import Report

DISCORD_API = "https://discord.com/api/v10"

# Human-readable causes for the Discord API errors users actually hit.
ERROR_HINTS = {
    401: "Invalid bot token.",
    403: ("The bot has no access to that channel — invite it to the server and "
          "grant it 'View Channel', 'Send Messages' and 'Attach Files'."),
    404: "Channel not found — double-check the Channel ID.",
    429: "Discord rate limit hit — try again in a few seconds.",
}


class DiscordError(Exception):
    pass


async def send_report(
    bot_token: str,
    channel_id: str,
    applicant_name: str,
    applicant_email: str,
    report: Report,
    pdf_bytes: bytes,
) -> None:
    slug = re.sub(r"[^a-z0-9]+", "-", report.company_name.lower()).strip("-") or "company"
    payload = {
        "embeds": [{
            "title": "📊 Company Research Report",
            "description": f"Research completed for **{report.company_name}**",
            "color": 0xD9A441,
            "fields": [
                {"name": "Applicant Name", "value": applicant_name or "—", "inline": True},
                {"name": "Applicant Email", "value": applicant_email or "—", "inline": True},
                {"name": "​", "value": "​", "inline": True},
                {"name": "Company Name", "value": report.company_name, "inline": True},
                {"name": "Company Website", "value": report.website or "—", "inline": True},
            ],
            "footer": {"text": "Research AI — Company Intelligence"},
        }]
    }

    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(
            f"{DISCORD_API}/channels/{channel_id.strip()}/messages",
            headers={"Authorization": f"Bot {bot_token.strip()}"},
            data={"payload_json": json.dumps(payload)},
            files={"files[0]": (f"{slug}-research-report.pdf", pdf_bytes, "application/pdf")},
        )

    if resp.status_code >= 400:
        hint = ERROR_HINTS.get(resp.status_code)
        if hint is None:
            try:
                hint = resp.json().get("message", resp.text[:200])
            except Exception:
                hint = resp.text[:200]
        raise DiscordError(f"Discord API error {resp.status_code}: {hint}")
