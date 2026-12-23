"""Son entegrasyon ve regresyon testleri (Kart #21). TC-46 ... TC-53.

Arayüz Streamlit'in kendi test aracı AppTest ile, gerçek sayfalar üzerinden sürülür:
menüden sayfa seçilir, formlar doldurulur, düğmelere basılır. Veritabanı her testte geçicidir.
"""
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import pytest

from src import config
from src.maintenance_service import add_maintenance, list_maintenance
from src.reminder_service import get_reminders
from src.seed import seed_demo
from src.stats_service import get_stats
from src.vehicle_service import add_vehicle, delete_vehicle, list_vehicles

st = pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

APP = str(Path(__file__).resolve().parent.parent / "app.py")
PAGES = ["📊 Ana Panel", "🚗 Araçlar", "🛠️ Bakım Ekle", "📜 Bakım Geçmişi", "⏰ Hatırlatmalar"]


@pytest.fixture
def ui(tmp_path, monkeypatch):
    """Geçici veritabanıyla çalışan AppTest; yardımcı fonksiyonlarla birlikte döner."""
    db_file = str(tmp_path / "regresyon.db")
    monkeypatch.setattr(config, "DB_PATH", db_file)
    monkeypatch.setattr(config, "LOG_DIR", str(tmp_path / "logs"))
    monkeypatch.delenv("ARAC_SEED_DEMO", raising=False)
    st.cache_resource.clear()
    at = AppTest.from_file(APP, default_timeout=30).run()
    yield at, db_file
    st.cache_resource.clear()


def _go(at, page):
    at.sidebar.radio[0].set_value(page).run()
    assert not at.exception, page
    return at


def _by_label(widgets, label):
    return next(w for w in widgets if w.label == label)


def _texts(at):
    return " ".join(str(e.value) for e in list(at.success) + list(at.error) + list(at.info)
                    + list(at.warning))


def test_tc46_end_to_end_user_flow(ui):
    """TC-46: araç ekle → bakım ekle → geçmiş → hatırlatma → ana panel (arayüz üzerinden)."""
    at, db = ui
    _go(at, "🚗 Araçlar")
    _by_label(at.text_input, "Plaka *").set_value("34 REG 46")
    _by_label(at.text_input, "Marka *").set_value("Fiat")
    _by_label(at.text_input, "Model *").set_value("Egea")
    _by_label(at.number_input, "Kilometre *").set_value(15000)
    _by_label(at.button, "Aracı Kaydet").click().run()
    assert "Araç başarıyla kaydedildi." in _texts(at)
    assert [v["plate"] for v in list_vehicles(db_path=db)] == ["34REG46"]

    _go(at, "🛠️ Bakım Ekle")
    _by_label(at.selectbox, "Bakım Türü *").set_value("Yağ Değişimi")
    _by_label(at.number_input, "Maliyet (₺)").set_value(1250.0)
    _by_label(at.checkbox, "Sonraki bakım km'si belirle").check()
    _by_label(at.number_input, "Sonraki bakım km").set_value(15500)
    _by_label(at.button, "Kaydı Ekle").click().run()
    assert "Bakım kaydı eklendi." in _texts(at)

    _go(at, "📜 Bakım Geçmişi")
    table = at.dataframe[0].value
    assert list(table["Plaka"]) == ["34REG46"] and list(table["Bakım Türü"]) == ["Yağ Değişimi"]

    _go(at, "⏰ Hatırlatmalar")
    upcoming = at.dataframe[0].value
    assert list(upcoming["Plaka"]) == ["34REG46"] and "500 km kaldı" in upcoming["Neden"][0]

    _go(at, "📊 Ana Panel")
    metrics = {m.label: m.value for m in at.metric}
    assert metrics["Toplam Araç"] == "1" and metrics["Toplam Bakım Kaydı"] == "1"
    assert metrics["Yaklaşan Bakım"] == "1"


def test_tc47_invalid_input_shows_error_and_saves_nothing(ui):
    """TC-47: geçersiz plaka arayüzde hata gösterir, hiçbir kayıt oluşmaz, uygulama çökmez."""
    at, db = ui
    _go(at, "🚗 Araçlar")
    _by_label(at.text_input, "Plaka *").set_value("XX 1")
    _by_label(at.button, "Aracı Kaydet").click().run()
    assert not at.exception
    assert "Plaka geçersiz" in " ".join(str(e.value) for e in at.error) or \
        "Plaka geçersiz" in " ".join(str(m.value) for m in at.markdown)
    assert list_vehicles(db_path=db) == []


def test_tc48_every_page_renders_with_demo_data_without_none(ui):
    """TC-48: demo verisiyle 5 sayfanın hepsi hatasız açılır; tablolarda "None" görünmez."""
    at, db = ui
    seed_demo(db_path=db)
    for page in PAGES:
        _go(at, page)
        for frame in at.dataframe:
            df = frame.value
            # pandas'ın yeni sürümlerinde astype(str) boşluğu "nan" yapmaz; doğrudan isna bakılır
            assert not df.isna().any().any(), page
            assert not (df.astype(object) == "None").any().any(), page
            for col in [c for c in df.columns if "Km" in c]:
                assert not df[col].astype(str).str.endswith(".0").any(), (page, col)


