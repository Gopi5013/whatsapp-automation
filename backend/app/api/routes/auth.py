from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token, verify_password
from app.db.session import get_db
from app.models.admin_user import AdminUser
from app.models.driver import Driver
from app.schemas.auth import LoginIn, TokenOut

router = APIRouter()


@router.post("/driver/login", response_model=TokenOut)
async def driver_login(data: LoginIn, db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Driver).where(Driver.phone == data.phone))
    driver = res.scalar_one_or_none()
    if not driver or not verify_password(data.password, driver.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_access_token(subject=str(driver.id), role="driver")
    return TokenOut(access_token=token)


@router.post("/admin/login", response_model=TokenOut)
async def admin_login(data: LoginIn, db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(AdminUser).where(AdminUser.phone == data.phone))
    admin = res.scalar_one_or_none()
    if not admin or not verify_password(data.password, admin.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_access_token(subject=str(admin.id), role="admin")
    return TokenOut(access_token=token)
