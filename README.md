<div align="center">

# 🧾 Receipt Nutrition Tracker

**Photograph your grocery receipt, and the app knows what is left in your kitchen and how many calories you have had today.**

A personal project built for a year abroad: scan the supermarket receipt, resolve every line
against Open Food Facts, then draw down stock and add up calories and macros as you say what
you have eaten.

![Status](https://img.shields.io/badge/status-MVP%20in%20progress-yellow)
![Stack](https://img.shields.io/badge/stack-FastAPI%20%2B%20mobile%20web-0a7)
![OCR](https://img.shields.io/badge/OCR-Tesseract-blueviolet)
![Nutrition](https://img.shields.io/badge/data-Open%20Food%20Facts-success)
![Licence](https://img.shields.io/badge/licence-MIT-blue)

</div>

---

## 🎯 What it is

Two pieces:

1. **Receipt scanning**: photo → OCR → item lines → fuzzy match against known products, falling
   back to an Open Food Facts lookup when nothing matches locally.
2. **Consumption tracking**: you tell the app what and how much you ate of what you bought, and
   it works out calories and macros from the product's nutritional data.

The feasibility analysis and the scope decisions are written up in
[docs/architecture.md](docs/architecture.md) (in Spanish).

## 🔄 The flow

```mermaid
flowchart LR
    photo["📷 Receipt photo"] --> ocr["🔤 OCR"]
    ocr --> match["🔍 Match against<br/>Open Food Facts"]
    match --> db[("🗄️ SQLite")]
    db -->|"I ate X"| consume["🍽️ Consumption event"]
    consume --> balance["📊 Daily calorie<br/>balance"]
```

## 📁 Layout

```
receipt-nutrition-tracker/
├── backend/
│   ├── main.py                   # FastAPI app (serves both the API and the static web app)
│   ├── models.py                 # Product, Receipt, ReceiptItem, ConsumptionEvent, UserProfile
│   ├── ocr.py                    # Tesseract + receipt line parsing
│   ├── matching.py               # Local fuzzy match with an Open Food Facts fallback
│   ├── openfoodfacts_client.py   # Open Food Facts API client
│   ├── nutrition.py              # Calorie/macro maths and the daily balance
│   └── routers/                  # Endpoints: receipts, consumption, nutrition
├── web/
│   ├── index.html                # Single page: scan / pantry / today's balance
│   ├── style.css                 # Mobile-first, automatic light and dark
│   ├── app.js                    # Plain fetch calls, no frameworks
│   └── manifest.json             # Enables "Add to Home Screen" on a phone
├── config/
│   └── profile.yaml              # Your calorie targets and dietary restrictions
├── docs/
│   ├── architecture.md           # Architecture decisions and Phase 1 scope
│   └── database_schema.md        # Full ER schema
└── data/                         # SQLite DB + receipt photos (never committed)
```

## 🚀 Running it

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Tesseract must be installed system-wide (macOS):
brew install tesseract tesseract-lang   # tesseract-lang brings the Czech model (ces)

uvicorn backend.main:app --reload
```

Open **http://localhost:8000**, from the laptop or from a phone on the same network using the
Mac's IP instead of `localhost`. A single process serves both the API and the page.

📱 **From a phone**: open the URL in Safari or Chrome and use "Add to Home Screen". It behaves
like an installed app, full screen, no browser chrome, and the upload button opens the camera
directly.

Edit `config/profile.yaml` with your own calorie targets before the first run; the backend
seeds the user profile from that file.

## 🧪 Current state (Phase 1 / MVP)

- [x] OCR and receipt line parsing (regex, Czech receipt format)
- [x] Fuzzy matching against Open Food Facts with a local cache
- [x] Consumption logging and stock drawdown
- [x] Daily calorie and macro balance
- [x] Single-page mobile web app (scan / pantry / balance), installable to the home screen
- [ ] Validated against real Czech receipts (Albert, Billa, Lidl, Tesco) — **pending**
- [ ] Weekly shopping recommendations — Phase 2

See [ROADMAP.md](ROADMAP.md) for the detail.

## 🔒 Data and privacy

Nothing personal is committed. Receipt photos and the SQLite database live in `data/`, which is
listed in `.gitignore` and never leaves the machine. `config/profile.yaml` holds nothing but
calorie and macro targets, and is meant to be edited to your own.

## 📝 Licence

[MIT](LICENSE)
