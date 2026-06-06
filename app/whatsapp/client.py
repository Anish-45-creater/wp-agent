"""
app/whatsapp/client.py — WhatsApp Cloud API integration.

Handles:
  - Sending text messages
  - Parsing incoming webhook payloads
  - Extracting sender phone, name, and message text
"""
import logging
import requests
from config.settings import settings

logger = logging.getLogger(__name__)

WA_API_URL = "https://graph.facebook.com/v19.0/{phone_number_id}/messages"


def send_whatsapp_message(to: str, text: str) -> bool:
    """
    Send a text message via WhatsApp Cloud API.

    Args:
        to: Recipient phone number in E.164 format (e.g. 919876543210)
        text: Message body (max 4096 chars for text)

    Returns:
        True if sent successfully.
    """
    if not settings.WHATSAPP_ACCESS_TOKEN or not settings.WHATSAPP_PHONE_NUMBER_ID:
        logger.error("WhatsApp credentials not configured.")
        return False

    # WhatsApp messages max 4096 chars; split if needed
    chunks = [text[i: i + 4000] for i in range(0, len(text), 4000)]

    url = WA_API_URL.format(phone_number_id=settings.WHATSAPP_PHONE_NUMBER_ID)
    headers = {
        "Authorization": f"Bearer {settings.WHATSAPP_ACCESS_TOKEN}",
        "Content-Type": "application/json",
    }

    success = True
    for chunk in chunks:
        payload = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": to,
            "type": "text",
            "text": {"preview_url": False, "body": chunk},
        }
        try:
            r = requests.post(url, json=payload, headers=headers, timeout=10)
            r.raise_for_status()
            logger.info("Sent WA message to %s (%d chars)", to, len(chunk))
        except Exception as exc:
            logger.exception("Failed to send WA message to %s: %s", to, exc)
            success = False

    return success


def parse_incoming_message(payload: dict) -> list[dict]:
    """
    Parse WhatsApp Cloud API webhook payload.

    Returns a list of message dicts:
    [
      {
        "from_phone": "919876543210",
        "name": "John",
        "text": "Hello",
        "message_id": "wamid.xxx",
        "wa_id": "919876543210",
      }
    ]
    """
    messages = []
    try:
        for entry in payload.get("entry", []):
            for change in entry.get("changes", []):
                value = change.get("value", {})
                contacts = {c["wa_id"]: c.get("profile", {}).get("name", "") for c in value.get("contacts", [])}
                for msg in value.get("messages", []):
                    if msg.get("type") != "text":
                        # Skip non-text messages (image, audio, etc.)
                        continue
                    from_phone = msg.get("from", "")
                    messages.append({
                        "from_phone": from_phone,
                        "name": contacts.get(from_phone, ""),
                        "text": msg.get("text", {}).get("body", "").strip(),
                        "message_id": msg.get("id", ""),
                        "wa_id": from_phone,
                    })
    except Exception as exc:
        logger.exception("Failed to parse WA payload: %s", exc)

    return messages
