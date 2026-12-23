"""Bakım hatırlatmaları (FR-08, FR-09; Kart #9)."""
import pandas as pd
import streamlit as st

from src import config
from src.reminder_service import get_reminders
from src.ui.common import display_df

COLS = {"plate": "Plaka", "vehicle": "Araç", "maintenance_type": "Bakım Türü",
        "next_maintenance_date": "Sonraki Tarih", "next_maintenance_km": "Sonraki Km",
        "current_km": "Güncel Km", "reason": "Neden"}


def _table(items):
    return display_df(pd.DataFrame(items)[list(COLS)]).rename(columns=COLS)


def render():
    st.header("⏰ Bakım Hatırlatmaları")
    col1, col2 = st.columns(2)
    days = col1.slider("Yaklaşan bakım penceresi (gün)", 7, 90, config.UPCOMING_DAYS_DEFAULT)
    km_th = col2.slider("Yaklaşan bakım penceresi (km)", 250, 5000, config.UPCOMING_KM_DEFAULT, 250)

    result = get_reminders(days=days, km_threshold=km_th)

    st.subheader(f"🔴 Gecikmiş ({len(result['overdue'])})")
    if result["overdue"]:
        st.error("Gecikmiş bakımlarınız var!")
        st.dataframe(_table(result["overdue"]), hide_index=True)
    else:
        st.success("Gecikmiş bakım yok.")

    st.subheader(f"🟡 Yaklaşan ({len(result['upcoming'])})")
    if result["upcoming"]:
        st.warning("Yaklaşan bakımlar:")
        st.dataframe(_table(result["upcoming"]), hide_index=True)
    else:
        st.info("Yaklaşan bakım yok.")
