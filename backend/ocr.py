from __future__ import annotations

import re
from dataclasses import dataclass
from io import BytesIO

import pytesseract
from PIL import Image, ImageOps

# Czech supermarket receipts (Albert, Billa, Lidl, Tesco) generally print one
# item per line as "NAME  QTY x PRICE  TOTAL" or "NAME  TOTAL", with decimals
# using a comma. This regex is deliberately loose; real tickets are messy and
# matching.py is expected to fuzzy-match the extracted name regardless of noise.
_LINE_PATTERN = re.compile(
    r"^(?P<name>.+?)\s+"
    r"(?:(?P<qty>\d+[.,]?\d*)\s*[xX]\s*(?P<unit_price>\d+[.,]\d{2})\s+)?"
    r"(?P<total>\d+[.,]\d{2})\s*(?:CZK|Kč|Kc)?$"
)

_SKIP_KEYWORDS = (
    "DPH", "CELKEM", "SUMA", "HOTOVOST", "KARTA", "ZAOKROUHLENÍ",
    "ÚČTENKA", "PRODEJNA", "IČO", "DIČ", "PANE", "DĚKUJEME",
)


@dataclass
class ParsedLine:
    raw_text: str
    quantity: float
    unit_price: float | None
    total_price: float


def preprocess_image(image_bytes: bytes) -> Image.Image:
    image = Image.open(BytesIO(image_bytes))
    image = ImageOps.exif_transpose(image)
    image = image.convert("L")
    return ImageOps.autocontrast(image)


def run_ocr(image_bytes: bytes, lang: str = "ces+eng") -> str:
    image = preprocess_image(image_bytes)
    return pytesseract.image_to_string(image, lang=lang)


def _to_float(value: str) -> float:
    return float(value.replace(",", "."))


def parse_receipt_text(raw_text: str) -> list[ParsedLine]:
    lines: list[ParsedLine] = []
    for line in raw_text.splitlines():
        line = line.strip()
        if not line or len(line) < 3:
            continue
        if any(keyword in line.upper() for keyword in _SKIP_KEYWORDS):
            continue

        match = _LINE_PATTERN.match(line)
        if not match:
            continue

        name = match.group("name").strip()
        qty_raw = match.group("qty")
        unit_price_raw = match.group("unit_price")
        total = _to_float(match.group("total"))

        quantity = _to_float(qty_raw) if qty_raw else 1.0
        unit_price = _to_float(unit_price_raw) if unit_price_raw else total

        lines.append(
            ParsedLine(
                raw_text=name,
                quantity=quantity,
                unit_price=unit_price,
                total_price=total,
            )
        )
    return lines
