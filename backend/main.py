from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

import yaml
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from backend.database import SessionLocal, init_db
from backend.models import UserProfile
from backend.routers import consumption, nutrition_router, receipts

CONFIG_PATH = Path(__file__).resolve().parent.parent / "config" / "profile.yaml"
WEB_DIR = Path(__file__).resolve().parent.parent / "web"


def _seed_user_profile() -> None:
    with SessionLocal() as db:
        if db.get(UserProfile, 1) is not None:
            return
        with open(CONFIG_PATH, encoding="utf-8") as f:
            profile = yaml.safe_load(f)
        db.add(
            UserProfile(
                id=1,
                name=profile["name"],
                daily_calorie_target=profile["daily_calorie_target"],
                daily_protein_target_g=profile.get("daily_protein_target_g"),
                daily_carbs_target_g=profile.get("daily_carbs_target_g"),
                daily_fat_target_g=profile.get("daily_fat_target_g"),
                dietary_restrictions=", ".join(profile.get("dietary_restrictions", [])) or None,
                dislikes=", ".join(profile.get("dislikes", [])) or None,
            )
        )
        db.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    _seed_user_profile()
    yield


app = FastAPI(title="Receipt Nutrition Tracker", lifespan=lifespan)

app.include_router(receipts.router)
app.include_router(consumption.router)
app.include_router(nutrition_router.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


# Mounted last so it only catches paths not already handled by the routers above.
app.mount("/", StaticFiles(directory=WEB_DIR, html=True), name="web")
