from typing import Any

import httpx

from app.core.config import settings


async def send_text(to_phone: str, text: str) -> None:
    """
    Sends a WhatsApp text message via the WhatsApp Business Cloud API (Meta Graph API).
    `to_phone` should be E.164 format (e.g. +9198xxxxxx).
    """
    url = f"{settings.whatsapp_graph_api_base}/{settings.whatsapp_phone_number_id}/messages"
    headers = {"Authorization": f"Bearer {settings.whatsapp_access_token}"}
    payload: dict[str, Any] = {
        "messaging_product": "whatsapp",
        "to": to_phone,
        "type": "text",
        "text": {"body": text},
    }
    async with httpx.AsyncClient(timeout=15.0) as client:
        await client.post(url, json=payload, headers=headers)


def extract_incoming_text(payload: dict[str, Any]) -> tuple[str | None, str | None]:
    """
    Best-effort extractor for common WhatsApp webhook payload shape.
    Returns (from_phone, text).
    """
    try:
        entry = payload["entry"][0]
        change = entry["changes"][0]
        value = change["value"]
        messages = value.get("messages") or []
        if not messages:
            return None, None
        msg = messages[0]
        from_phone = msg.get("from")
        text = (msg.get("text") or {}).get("body")
        return from_phone, text
    except Exception:
        return None, None

