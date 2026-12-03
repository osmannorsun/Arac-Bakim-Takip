"""Fonksiyonel duman testi (Kart #14): Streamlit sayfaları hatasız açılıyor mu?"""
from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

APP = str(Path(__file__).resolve().parent.parent / "app.py")


@pytest.fixture
def app_env(tmp_path, monkeypatch):
    monkeypatch.setenv("ARAC_DB_PATH", str(tmp_path / "app.db"))
    monkeypatch.setenv("ARAC_LOG_DIR", str(tmp_path / "logs"))


@pytest.mark.parametrize("page", ["📊 Ana Panel", "🚗 Araçlar", "🛠️ Bakım Ekle",
                                  "📜 Bakım Geçmişi", "⏰ Hatırlatmalar"])
def test_pages_render_without_exception(app_env, page):
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception
    at.sidebar.radio[0].set_value(page).run()
    assert not at.exception
    assert not at.error
