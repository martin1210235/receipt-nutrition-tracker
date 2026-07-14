from __future__ import annotations

from dataclasses import dataclass

from rapidfuzz import fuzz, process
from sqlalchemy.orm import Session

from backend import openfoodfacts_client as off
from backend.models import Product

LOCAL_MATCH_THRESHOLD = 75.0


@dataclass
class MatchResult:
    product: Product
    confidence: float
    is_new: bool


def _best_local_match(db: Session, raw_text: str) -> tuple[Product, float] | None:
    products = db.query(Product).all()
    if not products:
        return None

    choices = {p.id: p.name for p in products}
    best = process.extractOne(raw_text, choices, scorer=fuzz.token_sort_ratio)
    if best is None:
        return None

    _, score, product_id = best
    product = next(p for p in products if p.id == product_id)
    return product, score


def match_receipt_line(db: Session, raw_text: str) -> MatchResult | None:
    """Match a noisy receipt line first against products already known locally
    (cheap, no network), falling back to an Open Food Facts lookup that gets
    cached as a new Product for next time."""
    local_match = _best_local_match(db, raw_text)
    if local_match and local_match[1] >= LOCAL_MATCH_THRESHOLD:
        product, score = local_match
        return MatchResult(product=product, confidence=score, is_new=False)

    off_results = off.search_products(raw_text)
    if not off_results:
        return None

    best_off = off_results[0]
    product = Product(
        barcode=best_off.barcode,
        name=best_off.name,
        brand=best_off.brand,
        source="openfoodfacts",
        calories_per_100=best_off.calories_per_100,
        protein_per_100=best_off.protein_per_100,
        carbs_per_100=best_off.carbs_per_100,
        fat_per_100=best_off.fat_per_100,
    )
    db.add(product)
    db.flush()

    score = fuzz.token_sort_ratio(raw_text, best_off.name)
    return MatchResult(product=product, confidence=score, is_new=True)