def test_tc49_display_df_replaces_missing_values():
    """TC-49: boş hücreler "—" olur, dolu değerler aynen kalır (hatırlatma "None" hatası)."""
    from src.ui.common import EMPTY, display_df
    df = pd.DataFrame({"km": [15000, None], "not": ["Yağ", None], "tl": [1250.5, 900.0]})
    out = display_df(df)
    assert list(out["km"]) == ["15000", EMPTY] and list(out["not"]) == ["Yağ", EMPTY]
    assert list(out["tl"]) == [1250.5, 900]           # 86900.0 gibi değerler ".0" göstermez
    assert all(isinstance(v, str) for v in out["km"])  # "—" içeren sütun tek tip (metin)


def test_tc54_display_df_is_arrow_compatible():
    """TC-54: "—" içeren sütunlar Arrow'a çevrilebilir (Render Logs'taki dönüşüm hatası)."""
    import pyarrow as pa
    from src.ui.common import display_df
    df = pd.DataFrame({"Sonraki Km": [152000, None, 86900.0],
                       "Sonraki Tarih": ["2027-01-07", None, None],
                       "Km": [132000, 84000, 76500]})
    out = display_df(df)
    pa.Table.from_pandas(out)                          # hata vermemeli
    assert list(out["Sonraki Km"]) == ["152000", "—", "86900"]
    assert pd.api.types.is_numeric_dtype(pd.Series(list(out["Km"])))  # dolu sütun sayı kalır


def test_tc50_modules_stay_consistent_after_delete(db):
    """TC-50: araç silinince bakımları, hatırlatmaları ve istatistikleri birlikte güncellenir."""
    today = date(2026, 12, 21)
    keep = add_vehicle("34 AAA 10", "Opel", "Astra", 2019, 50000, db_path=db)
    gone = add_vehicle("06 BBB 20", "Fiat", "Doblo", 2018, 90000, db_path=db)
    for vid, km in ((keep, 49000), (gone, 89000)):
        add_maintenance(vid, "Yağ Değişimi", (today - timedelta(days=10)).isoformat(), km, 1000,
                        next_date=(today + timedelta(days=5)).isoformat(),
                        db_path=db, today=today)
    assert get_stats(today=today, db_path=db)["vehicle_count"] == 2
    delete_vehicle(gone, db_path=db)
    assert {m["vehicle_id"] for m in list_maintenance(db_path=db)} == {keep}
    assert [r["vehicle_id"] for r in get_reminders(today=today, db_path=db)["upcoming"]] == [keep]
    stats = get_stats(today=today, db_path=db)
    assert stats["vehicle_count"] == 1 and stats["record_count"] == 1
    assert stats["total_cost"] == 1000


def test_tc51_demo_flow_matches_cloud_configuration(ui):
    """TC-51: Render'daki gibi ARAC_SEED_DEMO=1 ile açılış: panel 3 araç / 5 bakım gösterir."""
    at, db = ui
    seed_demo(db_path=db)
    _go(at, "📊 Ana Panel")
    metrics = {m.label: m.value for m in at.metric}
    assert metrics["Toplam Araç"] == "3" and metrics["Toplam Bakım Kaydı"] == "5"
    assert metrics["Gecikmiş Bakım"] == "1" and metrics["Yaklaşan Bakım"] == "2"


def test_tc52_to_local_converts_utc():
    """TC-52: UTC kayıt zamanı yerel saate çevrilir; boş/bozuk değer çökertmez."""
    from datetime import timezone as tz

    from src import timeutil
    ist = tz(timedelta(hours=3))
    assert timeutil.to_local("2026-12-21 19:26:37", ist) == "2026-12-21 22:26:37"
    assert timeutil.to_local("2026-12-21 22:30:00", ist) == "2026-12-22 01:30:00"
    assert timeutil.to_local(None) is None and timeutil.to_local("bozuk", ist) == "bozuk"
    assert timeutil.local_zone({"ARAC_TZ": "Yok/Boyle"}) is timeutil.FALLBACK


def test_tc53_vehicle_list_shows_local_time(ui):
    """TC-53: araç listesindeki Kayıt Tarihi UTC değil yerel saat (canlıda 19:26 görünüyordu)."""
    import sqlite3

    from src import timeutil
    at, db = ui
    vid = add_vehicle("34 SAA 53", "Fiat", "Egea", 2021, 1000, db_path=db)
    con = sqlite3.connect(db)
    try:
        con.execute("UPDATE vehicles SET created_at='2026-12-21 19:26:37' WHERE id=?", (vid,))
        con.commit()
    finally:
        con.close()
    _go(at, "🚗 Araçlar")
    shown = at.dataframe[0].value["Kayıt Tarihi"].tolist()
    assert shown == [timeutil.to_local("2026-12-21 19:26:37")]
    assert shown == ["2026-12-21 22:26:37"]        # varsayılan saat dilimi Europe/Istanbul
