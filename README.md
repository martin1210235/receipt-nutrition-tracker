<div align="center">

# 🧾 Receipt Nutrition Tracker

**Foto al ticket de la compra, y la app sabe qué te queda por comer y cuántas calorías llevas hoy.**

Proyecto personal para preparar el Erasmus: escanea el ticket del súper, identifica cada
producto contra Open Food Facts, y va restando existencias y sumando calorías/macros conforme
dices lo que te vas comiendo.

![Estado](https://img.shields.io/badge/estado-MVP%20en%20desarrollo-yellow)
![Stack](https://img.shields.io/badge/stack-FastAPI%20%2B%20web%20m%C3%B3vil-0a7)
![OCR](https://img.shields.io/badge/OCR-Tesseract-blueviolet)
![Nutrición](https://img.shields.io/badge/datos-Open%20Food%20Facts-success)
![Licencia](https://img.shields.io/badge/licencia-MIT-blue)

</div>

---

## 🎯 Qué es

Un sistema de dos piezas:

1. **Escaneo de tickets**: foto → OCR → líneas de artículos → fuzzy match contra productos
   conocidos (o búsqueda en Open Food Facts si no hay match).
2. **Seguimiento de consumo**: le dices a la app qué y cuánto te has comido de lo que compraste,
   y calcula calorías/macros automáticamente a partir de los datos nutricionales del producto.

Ver el análisis de viabilidad y las decisiones de scope en
[docs/architecture.md](docs/architecture.md).

## 🔄 El flujo

```mermaid
flowchart LR
    photo["📷 Foto del ticket"] --> ocr["🔤 OCR"]
    ocr --> match["🔍 Match con<br/>Open Food Facts"]
    match --> db[("🗄️ SQLite")]
    db -->|"me comí X"| consume["🍽️ Registro de consumo"]
    consume --> balance["📊 Balance diario<br/>de calorías"]
```

## 📁 Estructura

```
receipt-nutrition-tracker/
├── backend/
│   ├── main.py                 # FastAPI app (sirve tanto la API como la web estática)
│   ├── models.py                # Product, Receipt, ReceiptItem, ConsumptionEvent, UserProfile
│   ├── ocr.py                    # Tesseract + parsing de líneas de ticket
│   ├── matching.py               # Fuzzy match local + fallback a Open Food Facts
│   ├── openfoodfacts_client.py   # Cliente de la API de Open Food Facts
│   ├── nutrition.py              # Cálculo de calorías/macros y balance diario
│   └── routers/                  # Endpoints: receipts, consumption, nutrition
├── web/
│   ├── index.html                 # Página única: escanear / despensa / balance de hoy
│   ├── style.css                  # Diseño mobile-first, claro/oscuro automático
│   ├── app.js                     # Llamadas a la API (fetch), sin frameworks
│   └── manifest.json              # Permite "Añadir a pantalla de inicio" en el móvil
├── config/
│   └── profile.yaml               # Tus objetivos calóricos y restricciones
├── docs/
│   ├── architecture.md            # Decisiones de arquitectura y scope de la Fase 1
│   └── database_schema.md         # Esquema ER completo
└── data/                          # DB SQLite + fotos de tickets (NO se sube a git)
```

## 🚀 Cómo usarlo

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Tesseract debe estar instalado en el sistema (macOS):
brew install tesseract tesseract-lang   # tesseract-lang añade el paquete de checo (ces)

uvicorn backend.main:app --reload
```

Abre **http://localhost:8000** en el navegador (del portátil o del móvil, si están en la misma
red usando la IP del Mac en vez de `localhost`). Un único proceso sirve la API y la página.

📱 **Desde el móvil**: abre la URL en Safari/Chrome y usa "Añadir a pantalla de inicio" — queda
como un icono más, a pantalla completa, sin barra de navegador. El botón de subir foto abre
directamente la cámara del teléfono.

Edita `config/profile.yaml` con tus objetivos calóricos antes del primer arranque; el backend
siembra tu perfil de usuario a partir de ese fichero.

## 🧪 Estado actual (Fase 1 / MVP)

- [x] OCR + parsing de líneas de ticket (regex, formato checo)
- [x] Fuzzy matching contra Open Food Facts con caché local
- [x] Registro de consumo y descuento de existencias
- [x] Balance diario de calorías y macros
- [x] Web móvil de una sola página (escanear / despensa / balance), instalable en pantalla de inicio
- [ ] Validado con tickets reales checos (Albert/Billa/Lidl/Tesco) — **pendiente**
- [ ] Recomendaciones de compra semanales — Fase 2

Ver [ROADMAP.md](ROADMAP.md) para el detalle.

## 🔒 Privacidad

- Repo pensado como privado: contiene tus objetivos nutricionales personales en
  `config/profile.yaml`.
- Las fotos de tickets y la base de datos SQLite viven en `data/`, que está en `.gitignore` y
  nunca se sube al repositorio.

## 📝 Licencia

[MIT](LICENSE)
