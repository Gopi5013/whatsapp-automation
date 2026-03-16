from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.session import get_db
from app.services import bot
from app.services.dispatch import offer_booking_to_nearest_driver
from app.services.whatsapp import extract_incoming_text, send_text

router = APIRouter(prefix="/webhook/whatsapp")


@router.get("")
async def verify_webhook(request: Request):
    """
    WhatsApp webhook verification (Meta):
    - hub.mode=subscribe
    - hub.verify_token=<your token>
    - hub.challenge=<random string>
    """
    qp = request.query_params
    mode = qp.get("hub.mode")
    token = qp.get("hub.verify_token")
    challenge = qp.get("hub.challenge")
    if mode == "subscribe" and token == settings.whatsapp_verify_token and challenge:
        return int(challenge)
    return {"ok": False}


@router.post("")
async def receive_message(payload: dict, db: AsyncSession = Depends(get_db), debug: int | None = None):
    from_phone, text = extract_incoming_text(payload)
    if not from_phone or not text:
        return {"ok": True}

    res = await bot.handle_message(db, from_phone=from_phone, text=text)
    if res.event == "booking_confirmed" and res.created_booking_id is not None:
        driver = await offer_booking_to_nearest_driver(db, res.created_booking_id)
        await db.commit()
        if not debug:
            try:
                await send_text(from_phone, res.reply_text)
            except Exception:
                pass
            if driver:
                try:
                    await send_text(
                        from_phone, f"🚕 Ride request sent to the nearest driver ({driver.name}). Waiting for acceptance."
                    )
                except Exception:
                    pass
            else:
                try:
                    await send_text(from_phone, "⚠️ No drivers available right now. Please try again in a few minutes.")
                except Exception:
                    pass
        return {"ok": True, "reply_text": res.reply_text, "event": res.event, "booking_id": res.created_booking_id}

    await db.commit()
    if not debug:
        try:
            await send_text(from_phone, res.reply_text)
        except Exception:
            pass
    return {"ok": True, "reply_text": res.reply_text, "event": res.event, "booking_id": res.created_booking_id}
