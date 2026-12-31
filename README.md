<div align="center">

<img src="docs/assets/hero.svg" alt="Receipt Nutrition Tracker: photograph a receipt, track your pantry and your daily calories" width="100%">

<br>

![Status](https://img.shields.io/badge/status-MVP%20in%20progress-f59e0b)
![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-REST%20API-009688?logo=fastapi&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-ORM-D71F00?logo=sqlalchemy&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-database-003B57?logo=sqlite&logoColor=white)
![Tesseract](https://img.shields.io/badge/OCR-Tesseract-5A4FCF)
![Open Food Facts](https://img.shields.io/badge/data-Open%20Food%20Facts-85BB2F)
![pytest](https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-blue)

</div>

---

## Overview

Counting calories by hand means looking up every product and typing every meal. Most of that information is already on the **supermarket receipt**: what you bought, how much and where. This project starts from that receipt.

You take a photo of it. The backend reads it with **OCR**, splits it into item lines, and links each line to a real product with its nutrition facts, first from the products it already knows and, if nothing is close enough, from the public **Open Food Facts** database. From then on the app keeps a small **pantry**: what you bought and how much of it is left. When you say "I ate 150 g of this", it takes that amount out of the stock and adds the calories, protein, carbs and fat to **today's balance**, compared with your own targets.

I built it during a year abroad in Prague, so the first parser is tuned for **Czech receipts** (Albert, Billa, Lidl, Tesco). It is a full small stack: a **REST API in FastAPI**, a **relational database** designed for the problem, an **external data source with a local cache**, and a **mobile web app** you can install on the home screen of a phone.

## How it works

<p align="center">
  <img src="docs/assets/flow.svg" alt="Scan a receipt, log what you eat, see the daily balance" width="100%">
</p>

| Step | What happens | Where |
|---|---|---|
| **Read** | The photo is rotated from its EXIF data, turned to grayscale and auto-contrasted, then read by Tesseract with the Czech and English models | `backend/ocr.py` |
| **Parse** | A regular expression pulls out the name, quantity, unit price and total of each line. Totals, VAT, payment and rounding lines are skipped | `backend/ocr.py` |
| **Match** | Each line is compared with known products using fuzzy matching. A score of 75 or more is a match | `backend/matching.py` |
| **Look up** | Below 75, the line is searched in Open Food Facts and the result is saved as a local product, so the next receipt does not need the network | `backend/openfoodfacts_client.py` |
| **Consume** | A meal takes its amount out of `quantity_remaining` and stores the calories and macros it adds | `backend/nutrition.py` |
| **Balance** | The day's meals are added up and compared with the targets in the user profile | `backend/nutrition.py` |

### Parsing a receipt

The OCR returns plain text. The parser turns each item line into a structured row and drops everything that is not a product:

<p align="center">
  <img src="docs/assets/parsing.svg" alt="Czech receipt lines parsed into name, quantity, unit price and total, with total, VAT and cash lines skipped" width="100%">
</p>

## Data model

Five tables in SQLite, mapped with the SQLAlchemy ORM. The key idea is to keep **what was bought** (the receipt), **what it is** (the product) and **what was eaten** (the meal) apart, and link them with foreign keys.

<p align="center">
  <img src="docs/assets/schema.svg" alt="Entity relationship diagram: Receipt, ReceiptItem, Product, ConsumptionEvent, UserProfile" width="100%">
</p>

| Decision | Why |
|---|---|
| `ReceiptItem` sits between `Receipt` and `Product` | One receipt has many lines and one product appears on many receipts: a classic many-to-many split into two one-to-many relations |
| Stock is a column on the item (`quantity_remaining`) | The pantry is just the items with stock left, with no separate table to keep in sync |
| Nutrition is stored per 100 g or ml | That is the unit Open Food Facts uses, so data from different sources can be mixed without converting |
| Each meal stores its own calories and macros | The history stays correct even if a product's data is fixed later |
| `raw_text` and `match_confidence` are kept | Low-confidence matches can be reviewed and corrected by hand |

The full schema with every column is in [docs/database_schema.md](docs/database_schema.md).

## API

FastAPI serves the API and the web app from one process, with interactive docs at `/docs`.

| Method | Endpoint | What it does |
|---|---|---|
| `POST` | `/receipts/scan` | Upload a receipt photo: OCR, parse, match and save it |
| `GET` | `/receipts` | List every scanned receipt with its items |
| `GET` | `/receipts/{receipt_id}` | One receipt with its items and match scores |
| `GET` | `/receipts/items/pantry` | Everything bought that still has stock left |
| `POST` | `/consumption` | Log a meal from a pantry item and draw down its stock |
| `GET` | `/nutrition/daily-balance` | Today's calories and macros against the targets |

Request and response bodies are validated with Pydantic schemas (`backend/schemas.py`).

## Web app

A single page with three views (scan, pantry and today's balance), written in plain HTML, CSS and JavaScript with no framework. It is mobile first, follows the phone's light or dark mode, and has a web manifest, so on a phone it can be added to the home screen and opened full screen like an installed app. The upload button opens the camera directly.

## Tech stack

| Layer | Choice | Why |
|---|---|---|
| API | FastAPI + Pydantic | Typed endpoints, validation and docs for free |
| Database | SQLite + SQLAlchemy | One file, zero setup; the ORM keeps the door open to PostgreSQL |
| OCR | Tesseract (`ces+eng`) + Pillow | Runs offline and has a Czech model |
| Matching | rapidfuzz (`token_sort_ratio`) | Tolerant to OCR typos and to words in a different order |
| Product data | Open Food Facts API (httpx) | Free, open and covers European products |
| Frontend | Plain HTML, CSS and JavaScript | Nothing to build, works on any phone |
| Tests | pytest | Parser tests for item lines, quantities and skipped lines |

## Project status

The MVP flow works end to end. What is left is mostly tuning with real data.

- [x] Data model and database schema
- [x] OCR and line parsing for the Czech receipt format
- [x] Local fuzzy matching with an Open Food Facts fallback and cache
- [x] REST API: scan, pantry, consumption and daily balance
- [x] Mobile web app, installable on a phone
- [x] Parser tests
- [ ] Validate the OCR on 5 to 10 real receipts and adjust the line pattern
- [ ] Tune the match threshold (75) with real cases
- [ ] Manual editing for unmatched items (store brands that Open Food Facts does not cover)
- [ ] Weekly history and simple, rule-based shopping suggestions

Details in [ROADMAP.md](ROADMAP.md). Architecture decisions and scope (in Spanish): [docs/architecture.md](docs/architecture.md).

## Project structure

```text
receipt-nutrition-tracker/
├── backend/
│   ├── main.py                   FastAPI app: API and static web app
│   ├── database.py               SQLite engine and sessions
│   ├── models.py                 Product, Receipt, ReceiptItem, ConsumptionEvent, UserProfile
│   ├── schemas.py                Pydantic request and response models
│   ├── ocr.py                    image preprocessing, Tesseract, line parsing
│   ├── matching.py               local fuzzy match with Open Food Facts fallback
│   ├── openfoodfacts_client.py   Open Food Facts API client
│   ├── nutrition.py              stock drawdown, macros and daily balance
│   └── routers/                  receipts, consumption, nutrition
├── web/                          single-page mobile app and web manifest
├── config/profile.yaml           calorie and macro targets
├── docs/
│   ├── assets/                   diagrams used in this README
│   ├── architecture.md           architecture decisions and scope
│   └── database_schema.md        full ER schema
├── tests/test_ocr.py             parser tests
└── data/          (local only)   SQLite database and receipt photos
```

## Data and privacy

Nothing personal is committed. Receipt photos and the database live in `data/`, which is in `.gitignore` and never leaves the machine. `config/profile.yaml` only holds calorie and macro targets, meant to be edited to your own.

## License

[MIT](LICENSE)
