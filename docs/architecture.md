# Arquitectura — Fase 1 (MVP)

## Decisión de scope

El objetivo original (app móvil nativa + catálogo completo de supermercados de Praga +
recomendaciones semanales por IA) se ha recortado deliberadamente para un MVP validable en
semanas por una sola persona:

- **App móvil nativa → web app servida por el propio backend** (FastAPI sirviendo HTML/CSS/JS
  estático en `web/`, sin build ni frameworks). Un teléfono sube la foto igual desde el
  navegador (botón que abre la cámara vía `<input type="file" capture="environment">`), y con
  "Añadir a pantalla de inicio" se comporta como una app instalada. Evita el coste de mantener
  Swift/Kotlin o React Native para validar la idea, y evita también levantar un segundo proceso
  (Streamlit, usado en la primera iteración, quedó descartado al no aportar nada que un HTML
  servido por el mismo FastAPI no resolviera mejor en móvil).
- **Catálogo completo de supermercados de Praga → base propia incremental**, sembrada por
  búsqueda en Open Food Facts en el momento del escaneo, cacheada localmente. No existe una API
  pública de catálogos de Albert/Billa/Lidl/Tesco Chequia; construir y mantener ese dataset a
  mano no es viable para un proyecto personal.
- **Recomendaciones semanales por IA → pospuesto a Fase 2**, una vez haya suficiente histórico
  de consumo real para que las reglas tengan sentido.

## Flujo end-to-end

```mermaid
flowchart LR
    photo["📷 Foto del ticket"] --> ocr["🔤 OCR<br/>(Tesseract, ces+eng)"]
    ocr --> parser["✂️ Parser de líneas<br/>(regex por línea)"]
    parser --> matcher["🔍 Fuzzy match<br/>(rapidfuzz)"]
    matcher -->|match local| db[("🗄️ SQLite<br/>products")]
    matcher -->|sin match| off["🌐 Open Food Facts API"]
    off --> db
    db --> item["📦 ReceiptItem<br/>(cantidad restante)"]
    item -->|"me comí X"| consume["🍽️ ConsumptionEvent"]
    consume --> balance["📊 Balance diario<br/>(kcal + macros)"]
```

## Componentes

| Componente | Rol |
|------------|-----|
| `backend/ocr.py` | Preprocesa la imagen (escala de grises, autocontraste) y extrae texto con Tesseract; parsea líneas tipo ticket checo (`NOMBRE  QTYxPRECIO  TOTAL`) |
| `backend/openfoodfacts_client.py` | Busca productos por texto libre en Open Food Facts, filtrado por país |
| `backend/matching.py` | Fuzzy-matching (rapidfuzz) contra productos ya cacheados localmente; si no hay match suficiente, consulta Open Food Facts y cachea el resultado como `Product` nuevo |
| `backend/nutrition.py` | Calcula calorías/macros de cada consumo a partir de los valores por 100g del producto; agrega el balance diario |
| `backend/main.py` + `routers/` | API REST (FastAPI) que expone escaneo de tickets, registro de consumo y balance diario, y monta `web/` como estático (una sola URL, un solo proceso) |
| `web/index.html` + `app.js` + `style.css` | UI de una sola página: subir ticket con botón grande (abre cámara en móvil), ver despensa, marcar consumo, ver balance de hoy; mobile-first, sin frameworks ni build |

## Por qué SQLite y no Postgres

Un solo usuario, un solo dispositivo, cero necesidad de concurrencia. SQLite evita levantar un
servicio de base de datos aparte; migrar a Postgres es trivial cambiando `DATABASE_URL` en
`backend/database.py` si el proyecto crece (por ejemplo, a multiusuario).

## Riesgos conocidos

1. **Calidad del OCR en tickets checos reales.** El regex de `ocr.py` es una primera
   aproximación; hay que validarlo y ajustarlo con tickets reales de Albert/Billa/Lidl/Tesco.
2. **Cobertura de Open Food Facts para productos checos.** Es buena para marcas
   internacionales, más floja para marca blanca local; se espera crear muchos productos
   "manuales" al principio.
3. **Precisión del fuzzy matching.** El umbral (`LOCAL_MATCH_THRESHOLD = 75`) es un punto de
   partida; requiere calibración con datos reales para evitar falsos positivos (ej. confundir
   dos yogures de sabores distintos).

## Fase 2 (futuro, no implementado)

- Recomendaciones semanales de compra basadas en histórico de consumo + objetivos del perfil.
- App móvil nativa si el uso diario lo justifica.
- Notificaciones/recordatorios de productos a punto de caducar.
