from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.booking import Booking
from app.models.conversation_state import ConversationState
from app.models.customer import Customer
from app.services.fare import quote
from app.services.maps import route_info


MENU_TEXT = "Welcome! Reply with:\n1️⃣ Book Taxi\n2️⃣ Fare Estimate\n3️⃣ Contact Support"


@dataclass(frozen=True)
class BotResult:
    reply_text: str
    event: str | None = None
    created_booking_id: int | None = None


async def _get_or_create_customer(db: AsyncSession, phone: str) -> Customer:
    res = await db.execute(select(Customer).where(Customer.phone == phone))
    cust = res.scalar_one_or_none()
    if cust:
        return cust
    cust = Customer(phone=phone)
    db.add(cust)
    await db.flush()
    return cust


async def _get_state(db: AsyncSession, phone: str) -> ConversationState:
    res = await db.execute(select(ConversationState).where(ConversationState.customer_phone == phone))
    st = res.scalar_one_or_none()
    if st:
        return st
    st = ConversationState(customer_phone=phone, state="idle", data={})
    db.add(st)
    await db.flush()
    return st


def _parse_choice(text: str) -> str | None:
    t = (text or "").strip().lower()
    if t in {"1", "1️⃣", "book", "book taxi"}:
        return "book"
    if t in {"2", "2️⃣", "fare", "fare estimate"}:
        return "fare"
    if t in {"3", "3️⃣", "support", "contact support"}:
        return "support"
    return None


def _parse_time_choice(text: str) -> str | None:
    t = (text or "").strip().lower()
    if t in {"now", "1", "1️⃣"}:
        return "now"
    if t in {"schedule", "scheduled", "2", "2️⃣"}:
        return "schedule"
    return None


async def handle_message(db: AsyncSession, from_phone: str, text: str) -> BotResult:
    cust = await _get_or_create_customer(db, from_phone)
    st = await _get_state(db, from_phone)

    incoming = (text or "").strip()
    if not incoming:
        return BotResult(reply_text=MENU_TEXT)

    if incoming.lower() in {"hi", "hello", "hey", "start", "menu"}:
        st.state = "awaiting_choice"
        st.data = {}
        await db.flush()
        return BotResult(reply_text=MENU_TEXT)

    if st.state in {"idle"}:
        st.state = "awaiting_choice"
        st.data = {}
        await db.flush()
        return BotResult(reply_text=MENU_TEXT)

    if st.state == "awaiting_choice":
        choice = _parse_choice(incoming)
        if choice == "book":
            st.state = "book_pickup"
            st.data = {}
            await db.flush()
            return BotResult(reply_text="📍 Send your *pickup location* (text).")
        if choice == "fare":
            st.state = "fare_pickup"
            st.data = {}
            await db.flush()
            return BotResult(reply_text="📍 For fare estimate, send your *pickup location* (text).")
        if choice == "support":
            st.state = "awaiting_choice"
            await db.flush()
            return BotResult(reply_text="Support: call +91-00000-00000 or reply with *menu*.")
        return BotResult(reply_text="Please reply 1, 2, or 3.\n\n" + MENU_TEXT)

    if st.state in {"book_pickup", "fare_pickup"}:
        st.data["pickup_text"] = incoming
        st.state = "book_drop" if st.state == "book_pickup" else "fare_drop"
        await db.flush()
        return BotResult(reply_text="🏁 Send your *drop location* (text).")

    if st.state in {"book_drop", "fare_drop"}:
        st.data["drop_text"] = incoming
        info = await route_info(st.data["pickup_text"], st.data["drop_text"])
        q = quote(info.distance_km, info.eta_min)
        st.data["distance_km"] = q.distance_km
        st.data["eta_min"] = q.eta_min
        st.data["fare_estimated"] = q.fare
        await db.flush()

        if st.state == "fare_drop":
            st.state = "awaiting_choice"
            await db.flush()
            return BotResult(
                reply_text=(
                    f"Estimated fare: ₹{q.fare:.0f}\n"
                    f"Distance: {q.distance_km:.1f} km, ETA: {q.eta_min:.0f} min\n\n"
                    + MENU_TEXT
                )
            )

        st.state = "book_time_choice"
        await db.flush()
        return BotResult(
            reply_text=(
                f"Estimated fare: ₹{q.fare:.0f} (Distance {q.distance_km:.1f} km, ETA {q.eta_min:.0f} min)\n\n"
                "Pickup time?\n1️⃣ Now\n2️⃣ Schedule"
            )
        )

    if st.state == "book_time_choice":
        choice = _parse_time_choice(incoming)
        if choice == "now":
            pickup_time = datetime.now(timezone.utc) + timedelta(minutes=10)
            return await _finalize_booking(db, cust.id, st, pickup_time)
        if choice == "schedule":
            st.state = "book_time_schedule"
            await db.flush()
            return BotResult(reply_text="Send scheduled pickup time in format `YYYY-MM-DD HH:MM` (24h).")
        return BotResult(reply_text="Reply 1 for Now or 2 for Schedule.")

    if st.state == "book_time_schedule":
        try:
            dt = datetime.strptime(incoming, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
        except Exception:
            return BotResult(reply_text="Invalid format. Send as `YYYY-MM-DD HH:MM` (e.g., 2026-03-16 18:30).")
        return await _finalize_booking(db, cust.id, st, dt)

    if st.state == "book_confirm":
        t = incoming.strip().lower()
        if t in {"yes", "y", "confirm", "1"}:
            booking_id = st.data.get("booking_id")
            st.state = "awaiting_choice"
            st.data = {}
            await db.flush()
            return BotResult(
                reply_text=f"✅ Booking confirmed! Finding the nearest driver... (Booking ID: {booking_id})",
                event="booking_confirmed",
                created_booking_id=booking_id,
            )
        if t in {"no", "n", "cancel", "2"}:
            booking_id = st.data.get("booking_id")
            if booking_id:
                res_b = await db.execute(select(Booking).where(Booking.id == int(booking_id)))
                b = res_b.scalar_one_or_none()
                if b and b.status in {"searching", "pending"}:
                    b.status = "canceled"
            st.state = "awaiting_choice"
            st.data = {}
            await db.flush()
            return BotResult(reply_text="❌ Booking cancelled.\n\n" + MENU_TEXT)
        return BotResult(reply_text="Reply *yes* to confirm or *no* to cancel.")

    st.state = "awaiting_choice"
    st.data = {}
    await db.flush()
    return BotResult(reply_text=MENU_TEXT)


async def _finalize_booking(db: AsyncSession, customer_id: int, st: ConversationState, pickup_time: datetime) -> BotResult:
    b = Booking(
        customer_id=customer_id,
        pickup_text=st.data["pickup_text"],
        drop_text=st.data["drop_text"],
        pickup_time=pickup_time,
        distance_km=st.data.get("distance_km"),
        eta_min=st.data.get("eta_min"),
        fare_estimated=st.data.get("fare_estimated"),
        status="searching",
    )
    db.add(b)
    await db.flush()

    st.state = "book_confirm"
    st.data["booking_id"] = b.id
    await db.flush()

    return BotResult(
        reply_text=(
            "Please confirm:\n"
            f"Pickup: {b.pickup_text}\n"
            f"Drop: {b.drop_text}\n"
            f"Time (UTC): {b.pickup_time.strftime('%Y-%m-%d %H:%M')}\n"
            f"Estimated fare: ₹{(b.fare_estimated or 0):.0f}\n\n"
            "Reply *yes* to confirm or *no* to cancel."
        ),
        created_booking_id=b.id,
    )
