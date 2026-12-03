"""Bakım / servis kaydı ekleme (Kart #8)."""
from datetime import date

import streamlit as st

from src import config
from src import maintenance_service as ms
from src import vehicle_service as vs
from src.ui.common import show_error, vehicle_label


def render():
    st.header("🛠️ Bakım / Servis Kaydı Ekle")
    vehicles = vs.list_vehicles()
    if not vehicles:
        st.info("Önce 'Araçlar' sayfasından bir araç ekleyin.")
        return

    vehicle = st.selectbox("Araç *", vehicles, format_func=vehicle_label)

    with st.form("add_maintenance", clear_on_submit=True):
        col1, col2 = st.columns(2)
        m_type = col1.selectbox("Bakım Türü *", config.MAINTENANCE_TYPES)
        m_date = col2.date_input("Bakım Tarihi *", value=date.today(), max_value=date.today())
        km = col1.number_input("Bakım Km *", min_value=0, step=100, value=int(vehicle["km"]))
        cost = col2.number_input("Maliyet (₺)", min_value=0.0, step=50.0, value=0.0)
        provider = st.text_input("Servis / Usta")
        notes = st.text_area("Notlar")

        st.markdown("**Sonraki bakım (hatırlatma için, isteğe bağlı)**")
        use_date = st.checkbox("Sonraki bakım tarihi belirle")
        next_date = st.date_input("Sonraki bakım tarihi", value=date.today())
        use_km = st.checkbox("Sonraki bakım km'si belirle")
        next_km = st.number_input("Sonraki bakım km", min_value=0, step=500, value=0)

        if st.form_submit_button("Kaydı Ekle"):
            try:
                ms.add_maintenance(
                    vehicle["id"], m_type, m_date, km, cost, provider, notes,
                    next_date if use_date else None, next_km if use_km else None)
                st.success("Bakım kaydı eklendi.")
            except Exception as exc:  # noqa: BLE001
                show_error(exc)
