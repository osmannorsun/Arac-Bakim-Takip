"""Araç yönetimi: ekle / listele / güncelle / sil (Kart #5, #6)."""
from datetime import date

import streamlit as st

from src import vehicle_service as vs
from src.ui.common import show_error, vehicle_label, vehicles_df


def render():
    st.header("🚗 Araçlar")
    tab_list, tab_add, tab_edit = st.tabs(["Liste", "Yeni Araç", "Güncelle / Sil"])

    with tab_list:
        vehicles = vs.list_vehicles()
        if vehicles:
            st.dataframe(vehicles_df(vehicles), hide_index=True)
        else:
            st.info("Kayıtlı araç yok.")

    with tab_add:
        with st.form("add_vehicle", clear_on_submit=True):
            plate = st.text_input("Plaka *", placeholder="34ABC123")
            col1, col2 = st.columns(2)
            brand = col1.text_input("Marka *")
            model = col2.text_input("Model *")
            year = col1.number_input("Üretim Yılı *", min_value=1950,
                                     max_value=date.today().year + 1, value=date.today().year)
            km = col2.number_input("Kilometre *", min_value=0, step=100, value=0)
            if st.form_submit_button("Aracı Kaydet"):
                try:
                    vs.add_vehicle(plate, brand, model, year, km)
                    st.success("Araç başarıyla kaydedildi.")
                except Exception as exc:  # noqa: BLE001
                    show_error(exc)

    with tab_edit:
        vehicles = vs.list_vehicles()
        if not vehicles:
            st.info("Düzenlenecek araç yok.")
            return
        selected = st.selectbox("Araç seçin", vehicles, format_func=vehicle_label, key="edit_sel")
        with st.form(f"edit_vehicle_{selected['id']}"):
            plate = st.text_input("Plaka", value=selected["plate"])
            col1, col2 = st.columns(2)
            brand = col1.text_input("Marka", value=selected["brand"])
            model = col2.text_input("Model", value=selected["model"])
            year = col1.number_input("Üretim Yılı", min_value=1950,
                                     max_value=date.today().year + 1, value=int(selected["year"]))
            km = col2.number_input("Kilometre", min_value=0, step=100, value=int(selected["km"]))
            if st.form_submit_button("Güncelle"):
                try:
                    vs.update_vehicle(selected["id"], plate, brand, model, year, km)
                    st.success("Araç güncellendi. Listeyi yenilemek için sayfayı güncelleyin.")
                except Exception as exc:  # noqa: BLE001
                    show_error(exc)

        st.divider()
        st.warning("Araç silinirse tüm bakım kayıtları da silinir.")
        confirm = st.checkbox("Silmeyi onaylıyorum", key=f"confirm_del_{selected['id']}")
        if st.button("Aracı Sil", disabled=not confirm, type="primary"):
            try:
                vs.delete_vehicle(selected["id"])
                st.success("Araç silindi.")
                st.rerun()
            except Exception as exc:  # noqa: BLE001
                show_error(exc)
