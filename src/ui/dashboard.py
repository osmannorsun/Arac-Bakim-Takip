"""Ana panel (FR-11; Kart #10)."""
import pandas as pd
import streamlit as st

from src.stats_service import get_stats
from src.ui.common import money


def render():
    st.header("📊 Ana Panel")
    s = get_stats()

    c1, c2, c3 = st.columns(3)
    c1.metric("Toplam Araç", s["vehicle_count"])
    c2.metric("Toplam Bakım Kaydı", s["record_count"])
    c3.metric("Toplam Bakım Maliyeti", money(s["total_cost"]))

    c4, c5 = st.columns(2)
    c4.metric("Yaklaşan Bakım", s["upcoming_count"])
    c5.metric("Gecikmiş Bakım", s["overdue_count"],
              delta="Dikkat!" if s["overdue_count"] else None, delta_color="inverse")

    if s["record_count"] == 0:
        st.info("Henüz bakım kaydı yok. 'Bakım Ekle' sayfasından başlayabilirsiniz.")
        return

    left, right = st.columns(2)
    with left:
        st.subheader("Araç Bazında Maliyet")
        st.bar_chart(pd.DataFrame(s["cost_by_vehicle"]).set_index("plate")["cost"])
    with right:
        st.subheader("Bakım Türüne Göre Maliyet")
        st.bar_chart(pd.DataFrame(s["cost_by_type"]).set_index("type")["cost"])

    st.subheader("Aylık Maliyet")
    st.line_chart(pd.DataFrame(s["cost_by_month"]).set_index("month")["cost"])
