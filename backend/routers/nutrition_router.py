from __future__ import annotations

import datetime as dt

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend import nutrition
from backend.database import get_db
from backend.models import UserProfile
from backend.schemas import DailyBalanceOut

router = APIRouter(prefix="/nutrition", tags=["nutrition"])


@router.get("/daily-balance", response_model=DailyBalanceOut)
def get_daily_balance(
    user_id: int = 1, day: dt.date | None = None, db: Session = Depends(get_db)
) -> nutrition.DailyBalance:
    user = db.get(UserProfile, user_id)
    if user is None:
        raise HTTPException(404, "User profile not found. Create one first.")
    return nutrition.daily_balance(db, user, day)
