from __future__ import annotations

import datetime as dt

from pydantic import BaseModel, ConfigDict


class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    brand: str | None
    calories_per_100: float
    protein_per_100: float | None
    carbs_per_100: float | None
    fat_per_100: float | None


class ReceiptItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    raw_text: str
    quantity_bought: float
    quantity_remaining: float
    unit: str
    match_confidence: float | None
    product: ProductOut | None


class ReceiptOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    store_name: str | None
    purchase_date: dt.date
    items: list[ReceiptItemOut]


class ConsumptionIn(BaseModel):
    receipt_item_id: int
    quantity_consumed: float
    note: str | None = None


class ConsumptionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    receipt_item_id: int
    quantity_consumed: float
    calories: float
    protein_g: float | None
    carbs_g: float | None
    fat_g: float | None
    consumed_at: dt.datetime


class DailyBalanceOut(BaseModel):
    date: dt.date
    calories_consumed: float
    calories_target: float
    calories_remaining: float
    protein_g: float
    carbs_g: float
    fat_g: float
