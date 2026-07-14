from __future__ import annotations

from dataclasses import dataclass

import httpx

SEARCH_URL = "https://world.openfoodfacts.org/cgi/search.pl"
USER_AGENT = "receipt-nutrition-tracker/0.1 (personal project)"


@dataclass
class OFFProduct:
    barcode: str | None
    name: str
    brand: str | None
    calories_per_100: float
    protein_per_100: float | None
    carbs_per_100: float | None
    fat_per_100: float | None


def search_products(query: str, country: str = "czech-republic", limit: int = 5) -> list[OFFProduct]:
    """Search Open Food Facts by free text, scoped to products sold in the given
    country when available, to bias matches toward Czech supermarket items."""
    params = {
        "search_terms": query,
        "search_simple": 1,
        "action": "process",
        "json": 1,
        "page_size": limit,
        "countries_tags": country,
    }
    response = httpx.get(SEARCH_URL, params=params, headers={"User-Agent": USER_AGENT}, timeout=10)
    response.raise_for_status()
    payload = response.json()

    results: list[OFFProduct] = []
    for item in payload.get("products", []):
        nutriments = item.get("nutriments", {})
        calories = nutriments.get("energy-kcal_100g")
        if calories is None:
            continue
        results.append(
            OFFProduct(
                barcode=item.get("code"),
                name=item.get("product_name") or query,
                brand=item.get("brands"),
                calories_per_100=float(calories),
                protein_per_100=nutriments.get("proteins_100g"),
                carbs_per_100=nutriments.get("carbohydrates_100g"),
                fat_per_100=nutriments.get("fat_100g"),
            )
        )
    return results
