from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend import nutrition
from backend.database import get_db
from backend.models import ReceiptItem
from backend.schemas import ConsumptionIn, ConsumptionOut

router = APIRouter(prefix="/consumption", tags=["consumption"])


@router.post("", response_model=ConsumptionOut)
def log_consumption(payload: ConsumptionIn, db: Session = Depends(get_db)) -> ConsumptionOut:
    item = db.get(ReceiptItem, payload.receipt_item_id)
    if item is None:
        raise HTTPException(404, "Receipt item not found")
    if item.product is None:
        raise HTTPException(409, "This item has no matched product yet, cannot compute calories")

    event = nutrition.log_consumption(db, item, payload.quantity_consumed, payload.note)
    db.commit()
    db.refresh(event)
    return event
