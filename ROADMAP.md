# Roadmap

## Fase 1 — MVP (en curso)

- [x] Modelos de datos (producto, ticket, item, consumo, perfil)
- [x] OCR + parser de líneas de ticket checo
- [x] Matching local + Open Food Facts con caché
- [x] API REST (escaneo, consumo, balance diario)
- [x] UI mínima en Streamlit
- [ ] **Validar el OCR con 5-10 tickets reales** de Albert, Billa, Lidl y Tesco Praga, y ajustar
      el regex de `backend/ocr.py` según los formatos reales encontrados
- [ ] Calibrar `LOCAL_MATCH_THRESHOLD` en `backend/matching.py` con casos reales
- [ ] Añadir edición manual de un `ReceiptItem` sin match (crear producto a mano con sus
      macros, para productos de marca blanca checa que Open Food Facts no cubre)

## Fase 2 — Recomendaciones

- [ ] Histórico de consumo por semana
- [ ] Reglas simples de recomendación de compra según objetivos calóricos/macros y lo que ya
      se ha comprado esa semana (sin ML, basado en reglas)
- [ ] Lista de la compra sugerida exportable

## Fase 3 — Si el uso diario lo justifica

- [ ] App móvil nativa (React Native/Flutter) en vez de la web app de Streamlit
- [ ] Notificaciones de productos a punto de caducar
- [ ] Multiusuario (si se comparte con compañeros de piso)
