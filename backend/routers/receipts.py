from __future__ import annotations

import datetime as dt
import shutil
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from backend import matching, ocr
from backend.database import get_db
from backend.models import Receipt, ReceiptItem
from backend.schemas import ReceiptOut

router = APIRouter(prefix="/receipts", tags=["receipts"])

RECEIPTS_DIR = Path(__file__).resolve().parent.parent.parent / "data" / "receipts"
RECEIPTS_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/scan", response_model=ReceiptOut)
async def scan_receipt(
    file: UploadFile = File(...),
    store_name: str | None = None,
    db: Session = Depends(get_db),
) -> Receipt:
    """Take a receipt photo, OCR it, parse line items, and try to match each
    one against a known product so calories can be tracked later."""
    if file.content_type is None or not file.content_type.startswith("image/"):
        raise HTTPException(400, "File must be an image")

    image_bytes = await file.read()

    image_path = RECEIPTS_DIR / f"{uuid.uuid4().hex}_{file.filename}"
    image_path.write_bytes(image_bytes)

    raw_text = ocr.run_ocr(image_bytes)
    parsed_lines = ocr.parse_receipt_text(raw_text)

    receipt = Receipt(
        store_name=store_name,
        purchase_date=dt.date.today(),
        image_path=str(image_path),
        raw_ocr_text=raw_text,
    )
    db.add(receipt)
    db.flush()

    for line in parsed_lines:
        item = ReceiptItem(
            receipt_id=receipt.id,
            raw_text=line.raw_text,
            unit_price=line.unit_price,
            quantity_bought=line.quantity,
            quantity_remaining=line.quantity,
        )
        match = matching.match_receipt_line(db, line.raw_text)
        if match:
            item.product_id = match.product.id
            item.match_confidence = match.confidence
        db.add(item)

    db.commit()
    db.refresh(receipt)
    return receipt


@router.get("/{receipt_id}", response_model=ReceiptOut)
def get_receipt(receipt_id: int, db: Session = Depends(get_db)) -> Receipt:
    receipt = db.get(Receipt, receipt_id)
    if receipt is None:
        raise HTTPException(404, "Receipt not found")
    return receipt


@router.get("", response_model=list[ReceiptOut])
def list_receipts(db: Session = Depends(get_db)) -> list[Receipt]:
    return db.query(Receipt).order_by(Receipt.created_at.desc()).all()


@router.get("/items/pantry", response_model=list[ReceiptOut])
def pantry(db: Session = Depends(get_db)) -> list[Receipt]:
    """Receipts that still have unconsumed items, i.e. what's left in the fridge."""
    receipts = (
        db.query(Receipt)
        .join(ReceiptItem)
        .filter(ReceiptItem.quantity_remaining > 0)
        .distinct()
        .all()
    )
    return receipts
