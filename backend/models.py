from __future__ import annotations

import datetime as dt

from sqlalchemy import Float, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.database import Base


class UserProfile(Base):
    __tablename__ = "user_profile"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    daily_calorie_target: Mapped[float] = mapped_column(Float)
    daily_protein_target_g: Mapped[float | None] = mapped_column(Float, nullable=True)
    daily_carbs_target_g: Mapped[float | None] = mapped_column(Float, nullable=True)
    daily_fat_target_g: Mapped[float | None] = mapped_column(Float, nullable=True)
    dietary_restrictions: Mapped[str | None] = mapped_column(Text, nullable=True)
    dislikes: Mapped[str | None] = mapped_column(Text, nullable=True)


class Product(Base):
    """Canonical product with nutrition per 100g/100ml, cached from Open Food Facts
    or entered manually when no match exists."""

    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    barcode: Mapped[str | None] = mapped_column(String(32), nullable=True, index=True)
    name: Mapped[str] = mapped_column(String(255), index=True)
    brand: Mapped[str | None] = mapped_column(String(255), nullable=True)
    source: Mapped[str] = mapped_column(String(32), default="manual")
    unit_type: Mapped[str] = mapped_column(String(16), default="g")
    default_serving_size: Mapped[float] = mapped_column(Float, default=100.0)
    calories_per_100: Mapped[float] = mapped_column(Float)
    protein_per_100: Mapped[float | None] = mapped_column(Float, nullable=True)
    carbs_per_100: Mapped[float | None] = mapped_column(Float, nullable=True)
    fat_per_100: Mapped[float | None] = mapped_column(Float, nullable=True)

    receipt_items: Mapped[list["ReceiptItem"]] = relationship(back_populates="product")


class Receipt(Base):
    __tablename__ = "receipts"

    id: Mapped[int] = mapped_column(primary_key=True)
    store_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    purchase_date: Mapped[dt.date] = mapped_column(default=dt.date.today)
    image_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    raw_ocr_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[dt.datetime] = mapped_column(default=dt.datetime.utcnow)

    items: Mapped[list["ReceiptItem"]] = relationship(
        back_populates="receipt", cascade="all, delete-orphan"
    )


class ReceiptItem(Base):
    """One line parsed from a receipt. Tracks total quantity bought and how much
    is left to consume, so calories can be deducted as the user eats."""

    __tablename__ = "receipt_items"

    id: Mapped[int] = mapped_column(primary_key=True)
    receipt_id: Mapped[int] = mapped_column(ForeignKey("receipts.id"))
    product_id: Mapped[int | None] = mapped_column(ForeignKey("products.id"), nullable=True)

    raw_text: Mapped[str] = mapped_column(String(255))
    unit_price: Mapped[float | None] = mapped_column(Float, nullable=True)
    quantity_bought: Mapped[float] = mapped_column(Float, default=1.0)
    unit: Mapped[str] = mapped_column(String(16), default="unit")
    quantity_remaining: Mapped[float] = mapped_column(Float, default=1.0)
    match_confidence: Mapped[float | None] = mapped_column(Float, nullable=True)

    receipt: Mapped["Receipt"] = relationship(back_populates="items")
    product: Mapped["Product | None"] = relationship(back_populates="receipt_items")
    consumption_events: Mapped[list["ConsumptionEvent"]] = relationship(
        back_populates="receipt_item", cascade="all, delete-orphan"
    )


class ConsumptionEvent(Base):
    """A single 'I just ate/drank this much' log entry, used to deduct stock
    and accumulate daily calories/macros."""

    __tablename__ = "consumption_events"

    id: Mapped[int] = mapped_column(primary_key=True)
    receipt_item_id: Mapped[int] = mapped_column(ForeignKey("receipt_items.id"))
    quantity_consumed: Mapped[float] = mapped_column(Float)
    calories: Mapped[float] = mapped_column(Float)
    protein_g: Mapped[float | None] = mapped_column(Float, nullable=True)
    carbs_g: Mapped[float | None] = mapped_column(Float, nullable=True)
    fat_g: Mapped[float | None] = mapped_column(Float, nullable=True)
    note: Mapped[str | None] = mapped_column(String(255), nullable=True)
    consumed_at: Mapped[dt.datetime] = mapped_column(default=dt.datetime.utcnow)

    receipt_item: Mapped["ReceiptItem"] = relationship(back_populates="consumption_events")
