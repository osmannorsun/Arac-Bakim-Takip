"""Araç Bakım Takip Sistemi - Streamlit giriş noktası (Kart #4, #11)."""
import streamlit as st

from src import config
from src.database import init_db
from src.logger import get_logger, setup_logging
from src.seed import seed_demo
from src.ui import dashboard, history, maintenance, reminders, vehicles

setup_logging()
log = get_logger("app")

st.set_page_config(page_title="Araç Bakım Takip", page_icon="🚗", layout="wide")


@st.cache_resource
def _bootstrap():
    init_db()
    if config.seed_demo_enabled():          # Render ücretsiz planı: geçici disk (Kart #18)
        seed_demo()
    log.info("Uygulama başlatıldı")
    return True


_bootstrap()

PAGES = {
    "📊 Ana Panel": dashboard.render,
    "🚗 Araçlar": vehicles.render,
    "🛠️ Bakım Ekle": maintenance.render,
    "📜 Bakım Geçmişi": history.render,
    "⏰ Hatırlatmalar": reminders.render,
}

st.sidebar.title("🚗 Araç Bakım Takip")
choice = st.sidebar.radio("Menü", list(PAGES))
st.sidebar.caption("v1.0.0")

try:
    PAGES[choice]()
except Exception:  # noqa: BLE001
    log.exception("Sayfa render hatası: %s", choice)
    st.error("Sayfa yüklenirken bir hata oluştu. Detaylar loglarda.")
