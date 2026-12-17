"""Bakım geçmişi (FR-06, FR-07, FR-10; Kart #7)."""
import streamlit as st

from src import maintenance_service as ms
from src import vehicle_service as vs
from src.ui.common import maintenance_df, money, show_error, vehicle_label


def render():
    st.header("📜 Bakım Geçmişi")
    vehicles = vs.list_vehicles()
    if not vehicles:
        st.info("Kayıtlı araç yok.")
        return

    options = [None] + vehicles
    selected = st.selectbox("Araç", options,
                            format_func=lambda v: "Tüm araçlar" if v is None else vehicle_label(v))
    vid = selected["id"] if selected else None
    records = ms.list_maintenance(vid)

    st.metric("Toplam Maliyet", money(ms.total_cost(vid)))
    if not records:
        st.info("Bu seçim için bakım kaydı yok.")
        return

    st.dataframe(maintenance_df(records), hide_index=True)

    with st.expander("Kayıt detayı / silme"):
        rec = st.selectbox(
            "Kayıt", records,
            format_func=lambda r: (f"{r['maintenance_date']} - {r['plate']} - "
                                   f"{r['maintenance_type']}"))
        st.json({k: v for k, v in rec.items() if k not in ("created_at",)})
        if st.button("Bu bakım kaydını sil"):
            try:
                ms.delete_maintenance(rec["id"])
                st.success("Kayıt silindi.")
                st.rerun()
            except Exception as exc:  # noqa: BLE001
                show_error(exc)
