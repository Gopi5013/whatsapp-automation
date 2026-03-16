from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import settings
from app.db.init_db import init_db
from app.db.session import SessionLocal, engine
from app.core.security import hash_password
from app.models.admin_user import AdminUser
from sqlalchemy import select

app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)


@app.get("/health")
async def health():
    return {"ok": True}


@app.on_event("startup")
async def _startup():
    if settings.env == "dev":
        await init_db(engine)
        if settings.admin_seed_phone and settings.admin_seed_password:
            async with SessionLocal() as db:
                res = await db.execute(select(AdminUser).where(AdminUser.phone == settings.admin_seed_phone))
                if not res.scalar_one_or_none():
                    db.add(
                        AdminUser(
                            phone=settings.admin_seed_phone,
                            password_hash=hash_password(settings.admin_seed_password),
                            name="Dev Admin",
                        )
                    )
                    await db.commit()
