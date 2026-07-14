from __future__ import annotations

import httpx
import streamlit as st

API_URL = "http://localhost:8000"

st.set_page_config(page_title="Receipt Nutrition Tracker", page_icon="🧾")
st.title("🧾 Receipt Nutrition Tracker")

tab_scan, tab_pantry, tab_balance = st.tabs(["Escanear ticket", "Mi despensa", "Balance diario"])

with tab_scan:
    st.subheader("Sube la foto de un ticket")
    store_name = st.text_input("Supermercado (opcional)", placeholder="Albert, Billa, Lidl...")
    uploaded = st.file_uploader("Foto del ticket", type=["png", "jpg", "jpeg"])

    if uploaded and st.button("Procesar ticket"):
        with st.spinner("Leyendo ticket con OCR y buscando productos..."):
            files = {"file": (uploaded.name, uploaded.getvalue(), uploaded.type)}
            params = {"store_name": store_name} if store_name else {}
            response = httpx.post(f"{API_URL}/receipts/scan", files=files, params=params, timeout=60)

        if response.status_code == 200:
            receipt = response.json()
            st.success(f"Ticket procesado: {len(receipt['items'])} artículos detectados")
            for item in receipt["items"]:
                product = item["product"]
                label = product["name"] if product else f"{item['raw_text']} (sin identificar)"
                st.write(f"- **{label}** — cantidad: {item['quantity_bought']}")
        else:
            st.error(f"Error: {response.text}")

with tab_pantry:
    st.subheader("Lo que te queda por consumir")
    if st.button("Actualizar despensa"):
        response = httpx.get(f"{API_URL}/receipts/items/pantry", timeout=30)
        for receipt in response.json():
            st.markdown(f"**{receipt['store_name'] or 'Ticket'} — {receipt['purchase_date']}**")
            for item in receipt["items"]:
                if item["quantity_remaining"] <= 0:
                    continue
                product = item["product"]
                label = product["name"] if product else item["raw_text"]
                col1, col2, col3 = st.columns([3, 1, 1])
                col1.write(f"{label} (quedan {item['quantity_remaining']})")
                qty = col2.number_input(
                    "Cantidad", min_value=0.0, value=1.0, key=f"qty_{item['id']}", label_visibility="collapsed"
                )
                if col3.button("Consumir", key=f"consume_{item['id']}"):
                    httpx.post(
                        f"{API_URL}/consumption",
                        json={"receipt_item_id": item["id"], "quantity_consumed": qty},
                        timeout=30,
                    )
                    st.rerun()

with tab_balance:
    st.subheader("Balance calórico de hoy")
    response = httpx.get(f"{API_URL}/nutrition/daily-balance", timeout=30)
    if response.status_code == 200:
        balance = response.json()
        col1, col2, col3 = st.columns(3)
        col1.metric("Consumidas", f"{balance['calories_consumed']:.0f} kcal")
        col2.metric("Objetivo", f"{balance['calories_target']:.0f} kcal")
        col3.metric("Restantes", f"{balance['calories_remaining']:.0f} kcal")
        st.progress(min(1.0, balance["calories_consumed"] / balance["calories_target"]))
        st.write(
            f"Proteína: {balance['protein_g']:.0f} g · "
            f"Carbohidratos: {balance['carbs_g']:.0f} g · "
            f"Grasas: {balance['fat_g']:.0f} g"
        )
    else:
        st.info("Crea primero tu perfil de usuario (ver config/profile.yaml)")
