from __future__ import annotations

import datetime as dt
from dataclasses import dataclass

from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.models import ConsumptionEvent, ReceiptItem, UserProfile


@dataclass
class DailyBalance:
    date: dt.date
    calories_consumed: float
    calories_target: float
    calories_remaining: float
    protein_g: float
    carbs_g: float
    fat_g: float


def log_consumption(
    db: Session, receipt_item: ReceiptItem, quantity_consumed: float, note: str | None = None
) -> ConsumptionEvent:
    """Record that `quantity_consumed` units of a receipt item were just eaten,
    deduct it from remaining stock, and compute its calories/macros from the
    matched product's per-100 nutrition values."""
    product = receipt_item.product
    if product is None:
        raise ValueError("Receipt item has no matched product yet; match it first")

    ratio = quantity_consumed / 100.0
    event = ConsumptionEvent(
        receipt_item_id=receipt_item.id,
        quantity_consumed=quantity_consumed,
        calories=product.calories_per_100 * ratio,
        protein_g=(product.protein_per_100 or 0) * ratio,
        carbs_g=(product.carbs_per_100 or 0) * ratio,
        fat_g=(product.fat_per_100 or 0) * ratio,
        note=note,
    )
    receipt_item.quantity_remaining = max(0.0, receipt_item.quantity_remaining - quantity_consumed)

    db.add(event)
    db.flush()
    return event


def daily_balance(db: Session, user: UserProfile, day: dt.date | None = None) -> DailyBalance:
    day = day or dt.date.today()
    start = dt.datetime.combine(day, dt.time.min)
    end = dt.datetime.combine(day, dt.time.max)

    totals = (
        db.query(
            func.coalesce(func.sum(ConsumptionEvent.calories), 0.0),
            func.coalesce(func.sum(ConsumptionEvent.protein_g), 0.0),
            func.coalesce(func.sum(ConsumptionEvent.carbs_g), 0.0),
            func.coalesce(func.sum(ConsumptionEvent.fat_g), 0.0),
        )
        .filter(ConsumptionEvent.consumed_at >= start, ConsumptionEvent.consumed_at <= end)
        .one()
    )
    calories, protein, carbs, fat = totals

    return DailyBalance(
        date=day,
        calories_consumed=calories,
        calories_target=user.daily_calorie_target,
        calories_remaining=user.daily_calorie_target - calories,
        protein_g=protein,
        carbs_g=carbs,
        fat_g=fat,
    )
